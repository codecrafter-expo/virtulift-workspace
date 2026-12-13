"""Single-video test post, with a rehearsal mode that publishes nothing.

Why a rehearsal mode exists: Instagram has no unpublished state. The Content
Publishing API's only two steps are "create a container" and "publish that
container", and the second one is immediately public to followers. So the way
to test the Instagram path without posting is to stop between the two: create
the container and wait for Meta to report FINISHED. By then Meta has fetched
the file from the public URL, transcoded it, checked the format and accepted
the caption -- everything except the last call. Unpublished containers expire
by themselves after 24 hours, so a rehearsal leaves nothing behind.

Facebook does have an unpublished state, so the rehearsal schedules the reel
far enough out that it cannot fire during a campaign, and leaves it in the
page's Scheduled posts where it can be opened and looked at.

    rehearse  -> CDN upload + FB scheduled reel + IG container, nothing public
    publish   -> the same, then the two calls that make both posts live
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from . import config, discover, facebook, host, instagram, planner
from .graph import Graph, GraphError

# Reels accept a much narrower scheduling window than feed videos: past about a
# week out Meta rejects the finish call with code 100 / subcode 2325005. Six days
# is inside that window, and the rehearsal deletes the held reel afterwards
# unless --keep is passed, so nothing is left that could fire on its own.
REHEARSAL_LEAD_DAYS = 6

# How many Instagram containers to build before believing a rejection.
CONTAINER_ATTEMPTS = 2


def _fmt(ok: bool) -> str:
    return "[  ok  ]" if ok else "[ FAIL ]"


def _slots_for(queue: dict, video_name: str) -> dict[str, dict]:
    return {
        s["platform"]: s
        for s in queue["slots"]
        if s["video_name"] == video_name
    }


def resolve(queue: dict, selector: str) -> str:
    """Accept a slot_id prefix, a filename, or a 1-based index in queue order."""
    names: list[str] = []
    for s in queue["slots"]:
        if s["platform"] == "instagram":
            names.append(s["video_name"])

    if selector.isdigit():
        idx = int(selector)
        if not 1 <= idx <= len(names):
            raise SystemExit(f"index {idx} is outside 1..{len(names)}")
        return names[idx - 1]

    for s in queue["slots"]:
        if s["slot_id"].startswith(selector) or s["video_name"] == selector:
            return s["video_name"]
    raise SystemExit(f"no slot matches {selector!r}")


def run(
    selector: str,
    publish: bool = False,
    placement: str | None = None,
    keep: bool = False,
) -> int:
    queue = planner.load()
    video_name = resolve(queue, selector)
    slots = _slots_for(queue, video_name)
    ig_slot = slots.get("instagram")
    fb_slot = slots.get("facebook")
    if not ig_slot and not fb_slot:
        print(f"{video_name} has no slots in the queue.")
        return 1

    ref = ig_slot or fb_slot
    path = Path(ref["video"])
    meta = ref.get("video_meta") or {}
    mode = "PUBLISH -- both posts go live" if publish else "REHEARSAL -- nothing is published"

    print("Celeste social scheduler -- single video test")
    print("=" * 72)
    print(f"mode      {mode}")
    print(f"video     {video_name}")
    print(f"path      {path}")
    print(f"specs     {meta.get('duration', 0):.1f}s  "
          f"{meta.get('width')}x{meta.get('height')}  "
          f"{(meta.get('size_bytes') or 0) / 1e6:.1f} MB  "
          f"audio={'yes' if meta.get('has_audio') else 'NO'}")
    print(f"page      {ref.get('page_name')}  [{ref.get('page_id')}]")
    print(f"instagram @{ref.get('ig_username')}  ({ref.get('ig_id')})")
    print("=" * 72)

    if not path.exists():
        print(f"{_fmt(False)} file is missing on disk")
        return 1

    # ---------------------------------------------------------------- host --
    print("\n1. Host the file so Instagram can fetch it")
    try:
        manifest = host.host_files([path])
    except host.HostError as exc:
        print(f"{_fmt(False)} {exc}")
        return 1
    url = None
    for entry in manifest.values():
        if entry["name"] == video_name:
            url = entry["url"]
    if not url:
        print(f"{_fmt(False)} no CDN URL came back")
        return 1
    print(f"{_fmt(True)} {url}")
    ok, ctype = host.verify_public(url)
    print(f"{_fmt(ok)} serves publicly as {ctype}")
    if not ok:
        return 1
    if ig_slot:
        ig_slot["public_url"] = url
        planner.save_atomic(queue)

    # --------------------------------------------------------------- graph --
    try:
        g = Graph(config.publish_token())
    except SystemExit:
        print(f"\n{_fmt(False)} no publish token; set META_PUBLISH_TOKEN")
        return 1
    accounts = {a["page_id"]: a for a in discover.load()}
    page_token = (accounts.get(ref["page_id"]) or {}).get("page_token")
    if not page_token:
        print(f"\n{_fmt(False)} no page token for {ref['page_id']}; re-run discover")
        return 1

    results: dict[str, str] = {}

    # ------------------------------------------------------------ facebook --
    if fb_slot:
        place = placement or fb_slot.get("placement") or "reels"
        print(f"\n2. Facebook ({place})")
        when = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=REHEARSAL_LEAD_DAYS)
        when_iso = when.strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            if publish:
                video_id = _publish_reel_now(
                    g, fb_slot["page_id"], page_token, path, fb_slot["caption"]
                )
                print(f"{_fmt(True)} published, video id {video_id}")
                results["facebook"] = f"https://www.facebook.com/reel/{video_id}"
            else:
                video_id = facebook.schedule_reel(
                    g, fb_slot["page_id"], page_token, path,
                    fb_slot["caption"], when_iso,
                )
                print(f"{_fmt(True)} uploaded and held as SCHEDULED, video id {video_id}")
                print(f"           Meta accepted the bytes, the caption and a "
                      f"publish time of {when_iso}")
                held = facebook.list_scheduled(g, fb_slot["page_id"], page_token)
                seen = any(video_id in str(p.get("id", "")) for p in held)
                print(f"{_fmt(True)} page is holding {len(held)} scheduled post(s)"
                      + (" including this one" if seen else ""))
                if keep:
                    print("           --keep: leaving it in Scheduled posts. It WILL "
                          "publish on its own")
                    print("           unless you delete it: "
                          f"python -m scheduler.cli cancel --post {video_id} --yes")
                    results["facebook"] = f"scheduled, NOT deleted, id {video_id}"
                elif facebook.cancel(g, video_id, page_token):
                    print(f"{_fmt(True)} deleted again -- nothing left on the page")
                    results["facebook"] = "upload path verified, test reel removed"
                else:
                    print(f"{_fmt(False)} could NOT delete {video_id} -- remove it "
                          "in Business Suite")
                    results["facebook"] = f"scheduled and still there, id {video_id}"
        except (GraphError, RuntimeError) as exc:
            print(f"{_fmt(False)} {exc}")
            return 1

    # ----------------------------------------------------------- instagram --
    if ig_slot:
        print("\n3. Instagram (reels)")
        used, total = instagram.quota(g, ig_slot["ig_id"], page_token)
        print(f"{_fmt(used < total)} publishing quota {used}/{total} in the last 24h")
        try:
            # Meta's 2207076 ("Media upload has failed") is often transient and
            # says nothing about the file: the same bytes at the same URL have
            # failed once and then been accepted on the next attempt, with a
            # known-good control passing alongside the failure. So one error is
            # not a verdict -- build a fresh container and ask again before
            # calling the file bad. The scheduled runner does the same thing by
            # retrying the slot (runner.MAX_ATTEMPTS).
            container = None
            for attempt in range(1, CONTAINER_ATTEMPTS + 1):
                container = instagram.create_container(
                    g, ig_slot["ig_id"], url, ig_slot["caption"],
                    ig_slot.get("placement") or "reels", page_token,
                )
                print(f"{_fmt(True)} container created, id {container}"
                      + (f" (attempt {attempt})" if attempt > 1 else ""))
                print("           waiting for Meta to fetch and transcode it...")
                try:
                    instagram.wait_container(g, container, page_token)
                    break
                except RuntimeError as exc:
                    if attempt == CONTAINER_ATTEMPTS:
                        raise
                    print(f"           attempt {attempt} failed -- {exc}")
                    print("           this error is often transient; trying once more")
            print(f"{_fmt(True)} container FINISHED -- Meta accepted the file and caption")
            if publish:
                media_id = instagram.publish(g, ig_slot["ig_id"], container, page_token)
                link = instagram.permalink(g, media_id, page_token)
                print(f"{_fmt(True)} published, media id {media_id}")
                results["instagram"] = link or f"media id {media_id}"
            else:
                print("           stopping here; media_publish NOT called")
                print("           the container expires on its own in 24h")
                results["instagram"] = f"container ready (not published), id {container}"
        except (GraphError, RuntimeError, instagram.NotReady) as exc:
            print(f"{_fmt(False)} {exc}")
            return 1

    print("\n" + "=" * 72)
    for platform, value in results.items():
        print(f"{platform:10} {value}")
    print("=" * 72)
    if publish:
        print("Both posts are live.")
    else:
        print("Nothing was published. The whole path was exercised except the")
        print("two calls that make a post public. Re-run with --publish to finish.")
    return 0


def _publish_reel_now(
    g: Graph, page_id: str, page_token: str, path: Path, caption: str
) -> str:
    """Same three-phase upload as facebook.schedule_reel, finished PUBLISHED."""
    import requests

    size = path.stat().st_size
    start = g.post(
        f"{page_id}/video_reels", data={"upload_phase": "start"}, token=page_token
    )
    video_id = start.get("video_id")
    upload_url = start.get("upload_url")
    if not video_id or not upload_url:
        raise RuntimeError(f"reel start returned {start}")
    with path.open("rb") as fh:
        resp = requests.post(
            upload_url,
            data=fh,
            headers={
                "Authorization": f"OAuth {page_token}",
                "offset": "0",
                "file_size": str(size),
                "Content-Type": "application/octet-stream",
            },
            timeout=facebook.REEL_CHUNK_TIMEOUT,
        )
    if resp.status_code != 200:
        raise RuntimeError(
            f"reel byte upload failed: HTTP {resp.status_code} {resp.text[:300]}"
        )
    finish = g.post(
        f"{page_id}/video_reels",
        params={
            "video_id": video_id,
            "upload_phase": "finish",
            "video_state": "PUBLISHED",
            "description": caption or "",
        },
        token=page_token,
    )
    if not finish.get("success", True):
        raise RuntimeError(f"reel finish rejected: {finish}")
    return video_id
