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


def schedule(
    g: Graph,
    slot: dict,
    page_token: str,
) -> str:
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
