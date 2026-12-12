"""Facebook page publishing.

Facebook schedules natively: hand Meta a scheduled_publish_time and it holds the
post and publishes it on time. Nothing has to be running on this machine
afterwards, which is why Facebook slots are armed once and then left alone.

Reels and feed videos use different endpoints. Reels is the default because
9:16 creative belongs there.
"""
from __future__ import annotations

import json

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
    product_ids: list[str] | None = None,
) -> str:
    """Scheduled feed video. Uses a hosted URL when one exists, else the bytes.

    `product_ids` is sent, and Facebook throws it away. That is established,
    not suspected. Three independent checks on 2026-12-12, against a page whose
    commerce account is ENABLED on the same catalog Instagram tags from:

      1. The parameter is not validated at all. `/{page}/videos` accepts
         product_items=["not_a_product"], =["1"], and even a wrong-shaped
         {"a":"b"} -- every one reaches the video-fetch stage without a
         complaint. A parameter Facebook actually stored would reject a
         nonsense id. Contrast call_to_action on the same edge, which answers
         'call_to_action[type] must be one of the following values: SHOP_NOW,
         ...' -- that is what a parsed parameter looks like.
      2. A real post published with it shows no product card, signed in.
         No field or edge reads a tag back either: product_tags,
         product_items, tagged_products and attachments are all
         "nonexisting field" on a page video.
      3. Meta's own composer offers none. Business Suite's reel composer has
         "Tags" (discovery keywords) and "Tag brand" (branded content), and
         the post composer has no product control at all.

    The cause is that Facebook now turns every page video into a Reel -- its
    own composer says "All videos you post on Facebook are now reels" -- and a
    Facebook Reel carries neither a product tag nor a call-to-action button. A
    SHOP_NOW call_to_action is accepted by the API and renders nothing.

    So product tagging is Instagram-only, and the Facebook caption must not
    promise a tag. It is still sent here because it costs nothing and would
    begin working if Meta restored the surface -- never because it works.
    Before trusting it, repeat check 1: if a nonsense product id is refused,
    something changed.
    """
    data = {
        "description": caption or "",
        "published": "false",
        "scheduled_publish_time": str(_unix(publish_at_utc)),
    }
    if product_ids:
        data["product_items"] = json.dumps([str(p) for p in product_ids])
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


def publish_now(
    g: Graph,
    slot: dict,
    page_token: str,
    media_url: str | None = None,
) -> str:
    """Publish a Facebook slot immediately, with no scheduled_publish_time.

    The fallback for a slot Meta would not accept as scheduled. On 2026-12-12
    the page earned a spam block -- code 368, subcode 1390008, "We limit how
    often you can post ... to help protect the community" -- after 121 video
    posts were scheduled back to back, and it refused the last 25 outright.
    It is not an endpoint quirk: /videos and /video_reels were both refused in
    the same minute while /photos kept taking posts without a single failure,
    so what is blocked is posting VIDEO to this page, and the only cure is
    time.

    That left the 25 slots with no route, because arming is the only moment
    the Facebook half of this scheduler ever talks to Meta. This gives it a
    second one: the runner can publish a Facebook slot at its own slot time,
    exactly as it already does for Instagram, so a block during arming costs
    the native schedule and not the post.

    Native scheduling is still the better route and is still tried first --
    Meta holds the post and nothing here has to be awake. This is what
    happens when Meta will not hold it.
    """
    url = media_url or slot.get("public_url")
    if slot.get("asset_kind") == "image":
        payload = g.post(
            f"{slot['page_id']}/photos",
            data={"url": url, "caption": slot.get("caption") or ""},
            token=page_token,
        )
        pid = payload.get("id") or payload.get("post_id")
        if not pid:
            raise RuntimeError(f"photo post returned no id: {payload}")
        return pid

    data = {"description": slot.get("caption") or ""}
    product_ids = slot.get("product_ids_intended")
    if product_ids:
        # Sent, and thrown away by Facebook -- see schedule_feed_video.
        data["product_items"] = json.dumps([str(i) for i in product_ids])
    if url:
        data["file_url"] = url
        payload = g.post(f"{slot['page_id']}/videos", data=data, token=page_token)
    else:
        path = Path(slot["video"])
        with path.open("rb") as fh:
            payload = g.post(
                f"{slot['page_id']}/videos",
                data=data,
                files={"source": (path.name, fh, "video/mp4")},
                token=page_token,
            )
    vid = payload.get("id")
    if not vid:
        raise RuntimeError(f"video post returned no id: {payload}")
    return vid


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
        product_ids=slot.get("product_ids_intended"),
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
    # An image slot carries no local file at all -- `video` is None -- so it
    # must be dispatched before anything touches Path(slot["video"]).
    if slot.get("asset_kind") == "image":
        return schedule_photo(
            g, slot["page_id"], page_token, slot["public_url"],
            slot["caption"], slot["publish_at_utc"],
        )
    path = Path(slot["video"])
    if slot.get("placement") == "feed":
        return schedule_feed_video(
            g, slot["page_id"], page_token, path, slot["caption"],
            slot["publish_at_utc"], slot.get("public_url"),
            product_ids=slot.get("product_ids_intended"),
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
