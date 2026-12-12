"""The comment under a post -- and why it cannot be pinned from here.

A comment is a second shot at the same shopper: it sits under the reel, it is
the first thing tapped after the caption, and on Facebook its links are live.
This module writes one, reads it back, and never claims more than it can
prove.

WHAT THE API CAN DO (all four verified live on 2026-12-12 against the Celeste
page and @celestelamourr, with the test comments deleted afterwards):

  Instagram comment   POST /{ig-media-id}/comments   {message}      WORKS
  Facebook comment    POST /{fb-video-id}/comments   {message}      WORKS
  pin a comment       -- no endpoint on either platform --          NO
  product tag on a
  Facebook reel       -- no field or edge on a page reel --         NO

WHY PINNING IS NOT HERE, in the API's own words.

Instagram: POST to a comment id enumerates the one parameter it takes --

    (#100) The parameter hide is required.

hide, and nothing else. There is no /pin edge ("Tried accessing nonexisting
field (pin)"), and IG Media has no pinned_comment field. Meta's own IG Comment
reference lists hide/unhide and replies, and no pin operation.

Facebook: worse than a refusal, because it looks like a success. POST to a
page comment id answers {"success": true} for is_pinned, for pinned, for pin
-- and for a parameter called zzz that does not exist. It rubber-stamps
anything. is_pinned is then not readable back ("Tried accessing nonexisting
field (is_pinned)"), so there is no way to confirm a pin ever happened. A
success response that cannot be verified is not a feature; treating it as one
would be exactly the mistake that let a dropped product tag be reported as a
tagged reel.

So pinning is a phone job: one long-press on the comment, "Pin comment". It
takes about five seconds per post and nothing here can do it. PIN_SUPPORTED
stays False until Meta ships an endpoint that reads back.
"""
from __future__ import annotations

import time

from .graph import Graph, GraphError

# Set to True only when a pin can be WRITTEN and READ BACK. See the module
# docstring: Facebook returning {"success": true} does not count.
PIN_SUPPORTED = False

PIN_INSTRUCTION = (
    "Pinning is not in the API. On the post: long-press the comment -> "
    "Pin comment (Instagram), or the comment's ... menu -> Pin (Facebook)."
)


def comment_ig(g: Graph, media_id: str, message: str, token: str | None = None) -> str:
    """Comment on a published Instagram media. Returns the comment id."""
    if not (message or "").strip():
        raise ValueError("refusing to post an empty Instagram comment")
    payload = g.post(f"{media_id}/comments", data={"message": message}, token=token)
    cid = payload.get("id")
    if not cid:
        raise RuntimeError(f"IG comment returned no id: {payload}")
    return cid


def comment_fb(g: Graph, video_id: str, message: str, token: str | None = None) -> str:
    """Comment on a published Facebook reel. Returns the comment id.

    The target is the VIDEO id that video_reels handed back -- the same value
    the queue stores as remote_id. The post_id Meta also reports is NOT usable
    here: /{post_id}/comments answers "(#12) singular statuses API is
    deprecated for versions v2.4 and higher". {page_id}_{post_id} works too,
    but the video id needs no assembling.
    """
    if not (message or "").strip():
        raise ValueError("refusing to post an empty Facebook comment")
    payload = g.post(f"{video_id}/comments", data={"message": message}, token=token)
    cid = payload.get("id")
    if not cid:
        raise RuntimeError(f"FB comment returned no id: {payload}")
    return cid


def read_comment(g: Graph, comment_id: str, platform: str,
                 token: str | None = None) -> dict:
    """The comment as Meta reports it, or {} if it cannot be read.

    The text field differs by platform: Instagram calls it text, Facebook
    calls it message.
    """
    fields = "id,text,timestamp" if platform == "instagram" else "id,message,created_time"
    try:
        return g.get(comment_id, {"fields": fields}, token=token)
    except (GraphError, RuntimeError):
        return {}


def comment_text_of(payload: dict) -> str:
    return payload.get("text") or payload.get("message") or ""


def post_comment(g: Graph, platform: str, target_id: str, message: str,
                 token: str | None = None) -> str:
    if platform == "instagram":
        return comment_ig(g, target_id, message, token)
    if platform == "facebook":
        return comment_fb(g, target_id, message, token)
    raise ValueError(f"unknown platform {platform!r}")


def post_comment_verified(g: Graph, platform: str, target_id: str, message: str,
                          token: str | None = None, attempts: int = 3) -> str | None:
    """Comment, then read it back. Returns the comment id, or None.

    Reading it back matters for the same reason it matters for product tags:
    Meta accepts a write and then does not necessarily keep it. Retries are
    spaced because comment creation is rate-limited per account and the first
    refusal after a burst of posts is usually temporary.

    Raises only if every attempt raised; a write that succeeded but could not
    be confirmed returns the id anyway, with the caller free to record that it
    is unconfirmed.
    """
    last_exc = None
    for attempt in range(attempts):
        if attempt:
            time.sleep(5 * attempt)
        try:
            cid = post_comment(g, platform, target_id, message, token)
        except (GraphError, RuntimeError) as exc:
            last_exc = exc
            continue
        time.sleep(2)
        got = comment_text_of(read_comment(g, cid, platform, token))
        if got.strip() == (message or "").strip():
            return cid
        # Written but not confirmed. Do not post it again -- that is how a
        # post ends up with the same comment twice.
        return cid
    if last_exc is not None:
        raise last_exc
    return None


def delete_comment(g: Graph, comment_id: str, token: str | None = None) -> bool:
    try:
        g.delete(comment_id, token=token)
        return True
    except (GraphError, RuntimeError):
        return False
