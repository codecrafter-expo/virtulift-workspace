#!/usr/bin/env python3
"""build_subcollections.py

Creates the Pants / Denim / Shorts sub-collections, populates each from the
product's OWN scraped signals (title + feature_tags + sizes), wires each parent
collection's `ecomposer.collections` carousel metafield (same mechanism the
Leggings page uses), and recategorizes productType Jeans -> Denim.

Parents (live titles): Joggers (=pants), Denim, Shorts.

  python build_subcollections.py --dry-run   # counts only, no writes
  python build_subcollections.py             # create + populate + wire + recat
"""
import re
import sys
import csv
import json

import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("subcollections")
TEMPLATE_SUFFIX = "canvas-sidebar"

PLUS_SIZES = {"1X", "2X", "3X", "4X", "5X", "2XL", "3XL", "4XL", "XXXL"}


def kw(*ws):
    return {"any": [w.lower() for w in ws]}


# parent title -> scrape-collection tag (population scope)
PARENT_SCOPE = {"Joggers & Pants": "joggers", "Denim": "denim", "Shorts": "shorts-1"}

# parent -> ordered [(subcollection title, spec)] that go into the ecomposer carousel
CAROUSEL = {
    "Joggers & Pants": [
        ("Active Pants",       kw("active", "training", "workout", "athletic", "yoga")),
        ("Work Pants",         kw("work", "office", "commute", "tapered", "business")),
        ("Joggers",            kw("jogger", "sweatpant", "track pant", "drawstring")),
        ("Wide Leg Pants",     kw("wide leg", "wide-leg", "baggy", "palazzo")),
        ("Straight Leg Pants", kw("straight leg", "straight-leg")),
        ("Linen-Feel Pants",   kw("linen")),
        ("Cargo Pants",        kw("cargo")),
        ("Flare Pants",        kw("flare", "bootcut", "boot cut", "bell bottom")),
        ("High Waisted Pants", kw("high waist", "high-waist", "ultra high")),
    ],
    "Denim": [
        ("Denim Leggings",     kw("legging", "jegging")),
        ("Wide Leg Jeans",     kw("wide leg", "wide-leg", "baggy", "loose")),
        ("Straight Leg Jeans", kw("straight leg", "straight-leg")),
        ("Super Flare Jeans",  kw("flare", "bootcut", "boot cut", "bell bottom")),
        ("Skinny Jeans",       kw("skinny", "slim")),
        ("High Waisted Jeans", kw("high waist", "high-waist")),
        ("Low Rise Jeans",     kw("low rise", "low-rise")),
    ],
    # Shorts carousel = the 6 cards in the attached image, names normalized to the
    # text list (Bikers->Biker, Denim Shorts->Jean Shorts) to avoid duplicates.
    "Shorts": [
        ("Biker Shorts",       kw("biker", "bike short")),
        ("Active Shorts",      kw("active", "training", "workout", "yoga", "running", "athletic", "sport")),
        ("5'' Shorts",         {"inch": 5}),
        ("Crossover Shorts",   kw("crossover", "cross over")),
        ("Jean Shorts",        kw("denim", "jean")),
        ("Flowy Shorts",       kw("flowy", "flow")),
    ],
}

# Extra Shorts collections from the text list -- created + populated, NOT in carousel.
SHORTS_EXTRA = [
    ("Shop All",             {"all": True}),
    ("Butt Lifting Shorts",  kw("butt lift", "butt-lift", "scrunch", "lifting", "booty")),
    ("Casual Shorts",        kw("casual")),
    ("3'' Shorts",           {"inch": 3}),
    ("7'' Shorts",           {"inch": 7}),
    ("9'' Shorts",           {"inch": 9}),
    ("Plus Size",            {"plus": True}),
]


def haystack(rec):
    parts = [str(rec.get("title") or ""), str(rec.get("short_description") or "")]
    for f in ("feature_tags", "fit_features", "product_highlights"):
        v = rec.get(f)
        if isinstance(v, list):
            parts += [str(x) for x in v]
    return " || ".join(parts).lower()


def inch_match(n, hay):
    # matches  5"   5''   5″   5 inch   5-inch  (titles + feature tags both occur)
    return bool(re.search(rf'\b{n}\s*(?:"|\'\'|″|-?\s?inch)', hay))


def is_plus(rec):
    sizes = {str(s).upper().replace(" ", "") for s in (rec.get("sizes") or [])}
    return bool(sizes & PLUS_SIZES) or "plus size" in (rec.get("title") or "").lower()


def is_short(rec):
    # garment-based: a real shorts product (incl. denim/Bermuda shorts scraped
    # under other buckets), excluding "short sleeve" tops/dresses.
    t = (rec.get("title") or "").lower()
    return ("bermuda" in t or re.search(r"\bshorts\b", t)) and "short sleeve" not in t


def matches(spec, rec, hay):
    if spec.get("all"):
        return True
    if "inch" in spec:
        return inch_match(spec["inch"], hay)
    if spec.get("plus"):
        return is_plus(rec)
    return any(k in hay for k in spec.get("any", []))


# ----- shopify helpers --------------------------------------------------------
Q_PRODUCTS = ("query($cur:String){products(first:100,after:$cur,query:\"handle:celeste-*\"){"
              "pageInfo{hasNextPage endCursor} edges{node{id handle productType}}}}")
Q_COLLECTIONS = ("query($cur:String){collections(first:250,after:$cur){"
                 "pageInfo{hasNextPage endCursor} edges{node{id title handle}}}}")
M_CREATE = ("mutation($input:CollectionInput!){collectionCreate(input:$input){"
            "collection{id title} userErrors{field message}}}")
M_ADD = ("mutation($id:ID!,$pids:[ID!]!){collectionAddProducts(id:$id,productIds:$pids)"
         "{userErrors{field message}}}")
M_RECAT = ("mutation($input:ProductInput!){productUpdate(input:$input){"
           "product{id productType} userErrors{field message}}}")


def all_collections(sp):
    out, cur = {}, None
    while True:
        d = sp.call(Q_COLLECTIONS, {"cur": cur})["collections"]
        for e in d["edges"]:
            out[e["node"]["title"].strip().lower()] = e["node"]["id"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def ensure_collection(sp, title, existing, dry):
    gid = existing.get(title.strip().lower())
    if gid:
        return gid, False
    if dry:
        return None, True
    out = sp.call(M_CREATE, {"input": {"title": title, "templateSuffix": TEMPLATE_SUFFIX}})
    ue = out["collectionCreate"]["userErrors"]
    if ue:
        LOG.error("create '%s': %s", title, ue[:1])
        return None, False
    gid = out["collectionCreate"]["collection"]["id"]
    existing[title.strip().lower()] = gid
    return gid, True


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)
    prods = hc.read_json(hc.HALARA_PRODUCTS, {}) or {}
    n2s = {r["new_handle"]: r["slug"]
           for r in csv.DictReader(open(hc.OUTPUT / "halara_index.csv", encoding="utf-8"))}

    live = []
    cur = None
    while True:
        d = sp.call(Q_PRODUCTS, {"cur": cur})["products"]
        live += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    LOG.info("live celeste products: %d", len(live))

    # attach scraped record + haystack
    for p in live:
        rec = prods.get(n2s.get(p["handle"]), {}) or {}
        p["_rec"] = rec
        p["_hay"] = haystack(rec)
        p["_scope"] = rec.get("collection")

    # ---- classify into every sub-collection ----
    plan = {}   # title -> {parent, gids:[], spec}
    for parent, subs in CAROUSEL.items():
        for title, spec in subs:
            plan[title] = {"parent": parent, "spec": spec, "in_carousel": True, "pids": []}
    for title, spec in SHORTS_EXTRA:
        plan.setdefault(title, {"parent": "Shorts", "spec": spec, "in_carousel": False, "pids": []})

    for title, info in plan.items():
        parent = info["parent"]
        scope = PARENT_SCOPE[parent]
        for p in live:
            # Shorts sub-collections use a garment-based scope so denim/Bermuda
            # shorts (scraped under 'denim') are included; others by scrape bucket.
            if parent == "Shorts":
                if not is_short(p["_rec"]):
                    continue
            elif p["_scope"] != scope:
                continue
            if matches(info["spec"], p["_rec"], p["_hay"]):
                info["pids"].append(p["id"])

    print("\n=== PANTS (parent: Joggers & Pants) ===")
    for t, _ in CAROUSEL["Joggers & Pants"]:
        print("  %-22s %d" % (t, len(plan[t]["pids"])))
    print("=== DENIM (parent: Denim) ===")
    for t, _ in CAROUSEL["Denim"]:
        print("  %-22s %d" % (t, len(plan[t]["pids"])))
    print("=== SHORTS (parent: Shorts) -- * = in carousel ===")
    for t in [x[0] for x in CAROUSEL["Shorts"]] + [x[0] for x in SHORTS_EXTRA]:
        star = "*" if plan[t]["in_carousel"] else " "
        print("  %s %-22s %d" % (star, t, len(plan[t]["pids"])))

    jeans = [p["id"] for p in live if p["productType"] == "Jeans"]
    print("\nproductType Jeans -> Denim: %d products" % len(jeans))

    if dry:
        print("\n(DRY RUN -- nothing written)")
        return 0

    # ---- create + populate ----
    existing = all_collections(sp)
    created = added = 0
    for title, info in plan.items():
        gid, was_new = ensure_collection(sp, title, existing, dry)
        info["gid"] = gid
        if was_new:
            created += 1
        if gid and info["pids"]:
            for i in range(0, len(info["pids"]), 200):
                out = sp.call(M_ADD, {"id": gid, "pids": info["pids"][i:i + 200]})
                ue = out["collectionAddProducts"]["userErrors"]
                if ue:
                    LOG.error("add '%s': %s", title, ue[:1])
            added += len(info["pids"])

    # ---- wire parent carousel metafields (ecomposer.collections) ----
    parent_gids = {t: existing.get(t.lower()) for t in PARENT_SCOPE}
    wired = 0
    for parent, subs in CAROUSEL.items():
        pg = parent_gids.get(parent)
        gids = [plan[t]["gid"] for t, _ in subs if plan[t].get("gid")]
        if not pg or not gids:
            LOG.warning("carousel skip parent=%s (gid=%s, subs=%d)", parent, pg, len(gids))
            continue
        mf = [{"ownerId": pg, "namespace": "ecomposer", "key": "collections",
               "type": "list.collection_reference", "value": json.dumps(gids)}]
        out = sp.call(U.Q_METASET, {"mf": mf})
        ue = out["metafieldsSet"]["userErrors"]
        if ue:
            LOG.error("carousel '%s': %s", parent, ue[:1])
        else:
            wired += 1
            LOG.info("wired carousel '%s' with %d sub-collections", parent, len(gids))

    # ---- recategorize Jeans -> Denim ----
    recat = 0
    for pid in jeans:
        out = sp.call(M_RECAT, {"input": {"id": pid, "productType": "Denim"}})
        if not out["productUpdate"]["userErrors"]:
            recat += 1

    print("\n===== SUB-COLLECTIONS =====")
    print("collections created (new) : %d" % created)
    print("memberships added         : %d across %d collections" % (added, len(plan)))
    print("parent carousels wired    : %d" % wired)
    print("productType Jeans->Denim  : %d" % recat)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
