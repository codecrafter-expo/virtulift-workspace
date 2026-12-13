"""Tell a designed static apart from a frame Meta pulled out of a video ad.

An ad account's adimages edge is not a photo library. Celeste's returned 432
images on 2026-12-12; only 194 were statics anyone made on purpose. The other
238 were frames Meta extracts from video ads and files in the same place, with
nothing on the image object to mark them.

That cost a day of the Facebook image schedule. Instagram looked fine purely by
luck -- its feed refuses anything outside 0.8-1.91 and the frames are 9:16, so
the aspect gate dropped them by accident. Facebook accepts any aspect and took
all 432, and ten UGC frames caught mid-sentence went out on the page before the
owner spotted them. An aspect filter is not a quality filter; it only looked
like one.

Call classify() once per run and keep the result. It pages the creatives, which
is the expensive part.
"""

from __future__ import annotations

from .graph import Graph

# Meta's own names for a frame it extracted. A creative somebody uploaded keeps
# its filename ('oct12-offer-b1g1f.jpg_105'); an extracted one gets these.
EXTRACTED_NAMES = {"untitled", "bytes", ""}


def classify(g: Graph, account_id: str) -> tuple[set[str], set[str]]:
    """Return (hashes used by video creatives, hashes used by image creatives).

    The authoritative test: walk the account's creatives and collect every image
    hash each one references. A hash reachable from a creative that carries a
    video is that video's thumbnail. Hashes live in four different places on a
    creative and missing any one of them silently misfiles an asset.
    """
    video: set[str] = set()
    image: set[str] = set()
    fields = ("id,name,image_hash,video_id,object_story_spec,asset_feed_spec")
    for c in g.paged(f"{account_id}/adcreatives",
                     params={"fields": fields, "limit": 100}):
        oss = c.get("object_story_spec") or {}
        video_data = oss.get("video_data") or {}
        link_data = oss.get("link_data") or {}
        hashes = set()
        for h in (c.get("image_hash"), video_data.get("image_hash"),
                  link_data.get("image_hash")):
            if h:
                hashes.add(h)
        for im in ((c.get("asset_feed_spec") or {}).get("images") or []):
            if im.get("hash"):
                hashes.add(im["hash"])
        if c.get("video_id") or video_data:
            video |= hashes
        else:
            image |= hashes
    return video, image


def is_video_still(asset_id: str | None, asset_title: str | None,
                   video: set[str], image: set[str]) -> bool:
    """True if this asset is a frame from a video rather than a real static.

    A hash on an image creative and no video creative is trusted outright. One
    on any video creative is a still. For an asset on no creative we can read --
    about 30 of the 432 -- the name decides, which agreed with the creative map
    everywhere the two could both be checked.
    """
    if asset_id and asset_id in image and asset_id not in video:
        return False
    if asset_id and asset_id in video:
        return True
    return (asset_title or "").strip().lower() in EXTRACTED_NAMES


def looks_extracted(name: str | None) -> bool:
    """Name-only heuristic, for when no creative map is to hand.

    Deliberately does NOT look at aspect ratio. It is tempting: the frames are
    all 9:16 and most statics are square. But 39 of Celeste's 194 real statics
    are also 9:16 -- 941x1672 (28), 1080x1935 (6), 1080x1910 (5) -- because they
    were built for Stories. A 0.7 aspect cut would throw away every one of them.
    Shape says which placement an asset was made for, never whether a person
    made it.

    Weaker than is_video_still; use that whenever the creatives can be read.
    """
    stem = (name or "").strip()
    if stem.lower() in EXTRACTED_NAMES:
        return True
    return stem.rsplit(".", 1)[0].isdigit()     # 40.jpg, 39.jpg -- frame numbers
