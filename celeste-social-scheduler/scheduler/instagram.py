"""Instagram publishing.

Instagram has no scheduling parameter. The publish call is immediate, so a
scheduled Instagram post means something on this machine has to wake up at the
slot time and publish it -- that is what runner.py does.

Publishing is two steps: create a container pointing at a public video URL, wait
for Meta to finish fetching and transcoding it, then publish the container.
Containers expire 24 hours after creation, so the container is created at
publish time, never in advance.
"""
from __future__ import annotations

import time

from . import config
from .graph import Graph, GraphError

CONTAINER_POLL_SECONDS = 5
CONTAINER_TIMEOUT = 600


class NotReady(RuntimeError):
    """Container is still processing; the caller may retry later."""


def create_container(
    g: Graph,
    ig_id: str,
    video_url: str,
    caption: str,
    placement: str = "reels",
    token: str | None = None,
    product_ids: list[str] | None = None,
    kind: str = "video",
    cover_url: str | None = None,
) -> str:
    """Build a container. `product_ids` makes the reel shoppable.

    `cover_url` sets the reel's cover frame. It is optional and reel-only: a
    slot that does not carry one produces exactly the request this function
    sent before cover support existed, and an image container never gets it
    (the parameter is refused there).

    There is no link parameter here -- see scheduler/shop.py for why a URL in
    the caption is the most a scheduled reel can carry, and why a product tag
    is the only tappable route to the product. Pass product_ids only when
    shop.product_ids() returned some: a tag for an account with no approved
    Shop is rejected and would cost the post.
    """
    if kind == "image":
        # A feed image takes image_url and NO media_type. Sending media_type
        # IMAGE is rejected, and sending REELS on an image container is
        # accepted and then fails at processing time -- the worst shape,
        # because the slot looks fine until the post is already lost.
        data = {
            "image_url": video_url,
            "caption": caption or "",
        }
    else:
        data = {
            "video_url": video_url,
            "caption": caption or "",
        }
        # A video is ALWAYS media_type REELS. There is no longer any other
        # kind of Instagram video: Meta deprecated the VIDEO value, and a
        # container that asks for it is refused outright with
        #   (100/2207067) Unsupported media type VIDEO: ... Use the REELS
        #   media type to publish a video to your Instagram feed.
        # That is not a soft warning. On 2026-12-16 a batch built with
        # placement="feed" on video slots put 197 reels on this path; the
        # first 16 to come due burned three attempts each and failed, and
        # across the whole queue zero videos had ever published from a feed
        # placement against 129 from reels.
        #
        # So placement no longer chooses the media type -- it only chooses
        # whether the reel ALSO shows in the profile grid, which is what
        # "feed" meant for a video in the first place. share_to_feed is the
        # parameter that does that, and it is true either way here because
        # both placements want the grid.
        data["media_type"] = "REELS"
        data["share_to_feed"] = "true"
        if cover_url:
            # Instagram fetches this image the same way it fetches the video,
            # so it must be a public URL, not a local path. Given no cover,
            # Instagram picks its own frame -- which is the old behaviour.
            data["cover_url"] = cover_url
    if product_ids:
        from . import shop
        # The tag shape follows the media, not the caller: a photo's tags are
        # refused without x/y positions, and a reel's take the product id
        # alone. See shop.tags_param.
        data["product_tags"] = shop.tags_param(
            product_ids, positioned=(kind == "image")
        )
    payload = g.post(f"{ig_id}/media", data=data, token=token)
    container = payload.get("id")
    if not container:
        raise RuntimeError(f"container creation returned no id: {payload}")
    return container


def container_status(g: Graph, container_id: str, token: str | None = None) -> dict:
    return g.get(
        container_id,
        params={"fields": "status_code,status"},
        token=token,
    )


def wait_container(
    g: Graph,
    container_id: str,
    token: str | None = None,
    timeout: int = CONTAINER_TIMEOUT,
) -> None:
    deadline = time.time() + timeout
    last = "UNKNOWN"
    while time.time() < deadline:
        info = container_status(g, container_id, token)
        last = info.get("status_code") or "UNKNOWN"
        if last == "FINISHED":
            return
        if last == "ERROR":
            raise RuntimeError(f"Meta could not process the media: {info.get('status')}")
        if last == "EXPIRED":
            raise RuntimeError("container expired before it was published")
        time.sleep(CONTAINER_POLL_SECONDS)
    raise NotReady(f"container still {last} after {timeout}s")


def publish(g: Graph, ig_id: str, container_id: str, token: str | None = None) -> str:
    payload = g.post(
        f"{ig_id}/media_publish",
        data={"creation_id": container_id},
        token=token,
    )
    media_id = payload.get("id")
    if not media_id:
        raise RuntimeError(f"media_publish returned no id: {payload}")
    return media_id


def permalink(g: Graph, media_id: str, token: str | None = None) -> str | None:
    try:
        return g.get(media_id, params={"fields": "permalink"}, token=token).get("permalink")
    except GraphError:
        return None


def quota(g: Graph, ig_id: str, token: str | None = None) -> tuple[int, int]:
    """(used, total) posts in the rolling 24h window."""
    try:
        payload = g.get(
            f"{ig_id}/content_publishing_limit",
            params={"fields": "config,quota_usage"},
            token=token,
        )
    except GraphError:
        return 0, config.IG_DAILY_LIMIT
    data = (payload.get("data") or [{}])[0]
    total = (data.get("config") or {}).get("quota_total", config.IG_DAILY_LIMIT)
    return data.get("quota_usage", 0), total


def publish_now(
    g: Graph,
    ig_id: str,
    video_url: str,
    caption: str,
    placement: str = "reels",
    token: str | None = None,
    product_ids: list[str] | None = None,
    kind: str = "video",
    cover_url: str | None = None,
) -> dict:
    """Full create-wait-publish cycle. Raises on anything that is not a success."""
    used, total = quota(g, ig_id, token)
    if used >= total:
        raise RuntimeError(f"Instagram publishing quota exhausted ({used}/{total} in 24h)")
    container = create_container(
        g, ig_id, video_url, caption, placement, token, product_ids, kind,
        cover_url,
    )
    wait_container(g, container, token)
    media_id = publish(g, ig_id, container, token)
    return {
        "media_id": media_id,
        "container_id": container,
        "permalink": permalink(g, media_id, token),
        "product_ids": list(product_ids or []),
    }
