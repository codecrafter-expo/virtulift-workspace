"""Command line entry point.

    python -m scheduler.cli doctor          credentials, scopes, reachable accounts
    python -m scheduler.cli discover        list pages and linked IG accounts
    python -m scheduler.cli plan   ...      build the schedule (no network, no posts)
    python -m scheduler.cli preview         read the schedule back
    python -m scheduler.cli host            upload videos so Instagram can fetch them
    python -m scheduler.cli test-post 1     rehearse one video end to end, publish nothing
    python -m scheduler.cli arm  --i-approve-posting
    python -m scheduler.cli status          what Meta is actually holding
    python -m scheduler.cli cancel          unschedule everything not yet posted
    python -m scheduler.cli run-due         publish Instagram slots that are due
    python -m scheduler.cli install-task    register the Task Scheduler job

Only `arm`, `run-due` and `test-post --publish` ever cause anything to be
published. `arm` refuses to run without the explicit approval flag, and
`test-post` publishes nothing unless `--publish` is passed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

from . import (config, discover, doctor, facebook, host, instagram, normalise,
               planner, runner, shop, testpost)
from .graph import Graph, GraphError

TASK_NAME = "CelesteSocialScheduler"
# A second task that exists only to wake the machine at the Instagram slot
# times. It cannot be folded into the 5-minute task: "wake the computer to run"
# is a property of the task, not of a trigger, so a 5-minute task with WakeToRun
# would wake the machine every 5 minutes for the whole run -- on a laptop that
# means it never really sleeps. Facebook needs none of this; Meta publishes
# those server-side.
WAKE_TASK_NAME = TASK_NAME + "Wake"


# ------------------------------------------------------------------ plan ----

def cmd_plan(args) -> int:
    accounts = discover.load()
    if not accounts:
        print("No accounts cached. Run 'doctor' or 'discover' first.")
        return 1

    if args.account:
        picked = discover.find(accounts, args.account)
        if not picked:
            print(f"No page or IG account matching {args.account!r}. Known:")
            for a in accounts:
                print(f"  {a['page_name']} [{a['page_id']}] @{a['ig_username']}")
            return 1
        accounts = [picked]

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]
    platforms = ["instagram" if p in ("ig", "instagram") else
                 "facebook" if p in ("fb", "facebook") else p for p in platforms]
    bad = [p for p in platforms if p not in ("instagram", "facebook")]
    if bad:
        print(f"Unknown platform(s): {bad}. Use ig, fb, or ig,fb.")
        return 1

    if "instagram" in platforms and not any(a.get("ig_id") for a in accounts):
        print("Instagram was requested but no selected account has an IG account linked.")
        return 1
    if "facebook" in platforms and not any(a.get("page_id") for a in accounts):
        print("Facebook was requested but no page is available.")
        return 1

    sources = [Path(v) for v in args.videos] if args.videos else [config.VIDEO_DIR]
    videos = planner.find_videos(sources)
    if args.limit:
        videos = videos[: args.limit]

    tz = config.tz()
    start = (dt.date.fromisoformat(args.start) if args.start
             else dt.datetime.now(tz).date() + dt.timedelta(days=1))
    captions = planner.load_captions(config.PROJECT_DIR)

    if getattr(args, "dates", None):
        # Named dates with their own counts. --days walks forward one day at a
        # time, so it cannot say "Saturday and Sunday but not the Friday
        # between them"; this can.
        window = planner.parse_window(args.window)
        pairs = planner.parse_dated_counts(args.dates)
        wanted = sum(c for _, c in pairs)
        if wanted != len(videos):
            print(f"--dates asks for {wanted} post(s) but {len(videos)} video(s) "
                  f"were found. Add --limit {wanted}, or fix the counts.")
            return 1
        when_list = planner.build_slot_times_dated(pairs, window, tz)
        shape = ", ".join(f"{d} x{c} ({d.strftime('%a')})" for d, c in pairs)
        print(f"{len(videos)} video(s) on named dates: {shape}")
        print(f"within {args.window} local\n")
    elif args.days:
        # Spread the videos evenly over exactly N days, and evenly within each
        # day's window -- "an equal batch per day, throughout the day".
        window = planner.parse_window(args.window)
        when_list = planner.build_slot_times_even(
            start, len(videos), args.days, window, tz
        )
        counts = planner.per_day_counts(len(videos), args.days)
        shape = ", ".join(str(c) for c in counts)
        print(f"{len(videos)} video(s) over {args.days} day(s): {shape} per day")
        print(f"within {args.window} local\n")
    else:
        times = planner.parse_times(args.times)
        when_list = planner.build_slot_times(start, times, len(videos), tz)

    queue = planner.build(
        videos=videos,
        accounts=accounts,
        platforms=platforms,
        when_list=when_list,
        placement=args.placement,
        captions=captions,
        tz=tz,
    )

    # Carry forward any URL already known for these files.
    hosted = host.load_manifest()
    by_name = {v["name"]: v["url"] for v in hosted.values()}
    for slot in queue["slots"]:
        if slot["platform"] == "instagram":
            slot["public_url"] = by_name.get(slot["video_name"])

    planner.save(queue)
    print(planner.render(queue))
    print()
    missing = [s for s in queue["slots"]
               if s["platform"] == "instagram" and not s["public_url"]]
    if missing:
        print(f"{len(missing)} Instagram slot(s) still need a public URL -- run 'host'.")
    if not captions:
        print("No captions.csv found, so every caption is empty. Add captions.csv")
        print("with columns filename,caption and re-run plan.")
    print(f"\nQueue written to {config.QUEUE_PATH}")
    return 0


def cmd_preview(args) -> int:
    print(planner.render(planner.load()))
    return 0


# ------------------------------------------------------------------ host ----

def cmd_host(args) -> int:
    queue = planner.load()
    paths = sorted({Path(s["video"]) for s in queue["slots"]
                    if s["platform"] == "instagram"})
    if not paths:
        print("No Instagram slots in the queue, so nothing needs hosting.")
        return 0
    print(f"Hosting {len(paths)} file(s) on the Shopify Files CDN.")
    print("These are unlisted files; nothing on the storefront changes.\n")
    try:
        manifest = host.host_files(paths, force=args.force)
    except host.HostError as exc:
        print(f"\nHosting failed: {exc}")
        return 1
    by_name = {v["name"]: v["url"] for v in manifest.values()}
    for slot in queue["slots"]:
        if slot["platform"] == "instagram":
            slot["public_url"] = by_name.get(slot["video_name"])
    planner.save_atomic(queue)
    still = [s["slot_id"] for s in queue["slots"]
             if s["platform"] == "instagram" and not s["public_url"]]
    print()
    if still:
        print(f"Still missing a URL: {', '.join(still)}")
        return 1
    print("Every Instagram slot now has a public URL.")
    return 0


# ------------------------------------------------------------- normalise ----

def cmd_normalise(args) -> int:
    queue = planner.load()
    paths = sorted({Path(s["video"]) for s in queue["slots"]})
    missing = [p for p in paths if not p.exists()]
    if missing:
        print(f"{len(missing)} file(s) are missing on disk; fix the queue first.")
        for p in missing[:5]:
            print(f"  {p}")
        return 1

    print(f"Checking {len(paths)} file(s) for audio Instagram will reject.\n")
    changed = normalise.run(paths, force=args.force)
    if not changed:
        print("\nNothing needed changing.")
        return 0

    for slot in queue["slots"]:
        new = changed.get(slot["video_name"])
        if not new:
            continue
        slot["video"] = str(new)
        slot["video_name"] = new.name
        slot["video_meta"] = planner.probe(new)
        slot["warnings"] = planner.video_warnings(
            new, slot["video_meta"], [slot["platform"]]
        )
        # The old CDN copy is of the file with the bad audio track.
        slot["public_url"] = None
    planner.save_atomic(queue)

    print(f"\n{len(changed)} file(s) replaced; the queue now points at the fixed copies.")
    print("Their cached CDN URLs were cleared -- re-run 'host' before arming.")
    return 0


# ------------------------------------------------------------------- arm ----

def cmd_arm(args) -> int:
    queue = planner.load()
    print(planner.render(queue))
    print()

    if queue.get("problems"):
        print("Refusing to arm: the problems above have to be fixed first.")
        return 1

    pending = [s for s in queue["slots"] if s["status"] == "pending"]
    if not pending:
        print("Nothing pending to arm.")
        return 0

    # The de-branding gate. This is deliberately before the credential checks
    # and before --i-approve-posting: an approval is approval to post the
    # schedule, never approval to put a competitor's logo on the account.
    not_cleared = {}
    for slot in pending:
        status = slot.get("logo_status", "unknown")
        if status != "cleared":
            not_cleared.setdefault(status, []).append(slot["slot_id"])
    if not_cleared:
        total = sum(len(v) for v in not_cleared.values())
        print(f"Refusing to arm: {total} slot(s) are not cleared to post.")
        for status, ids in sorted(not_cleared.items()):
            print(f"  {status:16s} {len(ids):3d} slot(s)  e.g. {', '.join(ids[:4])}")
        print()
        print("Only logo_status 'cleared' may be armed. A render earns that from")
        print("a verifier that looked at its frames -- not from a detector")
        print("reporting nothing, and not from being re-rendered. Move the file")
        print("into videos/<batch>/cleared/ and re-run plan once it is verified.")
        return 1

    ig_missing = [s["slot_id"] for s in pending
                  if s["platform"] == "instagram" and not s["public_url"]]
    if ig_missing:
        print(f"Refusing to arm: these Instagram slots have no public URL: "
              f"{', '.join(ig_missing)}")
        print("Run 'host' first.")
        return 1

    if not args.i_approve_posting:
        print("=" * 72)
        print("This will commit the schedule above to Meta.")
        print(f"  Facebook: {sum(1 for s in pending if s['platform'] == 'facebook')} "
              "post(s) uploaded now and scheduled by Meta")
        print(f"  Instagram: {sum(1 for s in pending if s['platform'] == 'instagram')} "
              "slot(s) armed for the local runner to publish")
        print()
        print("Nothing has been sent. Re-run with --i-approve-posting to go ahead.")
        print("=" * 72)
        return 2

    accounts = {a["page_id"]: a for a in discover.load()}
    g = Graph(config.publish_token())
    fb_done = ig_done = failed = 0

    for slot in pending:
        if slot["platform"] == "facebook":
            account = accounts.get(slot["page_id"])
            token = (account or {}).get("page_token")
            if not token:
                slot["status"] = "failed"
                slot["last_error"] = "no page access token; re-run discover"
                failed += 1
                continue
            try:
                remote = facebook.schedule(g, slot, token)
            except (GraphError, RuntimeError) as exc:
                slot["status"] = "failed"
                slot["last_error"] = str(exc)
                failed += 1
                print(f"  {slot['slot_id']} FAILED -- {exc}")
            else:
                slot["status"] = "scheduled"
                slot["remote_id"] = remote
                fb_done += 1
                print(f"  {slot['slot_id']} scheduled with Meta ({remote}) "
                      f"for {slot['publish_at_local']}")
            planner.save_atomic(queue)
        else:
            slot["status"] = "armed"
            ig_done += 1
            print(f"  {slot['slot_id']} armed for {slot['publish_at_local']}")

    queue["armed"] = True
    queue["armed_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    planner.save_atomic(queue)

    print()
    print(f"Facebook scheduled: {fb_done}   Instagram armed: {ig_done}   failed: {failed}")
    if ig_done:
        print()
        print("Instagram needs the local runner. Register it with:")
        print("    python -m scheduler.cli install-task")
        print("Without it, armed Instagram slots will not publish.")
    return 1 if failed else 0


# ---------------------------------------------------------------- status ----

def cmd_status(args) -> int:
    queue = planner.load()
    print(planner.render(queue))

    counts: dict[str, int] = {}
    for slot in queue["slots"]:
        counts[slot["status"]] = counts.get(slot["status"], 0) + 1
    print()
    print("  ".join(f"{k}={v}" for k, v in sorted(counts.items())))

    if not args.remote:
        print("\nPass --remote to check against Meta directly.")
        return 0

    accounts = {a["page_id"]: a for a in discover.load()}
    g = Graph(config.publish_token())
    print("\nWhat Meta is holding:")
    for page_id, account in accounts.items():
        token = account.get("page_token")
        if not token:
            continue
        held = facebook.list_scheduled(g, page_id, token)
        print(f"  {account['page_name']}: {len(held)} scheduled post(s)")
        for post in held:
            when = post.get("scheduled_publish_time")
            when_str = (dt.datetime.fromtimestamp(int(when), dt.timezone.utc)
                        .astimezone(config.tz()).strftime("%Y-%m-%d %H:%M %Z")
                        if when else "?")
            print(f"    {post.get('id')}  {when_str}")
        if account.get("ig_id"):
            used, total = instagram.quota(g, account["ig_id"])
            print(f"  @{account['ig_username']}: {used}/{total} IG posts used in 24h")
    return 0


# ---------------------------------------------------------------- cancel ----

def cmd_shop_status(args) -> int:
    """Can these reels carry a tappable product yet, and if not, why not?

    Worth a command of its own because the answer changes outside this project
    -- it flips the day the Instagram Shop is approved in Commerce Manager --
    and because 'is the product showing on Instagram?' is otherwise guesswork.
    """
    g = Graph(config.publish_token())
    accounts = discover.load() or discover.run(config.get("META_PAGE_ID"))
    rows = [a for a in accounts if a.get("ig_id")]
    if not rows:
        print("No Instagram business account is reachable. Run 'discover'.")
        return 1

    query = args.query or config.product_query()
    rc = 0
    for acct in rows:
        print(f"@{acct['ig_username']}  (ig id {acct['ig_id']})")
        st = shop.status(g, acct["ig_id"], query, acct.get("page_token"))
        # Report what will ACTUALLY be tagged. The name search resolves to the
        # catalog parent, which images Evening Red; the runner and tag-live
        # both use the pinned id, so this must show the same thing or it
        # reports a colourway nothing is going to post.
        if config.product_tag_id() and not args.query:
            st["product_ids"] = [config.product_tag_id()]
            st["blocked_because"] = None
        flag = "true" if st["eligible"] else "false (unreliable -- see below)"
        print(f"  eligibility flag Meta   : {flag}")
        print(f"  catalogs available      : {len(st['catalogs'])}")
        for cat in st["catalogs"]:
            print(f"      {cat.get('catalog_id') or cat.get('id')}  "
                  f"{cat.get('catalog_name') or cat.get('name') or ''}")
        if config.product_tag_id() and not args.query:
            print(f"  pinned tag id           : {config.product_tag_id()} "
                  f"(Black, 7/8 Length, XS)")
        else:
            print(f"  searched for            : {query!r}")
        if st["product_ids"]:
            print(f"  taggable product ids    : {', '.join(st['product_ids'])}")
            print("  -> new reels will go out with a tappable product tag.")
            if not st["eligible"]:
                print("     The flag above says false; the tag still works. An")
                print("     approved hit from catalog_product_search is the")
                print("     evidence, not that field. Do not re-gate on it.")
        else:
            rc = 1
            print(f"  taggable product ids    : none -- {st['blocked_because']}")
            print("  -> new reels will go out untagged. Nothing is broken in")
            print("     this project; the Shop has to be approved on Meta's")
            print("     side first (Commerce Manager -> add Instagram as a")
            print("     sales channel, then wait for review).")
        print()
        print(f"  caption link (text only): {config.product_url()}")
        if st["product_ids"]:
            print("  That tag IS the clickable link, and it is uncapped. Meta's")
            print("  own help page exempts 'product links that are part of a")
            print("  business's existing commerce catalog' from the Meta One")
            print("  monthly limit, and the tag resolves to exactly this URL.")
        print("  Meta One's separate 'Add link' (8/month on Advanced, 16 Expert,")
        print("  24 Max) is Instagram-app-only -- no API, no desktop, no")
        print("  scheduler. It works on already-posted reels too.")
    return rc


def cmd_link_candidates(args) -> int:
    """Rank live reels so the scarce Meta One links go where they pay.

    Note what this is NOT for. Every reel already carries a tappable link to
    the product via its catalog product tag, and Meta exempts catalog product
    links from the Meta One monthly limit entirely -- so "a link on each post"
    is already solved, without a cap.

    This ranks reels for the *separate* 'Add link' feature, which puts a raw
    URL on a post and is limited (8/month on Advanced, 16 Expert, 24 Max).
    It is Instagram-app-only: no API, no desktop, no scheduler. Against a
    cadence of 25 reels a month that is a ranking problem, so this sorts what
    is live by engagement and hands back a worklist to do on the phone.
    """
    g = Graph(config.publish_token())
    accounts = discover.load() or discover.run(config.get("META_PAGE_ID"))
    rows = [a for a in accounts if a.get("ig_id")]
    if not rows:
        print("No Instagram business account is reachable. Run 'discover'.")
        return 1
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)
    rc = 0

    for acct in rows:
        try:
            media = g.paged(
                f"{acct['ig_id']}/media",
                {"fields": "id,permalink,caption,timestamp,media_type,"
                           "like_count,comments_count"},
                token=acct.get("page_token"),
                cap=200,
            )
        except Exception as exc:  # noqa: BLE001
            print(f"@{acct['ig_username']}: could not list media -- {exc}")
            rc = 1
            continue

        reels = []
        for m in media:
            ts = (m.get("timestamp") or "").replace("+0000", "+00:00")
            try:
                when = dt.datetime.fromisoformat(ts)
            except ValueError:
                continue
            if when < cutoff:
                continue
            if (m.get("media_type") or "") not in ("VIDEO", "REELS"):
                continue
            likes = m.get("like_count") or 0
            comments = m.get("comments_count") or 0
            reels.append((likes + comments * 3, likes, comments, when, m))

        if not reels:
            print(f"@{acct['ig_username']}: no reels in the last "
                  f"{args.days} days")
            continue

        reels.sort(key=lambda r: -r[0])
        print(f"@{acct['ig_username']} -- {len(reels)} reel(s) in the last "
              f"{args.days} days, best {min(args.top, len(reels))} first")
        print("  (score counts a comment as three likes)")
        print()
        for i, (score, likes, comments, when, m) in enumerate(reels[:args.top], 1):
            first = (m.get("caption") or "").splitlines()[0] if m.get("caption") else ""
            print(f"  {i}. {m.get('permalink')}")
            print(f"     {likes} likes, {comments} comments  "
                  f"(score {score})  {when:%Y-%m-%d}")
            print(f"     {first[:70]}")
        print()
        print("  Every reel above ALREADY links to the product through its")
        print("  catalog tag, which Meta exempts from the monthly limit.")
        print("  Only do the following if you want the raw URL on the post as")
        print("  well -- it spends one of the capped 'Add link' credits each.")
        print()
        print(f"  URL: {config.product_url()}")
        print("  On the phone, per reel: Options -> Edit -> Add link ->")
        print("  paste -> Done -> Done. (Instagram app only; there is no API")
        print("  and no desktop route. Works on already-posted reels.)")
    return rc


def cmd_tag_live(args) -> int:
    """Tag reels that are already on the account.

    The 25 reels from the Dec 2-8 run went out before the Shop was approved,
    so they are live and untagged. The product_tags edge on published media
    can fix that without re-posting anything.

    Default is a plan, not a write. These are public posts with real
    engagement on them, so the write only happens on an explicit --yes.
    """
    g = Graph(config.publish_token())
    accounts = discover.load() or discover.run(config.get("META_PAGE_ID"))
    rows = [a for a in accounts if a.get("ig_id")]
    if not rows:
        print("No Instagram business account is reachable. Run 'discover'.")
        return 1

    query = args.query or config.product_query()
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)
    rc = 0

    for acct in rows:
        ig_id, token = acct["ig_id"], acct.get("page_token")
        pinned = args.product_id or (
            [config.product_tag_id()] if config.product_tag_id() else [])
        if pinned:
            # An explicit id is trusted as given. review_status reads blank on
            # variant items here even though the parent group is approved, so
            # the search's approved-only filter would reject a perfectly
            # taggable colourway. Whether it really sticks is settled by the
            # readback after the write, not by a guess beforehand.
            #
            # Defaulting to the configured id matters: falling through to the
            # name search would resolve the PARENT item and tag a red legging.
            ids, reason = list(pinned), None
            src = "given" if args.product_id else "configured"
            print(f"using {src} product id(s): {', '.join(ids)}")
        else:
            ids, reason = shop.product_ids(g, ig_id, query, token)
        if not ids:
            print(f"@{acct['ig_username']}: nothing to tag with -- {reason}")
            rc = 1
            continue

        try:
            media = g.paged(
                f"{ig_id}/media",
                {"fields": "id,permalink,timestamp,media_type"},
                token=token, cap=200,
            )
        except Exception as exc:  # noqa: BLE001
            print(f"@{acct['ig_username']}: could not list media -- {exc}")
            rc = 1
            continue

        todo = []
        for m in media:
            ts = (m.get("timestamp") or "").replace("+0000", "+00:00")
            try:
                when = dt.datetime.fromisoformat(ts)
            except ValueError:
                continue
            if when < cutoff or (m.get("media_type") or "") not in ("VIDEO", "REELS"):
                continue
            if args.only and args.only not in (m.get("permalink") or "") \
                    and args.only != m["id"]:
                continue
            if shop.tag_landed(g, m["id"], token):
                continue  # already tagged; leave it alone
            todo.append(m)

        print(f"@{acct['ig_username']}: {len(todo)} untagged reel(s) in the "
              f"last {args.days} days; would tag with {', '.join(ids)}")
        if not args.yes:
            for m in todo:
                print(f"   would tag  {m.get('permalink')}")
            print()
            print("  This is a plan. These are live posts, so nothing was")
            print("  changed. Re-run with --yes to write the tags.")
            continue

        ok = bad = 0
        for m in todo:
            try:
                shop.tag_existing_verified(g, m["id"], ids, token)
            except Exception as exc:  # noqa: BLE001
                bad += 1
                rc = 1
                print(f"   FAILED  {m.get('permalink')} -- {exc}")
                continue
            landed = shop.read_tags(g, m["id"], token)
            got = {str(t.get("product_id")) for t in landed}
            if got and got >= set(ids):
                ok += 1
                names = ", ".join(sorted(
                    f"{t.get('name') or t.get('product_id')}"
                    for t in landed))
                print(f"   tagged  {m.get('permalink')}  -> {names}")
            elif landed:
                bad += 1
                rc = 1
                print(f"   WRONG TAG on {m.get('permalink')}: sent "
                      f"{','.join(ids)}, got {','.join(sorted(got))}")
            else:
                bad += 1
                rc = 1
                print(f"   accepted but tag did not stick  {m.get('permalink')}")
        print(f"  {ok} tagged, {bad} not.")
    return rc


def cmd_cancel(args) -> int:
    if args.post:
        # A one-off id, e.g. the reel a rehearsal left in Scheduled posts. It is
        # not in the queue, so resolve the page token from the cached accounts.
        page_id = config.get("META_PAGE_ID")
        token = (next((a for a in discover.load()
                       if a["page_id"] == page_id), {}) or {}).get("page_token")
        if not token:
            print(f"No page token for {page_id}; re-run discover.")
            return 1
        if not args.yes:
            print(f"Would delete Meta post {args.post} from page {page_id}.")
            print("Nothing changed. Re-run with --yes.")
            return 2
        if facebook.cancel(Graph(config.publish_token()), args.post, token):
            print(f"Deleted {args.post}.")
            return 0
        print(f"Could not delete {args.post} -- remove it in Business Suite.")
        return 1

    queue = planner.load()
    live = ("scheduled", "armed", "retry", "pending")
    if args.slot:
        wanted = {s.strip() for s in args.slot.split(",") if s.strip()}
        targets = [s for s in queue["slots"]
                   if s["slot_id"] in wanted and s["status"] in live]
        unknown = wanted - {s["slot_id"] for s in queue["slots"]}
        if unknown:
            print(f"No such slot: {', '.join(sorted(unknown))}")
            return 1
        if not targets:
            print("Those slots are not live (already posted, or cancelled).")
            return 0
    else:
        targets = [s for s in queue["slots"] if s["status"] in live]
    if not targets:
        print("Nothing to cancel.")
        return 0

    print(f"{len(targets)} slot(s) would be cancelled:")
    for s in targets:
        print(f"  {s['slot_id']}  {s['publish_at_local']}  {s['platform']}  {s['video_name']}")
    if not args.yes:
        print("\nNothing changed. Re-run with --yes to cancel these.")
        return 2

    accounts = {a["page_id"]: a for a in discover.load()}
    g = Graph(config.publish_token())
    for slot in targets:
        if slot["platform"] == "facebook" and slot.get("remote_id"):
            token = (accounts.get(slot["page_id"]) or {}).get("page_token")
            if token and facebook.cancel(g, slot["remote_id"], token):
                print(f"  {slot['slot_id']} removed from Meta")
            else:
                print(f"  {slot['slot_id']} could not be removed -- delete it in "
                      "Business Suite")
        slot["status"] = "cancelled"
        planner.save_atomic(queue)
    queue["armed"] = any(s["status"] in ("armed", "retry") for s in queue["slots"])
    planner.save_atomic(queue)
    print("\nDone. The Task Scheduler job can stay; it will find nothing to do.")
    return 0


# ----------------------------------------------------------- task install ---

def cmd_install_task(args) -> int:
    project = config.PROJECT_DIR
    if ".claude" in project.parts and "worktrees" in project.parts:
        print("Refusing to register a task from a git worktree.")
        print(f"  this copy: {project}")
        print("  worktrees are temporary, so the task would break when it is removed.")
        print("  Merge to main, then run install-task from the Desktop copy:")
        print(r"    C:\Users\keita\OneDrive\Desktop\celeste-social-scheduler")
        return 1

    # Run windowless. The task fires every few minutes, so a console-attached
    # command would flash a window at the user hundreds of times a day;
    # pythonw.exe opens none, and the runner already writes every action to
    # state/runner.log. run_task.pyw puts the project on sys.path, and paths
    # come from the package location rather than the working directory, so no
    # "cd" wrapper is needed either.
    launcher = project / "run_task.pyw"
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if pythonw.is_file() and launcher.is_file():
        cmd = f'"{pythonw}" "{launcher}"'
    else:
        missing = "pythonw.exe" if not pythonw.is_file() else launcher.name
        print(f"note: {missing} not found -- falling back to a console command, "
              "which will flash a window on every run.")
        cmd = f'cmd /c cd /d "{project}" && "{sys.executable}" -m scheduler.runner'
    schtasks = [
        "schtasks", "/Create", "/TN", TASK_NAME,
        "/TR", cmd,
        "/SC", "MINUTE", "/MO", str(args.every),
        "/F",
    ]
    print("Task to register:")
    print(f"  name:     {TASK_NAME}")
    print(f"  every:    {args.every} minute(s)")
    print(f"  working:  {project}")
    print(f"  command:  {cmd}")
    if not args.yes:
        print("\nNothing registered. Re-run with --yes to create it.")
        return 2
    out = subprocess.run(schtasks, capture_output=True, text=True)
    print(out.stdout.strip() or out.stderr.strip())
    if out.returncode != 0:
        print("\nIf this failed on permissions, run the same command in an "
              "elevated PowerShell.")
    return out.returncode


# How often the wake task gets the machine up while slots are due.
WAKE_EVERY_MIN = 30

WAKE_TASK_XML = """<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Wakes this machine while slots are due and publishes them. \
Instagram always needs this. Facebook normally does not -- Meta holds a \
scheduled post -- except for a slot Meta refused to hold, which the runner \
publishes itself.</Description>
  </RegistrationInfo>
  <Triggers>
{triggers}
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <Enabled>true</Enabled>
    <WakeToRun>true</WakeToRun>
    <StartWhenAvailable>true</StartWhenAvailable>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <ExecutionTimeLimit>PT30M</ExecutionTimeLimit>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{command}</Command>
      <Arguments>{arguments}</Arguments>
    </Exec>
  </Actions>
</Task>
"""


def cmd_install_wake_task(args) -> int:
    from xml.sax.saxutils import escape

    project = config.PROJECT_DIR
    if ".claude" in project.parts and "worktrees" in project.parts:
        print("Refusing to register a task from a git worktree.")
        return 1

    launcher = project / "run_task.pyw"
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if not launcher.is_file() or not pythonw.is_file():
        print("Need both run_task.pyw and pythonw.exe to register a silent task.")
        return 1

    queue = planner.load()
    now = dt.datetime.now(dt.timezone.utc)
    def needs_this_machine_awake(slot: dict) -> bool:
        """Does publishing this slot depend on this machine being up?

        Instagram always does: there is no server-side schedule for a reel, so
        the runner publishes every one of them.

        Facebook normally does not -- Meta is handed a scheduled_publish_time
        at arming and holds the post. The exception is a slot left 'armed',
        which means Meta refused to hold it (the page spam block of
        2026-12-12), so the runner has to publish that one too. Those were
        missing from this list, and 8 of the 25 it refused fall between
        midnight and 7am, which is exactly when a laptop is asleep.
        """
        if slot["platform"] == "instagram":
            return slot["status"] in ("armed", "retry", "pending", "scheduled")
        return slot["status"] in ("armed", "retry")

    times = sorted(
        dt.datetime.fromisoformat(s["publish_at_utc"].replace("Z", "+00:00"))
        for s in queue["slots"]
        if needs_this_machine_awake(s)
    )
    times = [t for t in times if t > now]
    if not times:
        print("No Instagram slots still ahead; nothing to wake for.")
        return 0

    # ONE repeating trigger, not one per slot. Task Scheduler refuses more
    # than 48 triggers of the same type in a single task -- "The task XML
    # contains too many nodes of the same type" -- so a trigger per slot
    # stopped registering the moment the queue grew past 48 upcoming slots.
    # That is not hypothetical: this task sat Ready with no next run at all
    # from 2026-12-08 while 963 slots were queued behind it, because the
    # registration had been failing and the failure looked like a task that
    # simply had nothing to do. A repetition covers any number of slots in
    # one node, so it cannot break again at a particular queue size.
    #
    # The cost is granularity: a slot publishes at the first wake at or after
    # its time, so up to WAKE_EVERY_MIN minutes late. Slots are an hour apart
    # and the runner's late cutoff is hours, so that is harmless.
    first = max(now + dt.timedelta(minutes=2),
                times[0] - dt.timedelta(minutes=WAKE_EVERY_MIN))
    last = times[-1] + dt.timedelta(minutes=WAKE_EVERY_MIN + 5)
    triggers = (
        "    <TimeTrigger>\n"
        f"      <StartBoundary>{first.astimezone().strftime('%Y-%m-%dT%H:%M:%S')}"
        "</StartBoundary>\n"
        f"      <EndBoundary>{last.astimezone().strftime('%Y-%m-%dT%H:%M:%S')}"
        "</EndBoundary>\n"
        f"      <Repetition><Interval>PT{WAKE_EVERY_MIN}M</Interval></Repetition>\n"
        "    </TimeTrigger>"
    )
    xml = WAKE_TASK_XML.format(
        triggers=triggers,
        command=escape(str(pythonw)),
        arguments=escape(f'"{launcher}"'),
    )

    print(f"Wake task to register: {WAKE_TASK_NAME}")
    print(f"  {len(times)} slot(s) need this machine awake, first "
          f"{times[0].astimezone():%Y-%m-%d %H:%M}, last "
          f"{times[-1].astimezone():%Y-%m-%d %H:%M} (local)")
    print(f"  one trigger repeating every {WAKE_EVERY_MIN} min across that span, "
          f"so a slot can publish up to {WAKE_EVERY_MIN} min late")
    print("  Wake timers must also be enabled in Windows power settings, or the")
    print("  machine will not actually wake:")
    print("    powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1")
    print("    powercfg /setdcvalueindex SCHEME_CURRENT SUB_SLEEP RTCWAKE 1")
    print("    powercfg /setactive SCHEME_CURRENT")
    if not args.yes:
        print("\nNothing registered. Re-run with --yes to create it.")
        return 2

    # schtasks /XML insists on UTF-16.
    tmp = config.STATE_DIR / "_waketask.xml"
    config.ensure_state()
    tmp.write_text(xml, encoding="utf-16")
    try:
        out = subprocess.run(
            ["schtasks", "/Create", "/TN", WAKE_TASK_NAME, "/XML", str(tmp), "/F"],
            capture_output=True, text=True,
        )
        print(out.stdout.strip() or out.stderr.strip())
        return out.returncode
    finally:
        tmp.unlink(missing_ok=True)


def cmd_remove_task(args) -> int:
    # WAKE_TASK_NAME is registered separately (see install-wake-task) and is
    # easy to forget: left behind it would keep waking the machine at times
    # that no longer mean anything. Remove both, and do not treat "does not
    # exist" as a failure.
    worst = 0
    for name in (TASK_NAME, WAKE_TASK_NAME):
        out = subprocess.run(
            ["schtasks", "/Delete", "/TN", name, "/F"],
            capture_output=True, text=True,
        )
        text = (out.stdout or out.stderr or "").strip()
        if out.returncode != 0 and "cannot find" in text.lower():
            print(f"{name}: not registered")
            continue
        print(f"{name}: {text}")
        worst = worst or out.returncode
    return worst


# ------------------------------------------------------------------- main ---

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="scheduler",
        description="Schedule video posts to Facebook pages and Instagram.",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="check credentials, scopes and accounts")

    d = sub.add_parser("discover", help="list reachable pages and IG accounts")
    d.add_argument("--page-id", help="also probe this page id directly")

    p = sub.add_parser("plan", help="build the schedule")
    p.add_argument("--videos", action="append",
                   help="folder or file of videos; repeat for several "
                        "(default: ./videos)")
    p.add_argument("--platforms", default="ig,fb", help="ig, fb, or ig,fb")
    p.add_argument("--account", help="page name, page id, or @handle")
    p.add_argument("--times", default="09:00,13:00,18:00",
                   help="local posting times, e.g. 09:00,13:00,18:00")
    p.add_argument("--days", type=int,
                   help="spread the videos evenly over exactly N days; times "
                        "are then derived from --window instead of --times")
    p.add_argument("--dates",
                   help="explicit dates and counts, YYYY-MM-DD:N,YYYY-MM-DD:N "
                        "-- for a run with gaps, e.g. 2026-12-12:19,2026-12-13:20. "
                        "Each day's posts spread evenly across --window. "
                        "Overrides --days, --times and --start")
    p.add_argument("--window", default="09:00-20:00",
                   help="with --days: the local span each day's posts spread "
                        "across, e.g. 09:00-20:00")
    p.add_argument("--start", help="first posting date, YYYY-MM-DD (default: tomorrow)")
    p.add_argument("--placement", default="reels", choices=["reels", "feed"])
    p.add_argument("--limit", type=int, help="use only the first N videos")

    sub.add_parser("preview", help="print the current schedule")

    h = sub.add_parser("host", help="upload videos so Instagram can fetch them")
    h.add_argument("--force", action="store_true", help="re-upload even if cached")

    n = sub.add_parser("normalise",
                       help="rewrite audio Instagram would reject, picture untouched")
    n.add_argument("--force", action="store_true", help="redo files already fixed")

    t = sub.add_parser("test-post",
                       help="rehearse one video end to end; publishes nothing "
                            "unless --publish")
    t.add_argument("selector",
                   help="1-based index in queue order, a slot_id prefix, or a filename")
    t.add_argument("--publish", action="store_true",
                   help="actually make both posts live")
    t.add_argument("--placement", choices=["reels", "feed"])
    t.add_argument("--keep", action="store_true",
                   help="leave the rehearsal's Facebook reel in Scheduled posts "
                        "so it can be inspected (it will publish on its own)")

    a = sub.add_parser("arm", help="commit the schedule to Meta")
    a.add_argument("--i-approve-posting", action="store_true",
                   dest="i_approve_posting",
                   help="required: confirms the queue above may be sent")

    s = sub.add_parser("status", help="queue state, optionally checked against Meta")
    s.add_argument("--remote", action="store_true", help="query Meta too")

    sh = sub.add_parser("shop-status",
                        help="can reels carry a product tag yet, and if not why")
    sh.add_argument("--query", help="product to search the catalog for "
                                    "(default: the configured product)")

    lc = sub.add_parser("link-candidates",
                        help="rank live reels by engagement, to spend the "
                             "few Meta One links where they pay")
    lc.add_argument("--top", type=int, default=8,
                    help="how many to show (default 8, the Meta One Advanced "
                         "monthly 'Add link' allowance; Expert 16, Max 24)")
    lc.add_argument("--days", type=int, default=30,
                    help="only reels posted in the last N days (default 30)")

    tl = sub.add_parser("tag-live",
                        help="add the product tag to reels ALREADY posted "
                             "(prints a plan unless --yes)")
    tl.add_argument("--days", type=int, default=30,
                    help="only reels posted in the last N days (default 30)")
    tl.add_argument("--query", help="product to search the catalog for")
    tl.add_argument("--product-id", action="append", metavar="ID",
                    help="tag this exact product id instead of searching. "
                         "Needed for a specific colourway: the catalog's "
                         "parent item images Evening Red, so Black has to be "
                         "named by its own variant id. Repeatable.")
    tl.add_argument("--only", metavar="PERMALINK_OR_ID",
                    help="act on this one reel only (substring match on the "
                         "permalink, or an exact media id) -- use it to prove "
                         "a tag sticks before touching the rest")
    tl.add_argument("--yes", action="store_true",
                    help="actually write the tags to live posts")

    c = sub.add_parser("cancel", help="unschedule everything not yet posted")
    c.add_argument("--yes", action="store_true")
    c.add_argument("--post", metavar="ID",
                   help="remove one Meta post by id instead of the whole queue "
                        "(for a test-post left scheduled)")
    c.add_argument("--slot", metavar="IDS",
                   help="cancel only these slot ids, comma separated "
                        "(e.g. 007-ig,007-fb) instead of the whole queue")

    r = sub.add_parser("run-due", help="publish Instagram slots that are due now")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--max-late", type=int, default=runner.DEFAULT_MAX_LATE_HOURS)

    i = sub.add_parser("install-task", help="register the Task Scheduler job")
    i.add_argument("--every", type=int, default=5, help="minutes between checks")
    i.add_argument("--yes", action="store_true")

    iw = sub.add_parser("install-wake-task",
                        help="register a task that wakes the machine at each "
                             "Instagram slot time")
    iw.add_argument("--yes", action="store_true")

    sub.add_parser("remove-task", help="delete both Task Scheduler jobs")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cmd = args.command

    if cmd == "doctor":
        return doctor.run()
    if cmd == "discover":
        rows = discover.run(args.page_id or config.get("META_PAGE_ID"))
        if not rows:
            print("No pages reachable with this token.")
            return 1
        for r in discover.redacted(rows):
            ig = f"@{r['ig_username']} ({r['ig_id']})" if r["ig_id"] else "no IG linked"
            print(f"{r['page_name']}  [{r['page_id']}]  {ig}")
        print(f"\nSaved to {config.ACCOUNTS_PATH}")
        return 0
    if cmd == "plan":
        return cmd_plan(args)
    if cmd == "preview":
        return cmd_preview(args)
    if cmd == "host":
        return cmd_host(args)
    if cmd == "normalise":
        return cmd_normalise(args)
    if cmd == "test-post":
        return testpost.run(args.selector, args.publish, args.placement, args.keep)
    if cmd == "arm":
        return cmd_arm(args)
    if cmd == "status":
        return cmd_status(args)
    if cmd == "shop-status":
        return cmd_shop_status(args)
    if cmd == "link-candidates":
        return cmd_link_candidates(args)
    if cmd == "tag-live":
        return cmd_tag_live(args)
    if cmd == "cancel":
        return cmd_cancel(args)
    if cmd == "run-due":
        return runner.main(
            ["--max-late", str(args.max_late)] + (["--dry-run"] if args.dry_run else [])
        )
    if cmd == "install-task":
        return cmd_install_task(args)
    if cmd == "install-wake-task":
        return cmd_install_wake_task(args)
    if cmd == "remove-task":
        return cmd_remove_task(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
