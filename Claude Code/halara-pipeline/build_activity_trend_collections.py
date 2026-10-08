#!/usr/bin/env python3
"""build_activity_trend_collections.py

Creates the "Shop by Activity" and "Shop by Trend" collections and assigns
every live celeste-* product that FITS, based on the product's own scraped
signals (title + feature_tags + designed_for_items + highlights + fabric).

Matching is keyword/regex over a per-product haystack built ONLY from real
scraped fields -- no fabrication. A product may belong to several collections
(multi-membership is expected). Collections are created with the canvas-sidebar
template to match the rest of the store. Idempotent: existing collections are
reused; collectionAddProducts is additive/dedup-safe.

  python build_activity_trend_collections.py --dry-run   # show counts, no writes
  python build_activity_trend_collections.py             # create + assign
"""
import re
import sys
import csv

import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("activity_trend")

TEMPLATE_SUFFIX = "canvas-sidebar"

# ----- collection -> match spec ------------------------------------------------
# "any": product matches if ANY pattern hits the haystack.
# "all_of": list of pattern-groups; product matches only if EVERY group hits
#           (each group itself is an ANY-of list). Used to keep "Casual Chic"
#           distinct from plain "Daily & Casual".
def words(*ws):
    return [r"\b" + w + r"\b" for w in ws]

ACTIVITY = {
    "Work & Commute":      {"any": words("Work", "Commute", "Office", "Workwear", "Business")},
    "Daily & Casual":      {"any": words("Casual", "Everyday", "Daily", "Lounging", "Loungewear", "Errands", "On-The-Go")},
    "Party":               {"any": words("Party", "Cocktail", "Evening", "Night Out", "Club", "Sequin", "Sparkle", "Glitter", "Going Out")},
    "Wedding":             {"any": words("Wedding", "Bridal", "Bridesmaid") + ["wedding guest"]},
    "Dance":               {"any": words("Dance", "Dancing", "Ballet", "Barre")},
    "Yoga & Pilates":      {"any": words("Yoga", "Pilates")},
    "Running & Workout":   {"any": words("Running", "Run", "Workout", "Training", "Gym", "Jogging", "Exercise", "Fitness")},
    "Golf":                {"any": words("Golf")},
    "Swim":                {"any": words("Swim", "Bikini", "Beach", "Poolside", "Surf", "Bathing Suit", "Swimsuit")},
    "Tennis & Pickleball": {"any": words("Tennis", "Pickleball", "Court", "Padel")},
}

TREND = {
    "Linen-Feel":           {"any": words("Linen") + ["linen-feel"]},
    "Sport Wear":           {"any": words("Sport", "Activewear", "Athletic", "Workout", "Training") + ["yoga & pilates", "running"]},
    "Denim Style":          {"any": words("Denim", "Jean", "Jeans")},
    "City Commute":         {"any": words("Commute", "Work", "Office", "Tapered", "City", "Trouser")},
    "UltraSculpt™ Training": {"any": ["ultrasculpt"]},
    # Casual Chic = casual styling on a dressy garment (keeps it distinct from Daily & Casual)
    "Casual Chic":          {"all_of": [words("Casual", "Chic"),
                                        words("Dress", "Skirt", "Blouse", "Romper", "Jumpsuit", "Top", "Cami", "Bodysuit")]},
}

HAY_FIELDS = ("title", "short_description", "fabric_title", "category")
HAY_LISTS = ("feature_tags", "designed_for_items", "product_highlights", "fit_features", "community_points")


def haystack(rec):
    parts = [str(rec.get(f) or "") for f in HAY_FIELDS]
    for f in HAY_LISTS:
        v = rec.get(f)
        if isinstance(v, list):
            parts += [str(x) for x in v]
        elif v:
            parts.append(str(v))
    return " || ".join(parts).lower()


def matches(spec, hay):
    if "any" in spec:
        return any(re.search(p, hay, re.I) for p in spec["any"])
    if "all_of" in spec:
        return all(any(re.search(p, hay, re.I) for p in grp) for grp in spec["all_of"])
    return False


Q_PRODUCTS = ("query($cur:String){products(first:100,after:$cur,query:\"handle:celeste-*\"){"
              "pageInfo{hasNextPage endCursor} edges{node{id handle title}}}}")
Q_COLLECTIONS = "query{collections(first:250){edges{node{id title handle}}}}"
M_CREATE = ("mutation($input:CollectionInput!){collectionCreate(input:$input){"
            "collection{id title handle} userErrors{field message}}}")
M_ADD = ("mutation($id:ID!,$pids:[ID!]!){collectionAddProducts(id:$id,productIds:$pids)"
         "{userErrors{field message}}}")


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    prods = hc.read_json(hc.HALARA_PRODUCTS, {}) or {}
    n2s = {r["new_handle"]: r["slug"]
           for r in csv.DictReader(open(hc.OUTPUT / "halara_index.csv", encoding="utf-8"))}

    # live products
    items, cur = [], None
    while True:
        d = sp.call(Q_PRODUCTS, {"cur": cur})["products"]
        items += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    LOG.info("live celeste products: %d", len(items))

    # classify -> {collection_title: [product_gid,...]}
    groups = {**ACTIVITY, **TREND}
    member = {t: [] for t in groups}
    unmatched = 0
    for p in items:
        slug = n2s.get(p["handle"])
        rec = prods.get(slug, {}) if slug else {}
        if not rec:
            # fall back to title-only haystack so we still classify hero/extra products
            rec = {"title": p["title"]}
        hay = haystack(rec)
        hit_any = False
        for title, spec in groups.items():
            if matches(spec, hay):
                member[title].append(p["id"])
                hit_any = True
        if not hit_any:
            unmatched += 1

    print("\n--- SHOP BY ACTIVITY ---")
    for t in ACTIVITY:
        print("  %-22s %d" % (t, len(member[t])))
    print("--- SHOP BY TREND ---")
    for t in TREND:
        print("  %-22s %d" % (t, len(member[t])))
    print("products matching no collection:", unmatched)

    if dry:
        print("\n(DRY RUN -- no collections created, no products added)")
        return 0

    # existing collections by title (lowercased)
    existing = {}
    d = sp.call(Q_COLLECTIONS, {})
    for e in d["collections"]["edges"]:
        existing[e["node"]["title"].strip().lower()] = e["node"]["id"]

    created = added = 0
    for title in groups:
        gid = existing.get(title.strip().lower())
        if not gid:
            out = sp.call(M_CREATE, {"input": {"title": title, "templateSuffix": TEMPLATE_SUFFIX}})
            ue = out["collectionCreate"]["userErrors"]
            if ue:
                LOG.error("create '%s': %s", title, ue[:1])
                continue
            gid = out["collectionCreate"]["collection"]["id"]
            created += 1
            LOG.info("created '%s'", title)
        pids = member[title]
        for i in range(0, len(pids), 200):
            out = sp.call(M_ADD, {"id": gid, "pids": pids[i:i + 200]})
            ue = out["collectionAddProducts"]["userErrors"]
            if ue:
                LOG.error("add '%s': %s", title, ue[:1])
        added += len(pids)

    print("\n===== ACTIVITY/TREND COLLECTIONS =====")
    print("collections created (new): %d" % created)
    print("total memberships added  : %d across %d collections" % (added, len(groups)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
