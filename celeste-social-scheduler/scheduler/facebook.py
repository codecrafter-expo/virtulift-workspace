"""Facebook page publishing.

Facebook schedules natively: hand Meta a scheduled_publish_time and it holds the
post and publishes it on time. Nothing has to be running on this machine
afterwards, which is why Facebook slots are armed once and then left alone.

Reels and feed videos use different endpoints. Reels is the default because
9:16 creative belongs there.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import requests

from .graph import Graph, GraphError

REEL_CHUNK_TIMEOUT = 900


def _unix(iso_utc: str) -> int:
    when = dt.datetime.fromisoformat(iso_utc.replace("Z", "+00:00"))
    return int(when.timestamp())


def schedule_reel(
    g: Graph,
    page_id: str,
    page_token: str,
    video_path: Path,
    caption: str,
    publish_at_utc: str,
) -> str:
    """Three-phase reel upload, finished in the SCHEDULED state."""
    size = video_path.stat().st_size

    start = g.post(
        f"{page_id}/video_reels",
        data={"upload_phase": "start"},
        token=page_token,
    )
    video_id = start.get("video_id")
    upload_url = start.get("upload_url")
    if not video_id or not upload_url:
        raise GraphError({"error": {"message": f"reel start returned {start}"}}, 500,
                         f"{page_id}/video_reels")

    with video_path.open("rb") as fh:
        resp = requests.post(
            upload_url,
            data=fh,
            headers={
                "Authorization": f"OAuth {page_token}",
                "offset": "0",
                "file_size": str(size),
                "Content-Type": "application/octet-stream",
            },
            timeout=REEL_CHUNK_TIMEOUT,
        )
    if resp.status_code != 200:
        raise RuntimeError(
            f"reel byte upload failed for {video_path.name}: "
            f"HTTP {resp.status_code} {resp.text[:300]}"
        )

    finish = g.post(
        f"{page_id}/video_reels",
        params={
            "video_id": video_id,
            "upload_phase": "finish",
            "video_state": "SCHEDULED",
            "scheduled_publish_time": _unix(publish_at_utc),
            "description": caption or "",
        },
        token=page_token,
    )
    if not finish.get("success", True):
        raise RuntimeError(f"reel finish rejected: {finish}")
    return video_id


def schedule_feed_video(
    g: Graph,
    page_id: str,
    page_token: str,
    video_path: Path,
    caption: str,
    publish_at_utc: str,
    file_url: str | None = None,
) -> str:
    """Scheduled feed video. Uses a hosted URL when one exists, else the bytes."""
    data = {
        "description": caption or "",
        "published": "false",
        "scheduled_publish_time": str(_unix(publish_at_utc)),
    }
    if file_url:
        data["file_url"] = file_url
        payload = g.post(f"{page_id}/videos", data=data, token=page_token)
    else:
        with video_path.open("rb") as fh:
            payload = g.post(
                f"{page_id}/videos",
                data=data,
                files={"source": (video_path.name, fh, "video/mp4")},
                token=page_token,
            )
    vid = payload.get("id")
    if not vid:
        raise RuntimeError(f"feed video returned no id: {payload}")
    return vid


def schedule_photo(
    g: Graph,
    page_id: str,
    page_token: str,
    image_url: str,
    caption: str,
    publish_at_utc: str,
) -> str:
    """Scheduled photo post from a public URL.

    Facebook schedules this itself, exactly as it does a feed video, so nothing
    on this machine has to be awake at slot time. The caption goes in `caption`
    -- a photo has no `description`, and sending one silently posts an image
    with no words under it.
    """
    payload = g.post(
        f"{page_id}/photos",
        data={
            "url": image_url,
            "caption": caption or "",
            "published": "false",
            "scheduled_publish_time": str(_unix(publish_at_utc)),
        },
        token=page_token,
    )
    pid = payload.get("id") or payload.get("post_id")
    if not pid:
        raise RuntimeError(f"photo post returned no id: {payload}")
    return pid


def schedule_asset(
    g: Graph,
    page_id: str,
    page_token: str,
    slot: dict,
    media_url: str,
) -> str:
    """Schedule a slot whose media is an ad-account asset, by URL.

    Nothing is downloaded. A video goes up as a scheduled FEED video rather
    than a reel: the reels edge wants the bytes pushed through its own upload
    phases, and these assets live on a URL, so a feed video is the shape that
    can actually be scheduled from one.
    """
    if slot.get("asset_kind") == "image":
        return schedule_photo(
            g, page_id, page_token, media_url, slot["caption"],
            slot["publish_at_utc"],
        )
    return schedule_feed_video(
        g, page_id, page_token, None, slot["caption"],
        slot["publish_at_utc"], file_url=media_url,
    )


def schedule(
    g: Graph,
    slot: dict,
    page_token: str,
) -> str:
    # An ad-library slot has no file on this disk at all.
    if slot.get("asset_kind") and not slot.get("public_url"):
        from . import adlib, config as _config
        media_url = adlib.resolve(
            g, slot, _config.get("META_AD_ACCOUNT_ID"), page_token
        )
        return schedule_asset(g, slot["page_id"], page_token, slot, media_url)
    path = Path(slot["video"])
    if slot.get("placement") == "feed":
        return schedule_feed_video(
            g, slot["page_id"], page_token, path, slot["caption"],
            slot["publish_at_utc"], slot.get("public_url"),
        )
    return schedule_reel(
        g, slot["page_id"], page_token, path, slot["caption"], slot["publish_at_utc"]
    )


def list_scheduled(g: Graph, page_id: str, page_token: str) -> list[dict]:
    """What Meta currently holds as scheduled for this page."""
    try:
        return list(
            g.paged(
                f"{page_id}/scheduled_posts",
                params={"fields": "id,scheduled_publish_time,message,created_time"},
                token=page_token,
            )
        )
    except GraphError:
        return []


def cancel(g: Graph, post_id: str, page_token: str) -> bool:
    try:
        g.delete(post_id, token=page_token)
        return True
    except GraphError:
        return False
