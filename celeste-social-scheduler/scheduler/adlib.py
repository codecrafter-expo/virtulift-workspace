"""Ad-account media: the asset library behind a repurposed-ad slot.

These posts do not come from a file on this disk. They are the creatives this
ad account has already run, and they already sit on Meta's own CDN. So the slot
stores the ASSET ID, never a URL, and the URL is fetched again moments before
the post goes out.

That is not an optimisation, it is the only thing that works. An ad video's
`source` is a signed CDN link that expires in hours; a queue built tonight for
a slot tomorrow afternoon would carry a dead link to every one of them. Asking
the Graph API at publish time costs one request and can never go stale.

It also means nothing is downloaded and nothing is uploaded to the Shopify
Files CDN. scheduler/host.py exists because a local .mp4 has no public URL --
these assets already have one, from a host Instagram is happy to fetch from.
"""
from __future__ import annotations

from .graph import Graph, GraphError

VIDEO = "video"
IMAGE = "image"


class AssetGone(RuntimeError):
    """The asset no longer resolves. The slot cannot be published."""


def resolve_video(g: Graph, video_id: str, token: str | None = None) -> str:
    """Fresh public URL for an ad video."""
    try:
        got = g.get(str(video_id), params={"fields": "id,source"}, token=token)
    except GraphError as exc:
        raise AssetGone(f"ad video {video_id} did not resolve: {exc}") from exc
    url = (got or {}).get("source")
    if not url:
        # A video still in processing, or one whose permission was withdrawn,
        # answers 200 with no source rather than an error. Treat a missing URL
        # exactly like a missing video: refusing here costs one slot, while
        # handing Instagram an empty video_url costs the container AND leaves
        # a half-made post behind.
        raise AssetGone(f"ad video {video_id} returned no source url")
    return url


def resolve_image(g: Graph, image_hash: str, account_id: str,
                  token: str | None = None) -> str:
    """Fresh public URL for an ad image, by hash.

    An image hash is only meaningful inside its ad account, so this goes
    through the account's adimages edge rather than fetching an object id.
    `permalink_url` is preferred where present: it does not carry an
    expiry, while `url` is signed.
    """
    try:
        got = g.get(f"{account_id}/adimages",
                    params={"fields": "hash,url,permalink_url,width,height",
                            "hashes": f'["{image_hash}"]'},
                    token=token)
    except GraphError as exc:
        raise AssetGone(f"ad image {image_hash} did not resolve: {exc}") from exc
    rows = (got or {}).get("data") or []
    if not rows:
        raise AssetGone(f"ad image {image_hash} is not in {account_id}")
    row = rows[0]
    url = row.get("permalink_url") or row.get("url")
    if not url:
        raise AssetGone(f"ad image {image_hash} returned no url")
    return url


def resolve(g: Graph, slot: dict, account_id: str, token: str | None = None) -> str:
    """Public URL for whatever asset this slot names."""
    kind = slot.get("asset_kind")
    asset = slot.get("asset_id")
    if not asset:
        raise AssetGone("slot carries no asset_id")
    if kind == VIDEO:
        return resolve_video(g, asset, token)
    if kind == IMAGE:
        return resolve_image(g, asset, account_id, token)
    raise AssetGone(f"unknown asset_kind {kind!r}")
