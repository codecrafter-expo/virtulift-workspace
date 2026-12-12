"""Instagram product tagging -- and why a reel cannot carry a clickable link.

TWO DIFFERENT THINGS GET CONFUSED HERE, so both are written down.

1. A clickable outbound link on a reel. Meta One's Advanced tier sells "links
   in organic posts and reels", but that link is attached in the Instagram
   app's composer. The Content Publishing API's reel container has no link,
   website_url or cta parameter at all -- the documented parameter set is
   media_type, video_url, caption, share_to_feed, collaborators, cover_url,
   audio_name, user_tags, location_id, thumb_offset, trial_params,
   product_tags, branded_content_sponsor_ids, is_paid_partnership,
   is_ai_generated, poll_attachment, is_comment_prompt_used and access_token.
   None of those is a link. So anything published by this scheduler CANNOT
   carry a Meta One link, however many the subscription allows. A URL written
   into the caption is plain text on Instagram: readable, not tappable.

2. A product tag. This one the API does support, and it is the only tappable
   route to the product that an automated publisher can create. It needs an
   approved Instagram Shop; until there is one, Meta reports
   shopping_product_tag_eligibility = false and returns an empty
   available_catalogs list, and a container sent with product_tags is
   rejected.

Everything here is written to degrade: if tagging is not available the caller
posts an untagged reel and logs the reason. A missing shop must never cost a
post.

Docs: developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/product-tagging
"""
from __future__ import annotations

import json
import time

from .graph import Graph, GraphError

# Only an 'approved' product actually renders a tag. Meta does NOT error when
# you publish a tag for an unapproved product -- it silently drops it -- so the
# status is checked here rather than trusted.
APPROVED = "approved"


def eligible(g: Graph, ig_id: str, token: str | None = None) -> bool:
    """What Meta reports for shopping_product_tag_eligibility.

    Report this; do NOT gate on it. On 2026-12-11 the Shop for @celestelamourr
    was live -- /available_catalogs returned the catalog with shop_name set,
    and catalog_product_search returned the V10.0 legging with
    review_status 'approved' -- while this field still answered false. It was
    false for the whole of the Dec 2-8 run too, so it is not merely slow to
    flip; it cannot be read as "tagging is off".

    The authority is an approved product coming back from
    catalog_product_search, because those are the very ids product_tags takes.
    See product_ids() below.
    """
    try:
        payload = g.get(
            ig_id, {"fields": "shopping_product_tag_eligibility"}, token=token
        )
    except (GraphError, RuntimeError):
        return False
    return bool(payload.get("shopping_product_tag_eligibility"))


def catalogs(g: Graph, ig_id: str, token: str | None = None) -> list[dict]:
    """Catalogs this account may tag from. Empty until the Shop is approved."""
    try:
        payload = g.get(f"{ig_id}/available_catalogs", token=token)
    except (GraphError, RuntimeError):
        return []
    return payload.get("data") or []


def search(
    g: Graph,
    ig_id: str,
    catalog_id: str,
    query: str,
    token: str | None = None,
    limit: int = 25,
) -> list[dict]:
    """Products in `catalog_id` matching `query`.

    catalog_product_search is the documented source of the ids that
    product_tags accepts. The ids on /{catalog-id}/products are catalog item
    ids and are NOT known to be interchangeable with these, so resolve through
    here rather than reusing an id read off the catalog.
    """
    try:
        payload = g.get(
            f"{ig_id}/catalog_product_search",
            {"catalog_id": catalog_id, "q": query, "limit": limit},
            token=token,
        )
    except (GraphError, RuntimeError):
        return []
    return payload.get("data") or []


def product_ids(
    g: Graph,
    ig_id: str,
    query: str,
    token: str | None = None,
    max_tags: int = 1,
) -> tuple[list[str], str | None]:
    """Resolve `query` to product ids ready for a container's product_tags.

    Returns (ids, reason_it_is_empty). A reason is always given when the list
    is empty, because "no tag on the reel" is something the log has to be able
    to explain afterwards.

    max_tags defaults to 1: Meta's reel limit is 30 but the IG User Media
    reference says 5, and one product per reel is what these posts want in any
    case. Over-tagging a single-product reel buys nothing.

    This deliberately does NOT consult shopping_product_tag_eligibility.
    That field read false on 2026-12-11 while the search returned an approved
    product, so gating on it kept tagging switched off on an account that was
    ready. An approved hit here is the evidence; the flag is only reported.
    """
    cats = catalogs(g, ig_id, token)
    if not cats:
        return [], ("no catalog is available to this Instagram account "
                    "(the Shop is not attached yet)")
    for cat in cats:
        hits = search(g, ig_id, cat.get("catalog_id") or cat.get("id"), query, token)
        approved = [h for h in hits if (h.get("review_status") or "").lower() == APPROVED]
        if not approved and hits:
            return [], (f"{len(hits)} product(s) matched {query!r} but none are "
                        "approved for tagging yet")
        if approved:
            return [str(h["product_id"]) for h in approved[:max_tags]], None
    return [], f"no product in any available catalog matched {query!r}"


def tags_param(ids: list[str], positioned: bool = False) -> str:
    """product_tags as the API wants it: a JSON array of {product_id}.

    A reel takes product_id alone. A FEED IMAGE additionally requires x and y,
    and Instagram does not warn about it -- it refuses the container outright
    with "Missing Product Tag Positions for Media: Product tag positions are
    required for photo media" (code 100, subcode 2207036), and the slot burns
    an attempt on a post that was never going to work.

    That is not theory. On 2026-12-12 the image run reused the reel shape for
    photos, and slots 098-ig, 099-ig and 100-ig each spent all three attempts
    on this error and were retired before a single image went out. Every
    Instagram image slot in the queue would have gone the same way.

    x and y are fractions of the image measured from its top-left corner,
    0.0-1.0. Two tags must not share a point, so several are spread across the
    middle band rather than all pinned to the centre.
    """
    ids = [str(i) for i in ids]
    if not positioned:
        return json.dumps([{"product_id": i} for i in ids])
    n = len(ids)
    out = []
    for k, pid in enumerate(ids):
        x = 0.5 if n == 1 else round(0.25 + 0.5 * k / (n - 1), 4)
        out.append({"product_id": pid, "x": x, "y": 0.5})
    return json.dumps(out)


def tag_landed(g: Graph, media_id: str, token: str | None = None) -> bool | None:
    """Did the tag survive publication? True / False / None if unanswerable.

    Sending product_tags is not the same as the reel carrying them. Meta
    accepts a container with a tag it will not render -- an unapproved or
    withdrawn product is dropped on publish without an error anywhere -- so
    the only honest confirmation is reading the field back off the live media.

    None means the question could not be answered (the field was refused or
    the call failed), which must not be reported as a missing tag.
    """
    try:
        payload = g.get(media_id, {"fields": "product_tags"}, token=token)
    except (GraphError, RuntimeError):
        return None
    tags = payload.get("product_tags")
    if tags is None:
        return False
    if isinstance(tags, dict):
        tags = tags.get("data")
    return bool(tags)


def read_tags(g: Graph, media_id: str, token: str | None = None) -> list[dict]:
    """The product tags actually on a live post, as Meta reports them.

    tag_landed() answers yes/no; this is for when the question is *which*
    product is showing -- a colourway tag is only right if the variant that
    came back is the one that was sent.
    """
    try:
        payload = g.get(f"{media_id}/product_tags", token=token)
    except (GraphError, RuntimeError):
        return []
    return payload.get("data") or []


def tag_existing(
    g: Graph,
    media_id: str,
    ids: list[str],
    token: str | None = None,
) -> None:
    """Add a product tag to a reel that is ALREADY PUBLISHED.

    This edits live public content: the tag appears on the account the moment
    it succeeds, and the reel's viewers see it. Nothing here is a dry run --
    callers must have the owner's go-ahead before reaching this. The caller,
    not this function, is responsible for that.

    The edge accepts the same {product_id} shape the container takes.
    """
    if not ids:
        raise ValueError("refusing to post an empty product_tags edit")
    g.post(
        f"{media_id}/product_tags",
        {"updated_tags": tags_param(ids)},
        token=token,
    )


def tag_existing_verified(
    g: Graph,
    media_id: str,
    ids: list[str],
    token: str | None = None,
    attempts: int = 4,
) -> bool:
    """Tag a live reel and confirm it took, retrying the transient refusals.

    Two things observed tagging 25 live reels on 2026-12-11, both of which
    look permanent and are not:

    - subcode 2207037 "Cannot Tag Product ... may not have permission" came
      back for 3 of 25 and every one of them succeeded on a later attempt
      with the identical product id. It is throttling wearing a permissions
      error's clothes.
    - the write succeeds and the tag reads back empty for a few seconds, so
      checking immediately reports a drop that did not happen.

    Hence: sleep before reading, and treat a refusal as worth retrying.
    Returns True only on a confirmed readback.
    """
    last = None
    for attempt in range(attempts):
        if attempt:
            time.sleep(6 * attempt)
        try:
            tag_existing(g, media_id, ids, token)
        except (GraphError, RuntimeError) as exc:
            last = exc
            continue
        time.sleep(4)
        got = {str(t.get("product_id")) for t in read_tags(g, media_id, token)}
        if got >= set(ids):
            return True
    if last is not None:
        raise last
    return False


def status(g: Graph, ig_id: str, query: str, token: str | None = None) -> dict:
    """Everything needed to answer 'can this account tag products yet?'."""
    elig = eligible(g, ig_id, token)
    cats = catalogs(g, ig_id, token)
    ids, reason = product_ids(g, ig_id, query, token)
    return {
        "ig_id": ig_id,
        "eligible": elig,
        "catalogs": cats,
        "query": query,
        "product_ids": ids,
        "blocked_because": reason,
    }
