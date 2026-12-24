"""The scheduled half: publish any Instagram slot that has come due.

Task Scheduler runs this every few minutes. It is deliberately dull and
defensive:

  - it refuses to do anything unless the queue has been armed
  - a lock file stops two copies from publishing the same slot
  - a slot is claimed ('publishing') and written to disk BEFORE Meta is
    contacted, so a second run that starts mid-upload no longer sees it as due
  - a slot more than --max-late hours overdue is marked missed rather than
    posted, so a laptop that was asleep for two days does not wake up and dump
    a week of content at once

On 2026-12-03 video 7 went out twice (reels Dgf_d5NsYAN and Dgf_mUfy3GL,
90 seconds apart) because neither of the first two guarantees held: the
status was only set to 'posted' after publish_now returned, which takes a
minute or more, and a second run that loaded the queue inside that window
found the slot still 'armed'. Both of those are fixed here. Do not move the
claim back below the publish call.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import os
import sys
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scheduler import (  # noqa: E402
    adlib, config, engage, facebook, instagram, planner, shop,
)
from scheduler.graph import Graph, GraphError  # noqa: E402

MAX_ATTEMPTS = 3

# Graph errors that mean "ask again later", never "this slot is bad":
#   4   application request limit reached
#   17  user request limit reached
#   32  page request limit reached
#   341 application limit reached
#   613 calls to this api have exceeded the rate limit
TRANSIENT_CODES = {4, 17, 32, 341, 613}

# Of those, code 4 is the only one scoped to the whole APP rather than to one
# account or one call. When it arrives, every remaining slot in the run will
# get it too, so the run has nothing left to do and should leave. See the
# circuit breaker in main().
APP_RATE_LIMIT_CODE = 4

# Code 368 subcode 1390008 is a different animal: not an API quota but
# Facebook's own anti-spam block on the PAGE -- "We limit how often you can
# post ... to help protect the community". It arrived on 2026-12-12 against
# 853846817822457/videos after 121 video posts were scheduled back to back,
# and it blocked the last 25 outright while /photos kept working. It clears on
# its own, so it must not retire a slot; but it means back off hard, not retry
# in a tight loop, because hammering through a 368 is how a page earns a
# longer restriction. Treated as transient here, and the arming tool pauses
# far longer for it than for a plain throttle.
SPAM_BLOCK_CODES = {368}

# Code 100 is "invalid parameter" and is normally a real defect that retrying
# cannot fix, so it must not be transient as a whole. Two of its subcodes on
# the commerce path are the exception -- the tagging and media services wobble:
#   2207037 Cannot Tag Product ("the product ID may be incorrect, the product
#           may have been deleted, or the app user may not have permission")
#   2207027 Media ID is not available (the container is still processing)
# Both read like permanent faults and are not. On 2026-12-12 099-ig was
# refused 2207037 twice, and minutes later the SAME image with the SAME
# product id built a container that reached FINISHED -- while 098-ig and
# 100-ig, posted either side of it, both landed their tag. Counting those
# against MAX_ATTEMPTS retires a slot over a few bad minutes at Meta, so they
# are matched on the subcode and spend no attempt.
TRANSIENT_SUBCODES = {2207037, 2207027}
DEFAULT_MAX_LATE_HOURS = 12
LOCK_STALE_SECONDS = 1800
# How long after a Facebook slot's scheduled time to wait before trying to
# comment on it. Meta publishes a scheduled reel at the minute, but the object
# is not commentable the instant the clock ticks over.
FB_COMMENT_GRACE_SECONDS = 180


def log(message: str) -> None:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    line = f"{stamp}  {message}"
    print(line)
    config.ensure_state()
    with config.LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def log_quiet(message: str, within_seconds: int = 3600) -> None:
    """Log, but not the same line over and over.

    The 5-minute task reaches the "nothing to do" branch 288 times a day. The
    design of this log is that silence means healthy, so 288 identical lines a
    day is worse than useless -- it buries the lines that matter when someone
    opens the file to find out whether the weekend posted. Repeats of the same
    message inside the window are dropped.
    """
    try:
        tail = config.LOG_PATH.read_text(encoding="utf-8").rstrip().rsplit("\n", 1)[-1]
    except (OSError, ValueError):
        tail = ""
    if tail.endswith(message):
        stamp = tail.split("  ", 1)[0].strip()
        try:
            when = dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%SZ").replace(
                tzinfo=dt.timezone.utc)
        except ValueError:
            when = None
        if when is not None:
            age = (dt.datetime.now(dt.timezone.utc) - when).total_seconds()
            if 0 <= age < within_seconds:
                print(message)
                return
    log(message)


class Lock:
    """Exclusive, via O_EXCL rather than 'is it there? then write it'.

    The old check-then-write left a window in which two runs could both decide
    the lock was free. O_CREAT|O_EXCL makes creation itself the test, so the
    kernel picks a winner.
    """

    def __enter__(self):
        path = config.LOCK_PATH
        config.ensure_state()
        for _ in range(2):
            try:
                fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                try:
                    age = time.time() - path.stat().st_mtime
                except OSError:
                    continue  # it vanished between the two calls; try again
                if age < LOCK_STALE_SECONDS:
                    log(f"another run holds the lock ({age:.0f}s old); exiting")
                    raise SystemExit(0)
                log(f"clearing stale lock ({age:.0f}s old)")
                path.unlink(missing_ok=True)
                continue
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(str(os.getpid()))
            return self
        log("could not take the lock; exiting")
        raise SystemExit(0)

    def __exit__(self, *exc):
        try:
            config.LOCK_PATH.unlink(missing_ok=True)
        except OSError:
            pass
        return False


def due_slots(queue: dict, now: dt.datetime, max_late_hours: int) -> list[dict]:
    out = []
    for slot in queue["slots"]:
        if slot["platform"] != "instagram":
            continue
        if slot["status"] not in ("armed", "retry"):
            continue
        # Never publish a rendition. Meta's /{video_id}?fields=source returns
        # whatever copy it kept, which for most of the December ad batch was
        # 360x640 at ~390 kbps -- and 25 reels went out looking like that
        # before anyone checked. The stamps are written when the slot is
        # built; a slot missing them predates the check and is left alone
        # rather than blocked, so this cannot retroactively stop an old queue.
        width, height = slot.get("source_width"), slot.get("source_height")
        shortest = min(width, height) if width and height else None
        kbps = slot.get("source_bitrate_kbps")
        side_floor = config.min_source_short_side()
        rate_floor = config.min_source_bitrate_kbps()
        why = None
        if side_floor and shortest and shortest < side_floor:
            why = f"short side is {shortest}px, under the {side_floor}px floor"
        elif rate_floor and kbps and kbps < rate_floor:
            why = f"bitrate is {kbps} kbps, under the {rate_floor} kbps floor"
        if why:
            slot["status"] = "held_low_res"
            slot.setdefault("held_from", "armed")
            slot["last_error"] = (
                f"{why}; held rather than published. Re-source from a local "
                "master, or set CELESTE_MIN_SOURCE_SHORT_SIDE=0 / "
                "CELESTE_MIN_SOURCE_BITRATE=0 to publish it as-is."
            )
            log(f"{slot['slot_id']} HELD -- {slot['last_error']}")
            continue
        when = dt.datetime.fromisoformat(slot["publish_at_utc"].replace("Z", "+00:00"))
        if when > now:
            continue
        late_hours = (now - when).total_seconds() / 3600
        if late_hours > max_late_hours:
            slot["status"] = "missed"
            slot["last_error"] = (
                f"{late_hours:.1f}h overdue, past the {max_late_hours}h cutoff; "
                "not posted"
            )
            log(f"{slot['slot_id']} MISSED -- {slot['last_error']}")
            continue
        out.append(slot)
    return out


def report_in_flight(queue: dict) -> list[dict]:
    """Log any slot a previous run claimed and never finished.

    These are NOT retried. 'publishing' means Meta was contacted and the
    answer never came back, so the reel may or may not be live; retrying could
    double-post it. A human has to look at the account and then either mark it
    posted or re-arm it.
    """
    stuck = [s for s in queue["slots"] if s.get("status") == "publishing"]
    for slot in stuck:
        log(f"{slot['slot_id']} IN FLIGHT from an earlier run -- not retried. "
            f"Check @{slot.get('ig_username')} for {slot.get('video_name')}, "
            "then re-arm or cancel the slot by hand")
    return stuck


def resolve_product_ids(g: Graph, ig_id: str) -> list[str]:
    """Product ids to tag on this run's reels, or [] with the reason logged.

    Looked up once per run, not per slot: the answer is the same for every
    slot and the lookup is three API calls. A failure here never stops a post
    -- an untagged reel beats no reel.

    A configured id wins over the name search, and must: the search resolves
    to the catalog's parent item, which images Evening Red. Tagging by name
    would quietly put a red legging on reels of black ones.
    """
    pinned = config.product_tag_id()
    if pinned:
        return [pinned]

    query = config.product_query()
    try:
        ids, reason = shop.product_ids(g, ig_id, query)
    except Exception as exc:  # noqa: BLE001 -- tagging must never cost a post
        log(f"product tag lookup failed ({exc}); posting untagged")
        return []
    if not ids:
        log(f"no product tag: {reason}")
    return ids


def flag_unhosted(slots: list[dict]) -> list[dict]:
    """Fail any due slot with no public URL, and return the ones still postable.

    Done before a token is needed, so a credential problem cannot hide a
    queue problem.
    """
    postable = []
    for slot in slots:
        if slot.get("asset_kind") or slot.get("public_url"):
            postable.append(slot)
            continue
        slot["status"] = "failed"
        slot["last_error"] = "no public_url; run 'host' before arming"
        log(f"{slot['slot_id']} FAILED -- {slot['last_error']}")
    return postable


def publish_slot(
    g: Graph,
    slot: dict,
    save=None,
    product_ids: list[str] | None = None,
) -> None:
    slot["attempts"] = slot.get("attempts", 0) + 1
    # Claim it on disk first. Publishing a reel takes a minute or more, and
    # until this is written another run sees the slot as still due.
    slot["status"] = "publishing"
    if save:
        save()
    try:
        # An ad-library slot carries no hosted file. Its URL is fetched now,
        # seconds before the container is built, because an ad asset's CDN
        # link is signed and short-lived -- one resolved at plan time would
        # already be dead.
        # A hosted copy always wins. Meta's ad CDN serves these creatives with
        # HE-AAC audio, which Instagram's publishing API rejects at processing
        # time with error 2207076 -- so an ad asset has to be normalised and
        # hosted before it can be posted, and once it is, public_url is the
        # only URL that works. Resolving the asset is the fallback for a slot
        # whose media Instagram can take as-is.
        if slot.get("asset_kind") and not slot.get("public_url"):
            media_url = adlib.resolve(g, slot, config.get("META_AD_ACCOUNT_ID"))
            kind = slot["asset_kind"]
            placement = "feed" if kind == "image" else slot.get("placement", "reels")
        else:
            media_url = slot["public_url"]
            kind = slot.get("asset_kind") or "video"
            placement = ("feed" if kind == "image"
                         else slot.get("placement", "reels"))
        result = instagram.publish_now(
            g,
            slot["ig_id"],
            media_url,
            slot["caption"],
            placement,
            product_ids=product_ids,
            kind=kind,
            cover_url=slot.get("cover_url"),
        )
    except adlib.AssetGone as exc:
        # The asset itself is gone. Retrying cannot bring it back, so this
        # fails outright rather than burning MAX_ATTEMPTS on a dead id.
        slot["status"] = "failed"
        slot["last_error"] = str(exc)
        log(f"{slot['slot_id']} FAILED -- {exc}")
        return
    except instagram.NotReady as exc:
        slot["status"] = "retry"
        slot["last_error"] = str(exc)
        log(f"{slot['slot_id']} not ready yet -- {exc}; will retry next run")
        return
    except (GraphError, RuntimeError) as exc:
        # A throttle is not a failure of this slot. Meta's app-level request
        # budget is shared by everything touching the account, so a bulk edit
        # elsewhere can starve the publisher for minutes at a time -- which is
        # exactly what happened on 2026-12-12, when rewriting 70 captions used
        # the budget up and the next two reels came back "(#4) Application
        # request limit reached". Counting that against MAX_ATTEMPTS would have
        # retired both slots in ten minutes over a condition that cures itself.
        # So transient errors retry forever and spend no attempt; the slot only
        # stops when its publish time is far enough past to be pointless.
        _code = getattr(exc, "code", None)
        transient = (
            getattr(exc, "is_transient", False)
            or _code in TRANSIENT_CODES
            or _code in SPAM_BLOCK_CODES
            or getattr(exc, "subcode", None) in TRANSIENT_SUBCODES
        )
        if transient:
            slot["attempts"] = max(0, slot.get("attempts", 1) - 1)
            slot["status"] = "retry"
            slot["last_error"] = f"{exc} [transient; attempt not counted]"
            # The caller needs the code, not the sentence. Matching the text
            # would miss "(code 4, subcode N)", so keep the number itself.
            slot["last_error_code"] = _code
            log_quiet(f"{slot['slot_id']} throttled by Meta -- {exc}; retrying, no attempt spent")
            return
        slot["last_error_code"] = _code
        if slot["attempts"] >= MAX_ATTEMPTS:
            slot["status"] = "failed"
            slot["last_error"] = f"{exc} (gave up after {slot['attempts']} attempts)"
            log(f"{slot['slot_id']} FAILED -- {slot['last_error']}")
        else:
            slot["status"] = "retry"
            slot["last_error"] = str(exc)
            log(f"{slot['slot_id']} attempt {slot['attempts']} failed -- {exc}")
        return

    slot["status"] = "posted"
    slot["remote_id"] = result["media_id"]
    slot["permalink"] = result.get("permalink")
    slot["posted_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    slot["product_ids"] = result.get("product_ids") or []
    slot["last_error"] = None
    slot["last_error_code"] = None

    # Read the tag back rather than trusting that sending it was enough.
    # Meta drops a tag it will not render without reporting anything, so a
    # reel can post 'tagged' and be untagged on the account.
    tagged = ""
    if slot["product_ids"]:
        landed = shop.tag_landed(g, result["media_id"])
        slot["tag_landed"] = landed
        if landed:
            tagged = f" tagged={','.join(slot['product_ids'])}"
        elif landed is False:
            tagged = " TAG DROPPED BY META (reel is live, untagged)"
        else:
            tagged = " tag sent, could not be confirmed"

    log(f"{slot['slot_id']} POSTED -- {result['media_id']} "
        f"{result.get('permalink') or ''}{tagged}")

    # The comment goes on now, not at plan time: a comment needs a published
    # object to hang off. It is deliberately AFTER the slot is recorded as
    # posted, so a comment failure can never make a live reel look unposted.
    add_comment(g, slot)


def add_comment(g: Graph, slot: dict, token: str | None = None) -> bool:
    """Put the slot's comment under its live post. Never raises.

    A missing or failed comment is a smaller problem than a half-recorded
    post, so every failure here is logged and recorded on the slot and
    nothing else is disturbed. comment_status is one of:

        pending    not attempted yet
        posted     written and read back
        skipped    nothing to say, or no post to say it under
        failed     attempted and refused; left for the next run to retry
    """
    message = (slot.get("comment") or "").strip()
    target = slot.get("remote_id")
    if not message:
        slot["comment_status"] = "skipped"
        return False
    if not target:
        slot["comment_status"] = "skipped"
        slot["comment_error"] = "no remote_id; the post is not live yet"
        return False
    if slot.get("comment_id"):
        return True  # already done; never comment twice
    try:
        cid = engage.post_comment_verified(
            g, slot["platform"], target, message, token
        )
    except (GraphError, RuntimeError) as exc:
        slot["comment_status"] = "failed"
        slot["comment_error"] = str(exc)
        log(f"{slot['slot_id']} comment FAILED -- {exc}")
        return False
    slot["comment_id"] = cid
    slot["comment_status"] = "posted"
    slot["comment_error"] = None
    # Pinning is not in the API on either platform -- see scheduler/engage.py.
    slot["comment_pinned"] = False
    log(f"{slot['slot_id']} commented -- {cid}")
    return True


def facebook_due_slots(
    queue: dict, now: dt.datetime, max_late_hours: int
) -> list[dict]:
    """Facebook slots this machine has to publish itself.

    Normally there are none: a Facebook slot is handed to Meta at arming time
    with a scheduled_publish_time, and Meta publishes it. A slot is only left
    'armed' when Meta refused to hold it -- the page spam block on 2026-12-12
    being the case this was written for. Those slots have no other route, so
    the runner treats them the way it treats Instagram.

    Kept separate from due_slots() on purpose. due_slots() is Instagram-only
    and is publishing all day; this must not be able to change what it does.
    """
    out = []
    for slot in queue["slots"]:
        if slot.get("platform") != "facebook":
            continue
        if slot.get("status") not in ("armed", "retry"):
            continue
        when = dt.datetime.fromisoformat(slot["publish_at_utc"].replace("Z", "+00:00"))
        if when > now:
            continue
        late_hours = (now - when).total_seconds() / 3600
        if late_hours > max_late_hours:
            slot["status"] = "missed"
            slot["last_error"] = (
                f"{late_hours:.1f}h overdue, past the {max_late_hours}h cutoff; "
                "not posted"
            )
            log(f"{slot['slot_id']} MISSED -- {slot['last_error']}")
            continue
        out.append(slot)
    return out


def publish_facebook_slot(g: Graph, slot: dict, page_token: str, save=None) -> None:
    """Publish one Facebook slot now. Claims it on disk first, as Instagram does."""
    slot["attempts"] = slot.get("attempts", 0) + 1
    slot["status"] = "publishing"
    if save:
        save()
    try:
        media_url = None
        if slot.get("asset_kind") and not slot.get("public_url"):
            # An ad asset's CDN link is signed and short-lived, so it is
            # resolved here rather than at plan time.
            media_url = adlib.resolve(g, slot, config.get("META_AD_ACCOUNT_ID"),
                                      page_token)
        remote_id = facebook.publish_now(g, slot, page_token, media_url)
    except adlib.AssetGone as exc:
        slot["status"] = "failed"
        slot["last_error"] = str(exc)
        log(f"{slot['slot_id']} FAILED -- {exc}")
        return
    except (GraphError, RuntimeError) as exc:
        code = getattr(exc, "code", None)
        transient = (
            getattr(exc, "is_transient", False)
            or code in TRANSIENT_CODES
            or code in SPAM_BLOCK_CODES
            or getattr(exc, "subcode", None) in TRANSIENT_SUBCODES
        )
        if transient and slot["attempts"] < MAX_ATTEMPTS:
            slot["status"] = "retry"
            slot["last_error"] = str(exc)
            log(f"{slot['slot_id']} attempt {slot['attempts']} failed -- {exc}")
        else:
            slot["status"] = "failed"
            slot["last_error"] = str(exc)
            log(f"{slot['slot_id']} FAILED -- {exc}")
        return
    slot["remote_id"] = remote_id
    slot["status"] = "posted"
    slot["last_error"] = None
    log(f"{slot['slot_id']} POSTED -- {remote_id} (published by the runner, "
        "not scheduled by Meta)")
    if save:
        save()


def run_facebook_publishes(queue: dict, max_late_hours: int, save=None) -> int:
    """Publish any Facebook slot Meta never agreed to hold."""
    now = dt.datetime.now(dt.timezone.utc)
    due = facebook_due_slots(queue, now, max_late_hours)
    if save:
        save()
    if not due:
        return 0
    log(f"{len(due)} Facebook slot(s) to publish here")
    try:
        g = Graph(config.publish_token())
    except SystemExit as exc:
        log(f"cannot publish Facebook slots: {exc}")
        return 0
    done = 0
    for slot in due:
        try:
            token = g.get(slot["page_id"], {"fields": "access_token"})["access_token"]
        except (GraphError, KeyError, RuntimeError) as exc:
            slot["status"] = "retry"
            slot["last_error"] = f"could not get the page token: {exc}"
            log(f"{slot['slot_id']} deferred -- {slot['last_error']}")
            continue
        publish_facebook_slot(g, slot, token, save=save)
        if save:
            save()
        if slot.get("status") == "posted":
            done += 1
    return done


def facebook_comments_due(queue: dict, now: dt.datetime) -> list[dict]:
    """Facebook slots whose reel should be live and still has no comment.

    Facebook publishes its own scheduled reels, so nothing on this machine
    hears about it. The comment therefore cannot ride along with the post the
    way Instagram's does: the runner has to come back afterwards and find the
    reels that have since gone live. A slot is only picked up once its
    scheduled time has passed, with a grace margin, because a comment on a
    reel Meta has not released yet is refused.
    """
    out = []
    for slot in queue["slots"]:
        if slot["platform"] != "facebook":
            continue
        if slot.get("comment_id") or slot.get("comment_status") in ("skipped",):
            continue
        if not (slot.get("comment") or "").strip():
            continue
        if not slot.get("remote_id"):
            continue
        when = dt.datetime.fromisoformat(slot["publish_at_utc"].replace("Z", "+00:00"))
        if now < when + dt.timedelta(seconds=FB_COMMENT_GRACE_SECONDS):
            continue
        out.append(slot)
    return out


def run_facebook_comments(queue: dict, save=None) -> int:
    """Comment under every Facebook reel that has gone live since last time."""
    now = dt.datetime.now(dt.timezone.utc)
    due = facebook_comments_due(queue, now)
    if not due:
        return 0
    log(f"{len(due)} Facebook reel(s) due a comment")
    try:
        g = Graph(config.publish_token())
    except SystemExit as exc:
        log(f"cannot comment on Facebook: {exc}")
        return 0
    page_id = due[0].get("page_id")
    token = None
    try:
        token = g.get(page_id, {"fields": "access_token"}).get("access_token")
    except (GraphError, RuntimeError) as exc:
        log(f"could not read the page token ({exc}); trying the user token")
    done = 0
    for slot in due:
        if add_comment(g, slot, token):
            done += 1
        if save:
            save()
    return done


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="publish due Instagram slots")
    ap.add_argument("--max-late", type=int, default=DEFAULT_MAX_LATE_HOURS,
                    help="skip slots more than this many hours overdue")
    ap.add_argument("--dry-run", action="store_true",
                    help="report what would post, contact nothing")
    args = ap.parse_args(argv)

    try:
        queue = planner.load()
    except SystemExit:
        log("no queue; nothing to do")
        return 0

    if not queue.get("armed"):
        log_quiet("queue is not armed; nothing will be published")
        return 0

    # Only one machine may publish a given queue.
    #
    # Facebook holds a scheduled post itself, so nothing has to be awake for
    # it. Instagram has no scheduling at all: /media_publish takes a
    # creation_id and no time, and a container dies after 24 hours, so a reel
    # is published by whichever process is running when it falls due. Point
    # two runners at one queue and both of them find the same slot armed and
    # both post it -- and a duplicate reel is public, on the brand account,
    # with engagement split across two copies.
    #
    # state/runner.lock does not help: it is a file, and the two runners are
    # on different disks. So the queue carries the name of its publisher and
    # everyone else stands down. An unstamped queue has no publisher and runs
    # anywhere, which is what every queue built before this did.
    owner = (queue.get("publisher") or "").strip()
    me = config.runner_id()
    if owner and owner != me:
        log_quiet(f"queue is published by {owner!r}, not {me!r}; standing down")
        if not args.dry_run:
            return 0

    now = dt.datetime.now(dt.timezone.utc)
    report_in_flight(queue)

    if args.dry_run:
        # Report against a throwaway copy so a dry run cannot change the queue.
        preview = copy.deepcopy(queue)
        slots = due_slots(preview, now, args.max_late)
        postable = [s for s in slots if s.get("public_url") or s.get("asset_kind")]
        unhosted = [s for s in slots if not (s.get("public_url") or s.get("asset_kind"))]
        log(f"{len(slots)} slot(s) due")
        for slot in unhosted:
            log(f"would FAIL {slot['slot_id']} -- no public_url; run 'host'")
        for slot in postable:
            log(f"would post {slot['slot_id']} -> @{slot['ig_username']}")
            if (slot.get("comment") or "").strip():
                log(f"  then comment on {slot['slot_id']}")
        for slot in facebook_due_slots(preview, now, args.max_late):
            log(f"would publish {slot['slot_id']} here -> {slot.get('page_name')} "
                "(Meta never agreed to hold it)")
        for slot in facebook_comments_due(preview, now):
            log(f"would comment on {slot['slot_id']} (Facebook reel "
                f"{slot.get('remote_id')})")
        return 0

    with Lock():
        slots = due_slots(queue, now, args.max_late)
        # due_slots marks overdue slots missed, so persist before anything
        # that can raise -- otherwise that decision is lost and re-logged.
        planner.save_atomic(queue)

        # Facebook first, and outside the "is any Instagram slot due" test:
        # Facebook reels publish themselves, so their comments come due on
        # runs where there is nothing to publish at all. A Facebook slot Meta
        # refused to hold has to be published from here too, before its
        # comment can come due at all.
        run_facebook_publishes(
            queue, args.max_late, save=lambda: planner.save_atomic(queue)
        )
        run_facebook_comments(queue, save=lambda: planner.save_atomic(queue))

        if not slots:
            return 0
        log(f"{len(slots)} slot(s) due")

        postable = flag_unhosted(slots)
        planner.save_atomic(queue)
        if not postable:
            return 1

        try:
            g = Graph(config.publish_token())
        except SystemExit as exc:
            log(f"cannot publish: {exc}")
            return 1

        # The run-level fallback, resolved once because the lookup is three
        # API calls and the answer is the same for every slot that has no
        # choice of its own.
        fallback_ids = resolve_product_ids(g, postable[0]["ig_id"])

        for index, slot in enumerate(postable):
            # A slot's own product_ids_intended WINS over the run-level id.
            #
            # resolve_product_ids returns the single id pinned in config, so
            # before this every reel in a run was tagged with the same
            # product no matter which account or campaign it belonged to.
            # That was harmless while one account posted one product. It
            # stopped being harmless on 2026-12-14, when
            # @celestelamour.official began posting SoCinched: its slots
            # carried the right id, the runner ignored it, and every reel
            # would have gone out tagged with the V10.0 instead -- a tag
            # pointing at a different legging at a different price.
            #
            # A run can now mix accounts and products, so the id has to
            # travel with the slot. The run-level value stays as the fallback
            # for slots that name nothing.
            publish_slot(
                g, slot,
                save=lambda: planner.save_atomic(queue),
                # An EMPTY list means "this slot is deliberately untagged" and
                # must not fall through to the run-level id. Only a slot that
                # names nothing at all (None) takes the fallback. `or` could
                # not tell those apart, so an account that cannot tag -- no
                # catalog attached -- had the pinned product forced onto it
                # and every one of its reels failed with subcode 2207037.
                product_ids=(
                    fallback_ids
                    if slot.get("product_ids_intended") is None
                    else slot["product_ids_intended"]
                ),
            )
            planner.save_atomic(queue)

            # Meta's (#4) budget belongs to the APP, not to this slot, so once
            # it is spent every slot still queued here will fail exactly the
            # same way. Retrying them in place costs nothing at Meta -- the
            # calls are refused -- but it is not free here: graph.py sleeps
            # between attempts, so the run stays alive, asleep, until the
            # workflow's 25-minute timeout kills it.
            #
            # That is what happened through 2026-12-23. Ten runs in a row sat
            # out the full timeout, published nothing, and spent ~250 CI
            # minutes doing it. The account's 2,000 monthly Actions minutes
            # ran out, the publisher stopped being able to run at all, and
            # ~400 reels went stale waiting -- an outage caused entirely by
            # how the publisher waits, not by anything Meta did.
            #
            # So leave instead. The slots keep their place and their attempt
            # count; the next run, a quarter of an hour later, finds the
            # budget refilled. A blocked run now costs seconds, not 25 minutes.
            if slot.get("last_error_code") == APP_RATE_LIMIT_CODE:
                left = len(postable) - index - 1
                log(
                    f"Meta's app-level request budget is spent -- ending this run "
                    f"early, {left} slot(s) still due. They keep their place and "
                    f"their attempts; the next run retries them."
                )
                break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
