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

from .graph import Graph, GraphError

# Only an 'approved' product actually renders a tag. Meta does NOT error when
# you publish a tag for an unapproved product -- it silently drops it -- so the
# status is checked here rather than trusted.
APPROVED = "approved"


def eligible(g: Graph, ig_id: str, token: str | None = None) -> bool:
    """True once the account is attached to an approved Instagram Shop.

    This is the single gate. It is not a permissions signal: a token with every
    publishing scope still gets false until the Shop exists.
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
    """
    if not eligible(g, ig_id, token):
        return [], ("account has no approved Instagram Shop "
                    "(shopping_product_tag_eligibility is false)")
    cats = catalogs(g, ig_id, token)
    if not cats:
        return [], "no catalog is available to this Instagram account"
    for cat in cats:
        hits = search(g, ig_id, cat.get("catalog_id") or cat.get("id"), query, token)
        approved = [h for h in hits if (h.get("review_status") or "").lower() == APPROVED]
        if not approved and hits:
            return [], (f"{len(hits)} product(s) matched {query!r} but none are "
                        "approved for tagging yet")
        if approved:
            return [str(h["product_id"]) for h in approved[:max_tags]], None
    return [], f"no product in any available catalog matched {query!r}"


def tags_param(ids: list[str]) -> str:
    """product_tags as the API wants it: a JSON array of {product_id}.

    Reels take product_id only -- x/y coordinates are for feed images.
    """
    return json.dumps([{"product_id": str(i)} for i in ids])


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
