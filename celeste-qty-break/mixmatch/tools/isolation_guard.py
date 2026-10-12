"""Isolation guard for the mix-and-match build.

The whole build rests on one promise: the ORIGINAL pack product and its tc-pack template are
never touched, so they stay a working rollback. This script is what makes that promise checkable
instead of merely intended. Run --snapshot once before any write, then run it bare after every
write; a non-zero exit means something drifted and the build must stop.

    python tools/isolation_guard.py --snapshot     # record the baseline (do this first)
    python tools/isolation_guard.py                # verify nothing protected has moved

Checks
  1. ORIGINAL product 7999863226419: status, handle, templateSuffix, collection set, and every
     variant price are byte-identical to the baseline.
  2. templates/product.tc-pack.json is unchanged in the MAIN theme and in the review theme.
  3. The MAIN theme is resolved live by role, never from a constant. (shopify_api.LIVE_THEME_ID
     is stale - it still says 145734172723 while the real main theme is 146022301747 - so this
     file deliberately ignores it.)
  4. The review theme is not the MAIN theme.
  5. If the new mix-and-match product exists, it is in NONE of the collections that the legacy
     AutomaticBasic discounts target. That exclusion is the only thing making "one Function owns
     every cent" true, so it is verified rather than assumed.
"""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
import shopify_api as api

api.API_VERSION = "2025-10"

ORIGINAL_PRODUCT = "gid://shopify/Product/7999863226419"   # UltraSculpt High-Rise Pocket Legging Packs
REVIEW_THEME = "gid://shopify/OnlineStoreTheme/146288148531"
PROTECTED_FILES = ["templates/product.tc-pack.json"]
BASELINE = ROOT / "baseline" / "isolation-baseline.json"

# Every collection targeted by an ACTIVE legacy automatic discount, enumerated from the admin on
# 2026-10-12 (all 11 of them, not guessed from names). The new product must stay out of all of
# these or a legacy AutomaticBasic rule competes with the Function.
#
# Deliberately NOT in this set:
#   buy-2-get-1-free        - manual, but no active discount targets it. It drives offer LABELS,
#                             so the new product is still removed from it (wrong promise to show
#                             next to "Buy 3, Get 2 Free") - that is a copy bug, not a price bug.
#   free-item-code-eligible - a smart collection matching almost the whole catalogue
#                             (VENDOR != Gymshark AND TYPE != mws_apo_generated). No active
#                             discount targets it and a product cannot practically leave it.
DISCOUNT_SCOPED_COLLECTIONS = {
    "offer-volume-break",        # Buy 2 Save 10% / Buy 3 Save 20%
    "tc-ladder-leggings-core",   # 2/3/4/6-Pack price  (smart, on tag 'tc-ladder:leggings-core')
    "offer-2for59-3495",         # Buy 2 For $59, 4 For $118 ($34.95 styles)
    "offer-2for59-3995",         # Buy 2 For $59, 4 For $118 ($39.95 styles)
    "offer-2for69-3995",         # Buy 2 For $69, 4 For $138 ($39.95 styles)
    "offer-2for69-4495",         # Buy 2 For $69, 4 For $138 ($44.95 styles)
}

# "6-Pack Bundle" is the one active automatic that targets a PRODUCT rather than a collection.
# It lists the original only; if the new product is ever added to it, the Function stops being
# the single source of truth for this page's pricing.
PRODUCT_SCOPED_DISCOUNT = "gid://shopify/DiscountAutomaticNode/1468772778035"

# The old working copy, retired 2026-10-12. It was ACTIVE and published with a literal U+2122 in
# its handle - a crawlable duplicate of the page the brand-SERP work is trying to rank. Nothing
# was deleted, so it can come back by accident; the guard makes that loud.
RETIRED_PRODUCT = "gid://shopify/Product/8007036370995"

# Tags that pull a product into a discount-scoped smart collection, or that drive an offer label
# contradicting this build's offer.
FORBIDDEN_TAGS = {"tc-ladder:leggings-core", "promo: Buy 2 Get 1 Free"}

PRODUCT_Q = """query($id:ID!){ product(id:$id){
  id handle title status templateSuffix tags
  collections(first:50){nodes{handle}} } }"""

# Variants are paginated deliberately: this product has 270 and a single page caps at 250, so a
# one-shot query would leave 20 of them silently unguarded.
VARIANTS_Q = """query($id:ID!,$c:String){ product(id:$id){
  variants(first:250, after:$c){ pageInfo{hasNextPage endCursor} nodes{id price compareAtPrice} } } }"""

THEME_Q = """query($id:ID!,$names:[String!]!){ theme(id:$id){ id role name
  files(first:20, filenames:$names){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}} } }"""


def main_theme_id():
    d = api.gql("{ themes(first:5, roles:[MAIN]){nodes{id name}} }")
    nodes = d["themes"]["nodes"]
    if len(nodes) != 1:
        raise SystemExit("expected exactly one MAIN theme, got %d" % len(nodes))
    return nodes[0]["id"]


def product_fingerprint(gid):
    p = api.gql(PRODUCT_Q, {"id": gid})["product"]
    if not p:
        return None
    variants, cursor = {}, None
    while True:
        page = api.gql(VARIANTS_Q, {"id": gid, "c": cursor})["product"]["variants"]
        for v in page["nodes"]:
            variants[v["id"]] = [v["price"], v["compareAtPrice"]]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    return {
        "handle": p["handle"], "title": p["title"], "status": p["status"],
        "templateSuffix": p["templateSuffix"],
        "collections": sorted(n["handle"] for n in p["collections"]["nodes"]),
        "tags": sorted(p["tags"]),
        "variants": variants,
    }


def variant_matrix_overlap(gid):
    """Fraction of the product's custom.pdp_variant_matrix ids that are really its own.

    productDuplicate copies metafields verbatim, so a duplicated product inherits a matrix full
    of the SOURCE product's variant ids - 0% overlap. The PDP merges that matrix to see past
    Shopify's 250-variant Ajax cap, so the widget then resolves selections to variants that do
    not exist here and the bundle reports itself unavailable. Hit on 2026-10-12; the same failure
    had already been seen on 7990595289139. Rebuild with tools/fix_variant_matrix.py <id> --write.
    """
    import re
    mf = api.gql("""query($id:ID!){product(id:$id){
          metafield(namespace:"custom", key:"pdp_variant_matrix"){value}}}""", {"id": gid})["product"]["metafield"]
    if not mf or not mf.get("value"):
        return None
    ids = set(re.findall(r"[0-9]{11,}", mf["value"]))
    if not ids:
        return None
    own, cursor = set(), None
    while True:
        page = api.gql(VARIANTS_Q, {"id": gid, "c": cursor})["product"]["variants"]
        own |= {n["id"].split("/")[-1] for n in page["nodes"]}
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    return len(ids & own) / len(ids)


def online_store_published(gid):
    d = api.gql("""query($id:ID!){product(id:$id){resourcePublicationsV2(first:10){
          nodes{isPublished publication{name}}}}}""", {"id": gid})["product"]
    return any(n["isPublished"] and n["publication"]["name"] == "Online Store"
               for n in d["resourcePublicationsV2"]["nodes"])


def product_scoped_targets():
    """Product GIDs listed by the one active automatic that targets products directly."""
    q = """query($id:ID!){ discountNode(id:$id){ discount{
      ... on DiscountAutomaticBasic{ customerGets{ items{
        ... on DiscountProducts{ products(first:50){nodes{id}} } } } } } } }"""
    d = api.gql(q, {"id": PRODUCT_SCOPED_DISCOUNT}) or {}
    items = (((d.get("discountNode") or {}).get("discount") or {}).get("customerGets") or {}).get("items") or {}
    return [n["id"] for n in (items.get("products") or {}).get("nodes", [])]


def theme_files(theme_gid):
    t = api.gql(THEME_Q, {"id": theme_gid, "names": PROTECTED_FILES})["theme"]
    out = {"role": t["role"], "name": t["name"], "files": {}}
    for n in t["files"]["nodes"]:
        out["files"][n["filename"]] = hashlib.sha256(
            (n["body"]["content"] or "").encode("utf-8")).hexdigest()
    return out


def collect(new_product_gid=None):
    main = main_theme_id()
    retired = product_fingerprint(RETIRED_PRODUCT)
    snap = {
        "mainTheme": main,
        "retired": {"status": retired["status"] if retired else None,
                    "onlineStore": online_store_published(RETIRED_PRODUCT)},
        "original": product_fingerprint(ORIGINAL_PRODUCT),
        "themes": {main: theme_files(main), REVIEW_THEME: theme_files(REVIEW_THEME)},
    }
    if new_product_gid:
        fp = product_fingerprint(new_product_gid)
        if fp is None:
            raise SystemExit("new product %s not found" % new_product_gid)
        fp["id"] = new_product_gid
        fp["variantMatrixOverlap"] = variant_matrix_overlap(new_product_gid)
        snap["newProduct"] = fp
        snap["productScopedTargets"] = product_scoped_targets()
    return snap


def verify(snap, base):
    fails = []

    if snap["original"] != base["original"]:
        for k, v in snap["original"].items():
            if base["original"].get(k) != v:
                if k == "variants":
                    changed = [i for i, p in v.items() if base["original"]["variants"].get(i) != p]
                    fails.append("ORIGINAL product: %d variant price(s) changed, e.g. %s"
                                 % (len(changed), changed[:3]))
                else:
                    fails.append("ORIGINAL product: %s changed %r -> %r"
                                 % (k, base["original"].get(k), v))

    if snap["mainTheme"] != base["mainTheme"]:
        fails.append("MAIN theme changed %s -> %s (a theme was published)"
                     % (base["mainTheme"], snap["mainTheme"]))

    for tid, cur in snap["themes"].items():
        was = base["themes"].get(tid)
        if not was:
            continue
        for fn, h in cur["files"].items():
            if was["files"].get(fn) != h:
                fails.append("PROTECTED file %s changed in theme %s" % (fn, tid.split("/")[-1]))

    if snap["themes"][REVIEW_THEME]["role"] == "MAIN":
        fails.append("review theme %s is now MAIN - refusing" % REVIEW_THEME.split("/")[-1])

    r = snap.get("retired") or {}
    if r.get("status") not in (None, "DRAFT", "ARCHIVED"):
        fails.append("RETIRED working copy is %s again - expected DRAFT" % r["status"])
    if r.get("onlineStore"):
        fails.append("RETIRED working copy is published to the Online Store again - it is a "
                     "crawlable duplicate of the page being ranked")

    new = snap.get("newProduct")
    if new:
        leaked = sorted(set(new["collections"]) & DISCOUNT_SCOPED_COLLECTIONS)
        if leaked:
            fails.append("NEW product is in discount-scoped collection(s): %s - a legacy "
                         "AutomaticBasic rule will compete with the Function" % ", ".join(leaked))
        badtags = sorted(set(new["tags"]) & FORBIDDEN_TAGS)
        if badtags:
            fails.append("NEW product carries tag(s) %s - these re-enter a discount-scoped smart "
                         "collection or advertise the wrong offer" % ", ".join(badtags))
        ov = new.get("variantMatrixOverlap")
        if ov is not None and ov < 1.0:
            fails.append("NEW product's custom.pdp_variant_matrix only %.0f%% matches its own "
                         "variants - it was inherited from the duplication source. Rebuild it: "
                         "python ../tools/fix_variant_matrix.py %s --write"
                         % (ov * 100, new["id"].split("/")[-1]))
        if new["status"] not in ("DRAFT", "UNLISTED"):
            fails.append("NEW product is %s - expected DRAFT or UNLISTED. UNLISTED is the "
                         "original's own posture: reachable by URL for preview and QA, but kept "
                         "out of search, collections and the sitemap." % new["status"])
        if snap.get("productScopedTargets") and new["id"] in snap["productScopedTargets"]:
            fails.append("NEW product is targeted by the '6-Pack Bundle' automatic discount")
    return fails


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", action="store_true", help="record the baseline instead of verifying")
    ap.add_argument("--new-product", help="GID of the new mix-and-match product, once it exists")
    a = ap.parse_args()

    snap = collect(a.new_product)

    if a.snapshot:
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(snap, indent=1, sort_keys=True), encoding="utf-8")
        print("baseline written: %s" % BASELINE)
        print("  main theme      : %s (%s)" % (snap["mainTheme"].split("/")[-1],
                                               snap["themes"][snap["mainTheme"]]["name"][:40]))
        print("  original product: %s / %s / suffix=%s / %d variants"
              % (snap["original"]["status"], snap["original"]["handle"][:40],
                 snap["original"]["templateSuffix"], len(snap["original"]["variants"])))
        raise SystemExit(0)

    if not BASELINE.exists():
        raise SystemExit("no baseline - run with --snapshot first")
    fails = verify(snap, json.loads(BASELINE.read_text(encoding="utf-8")))
    if fails:
        print("ISOLATION GUARD FAILED")
        for f in fails:
            print("  x " + f)
        raise SystemExit(1)
    print("isolation guard OK - original product, tc-pack template and theme roles unchanged"
          + ("; new product clear of discount-scoped collections" if snap.get("newProduct") else ""))
