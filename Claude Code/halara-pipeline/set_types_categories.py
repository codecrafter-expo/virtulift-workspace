#!/usr/bin/env python3
"""set_types_categories.py -- fix productType + Shopify standard Category on
celeste-* products. productType = each product's OWN scraped category4Name
(Pants/Jeans/Midi Dresses/Tank Tops/...); Category = the Shopify taxonomy node
for its collection. Idempotent.

  python set_types_categories.py            # apply
  python set_types_categories.py --dry-run
"""
import sys
import csv
import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("set_types_categories")

# collection tag -> Shopify taxonomy category GID (apparel/activewear branch)
CATEGORY_TAXONOMY = {
    "leggings": "gid://shopify/TaxonomyCategory/aa-1-1-1",     # Activewear Pants
    "joggers": "gid://shopify/TaxonomyCategory/aa-1-1-1",      # Activewear Pants
    "shorts-1": "gid://shopify/TaxonomyCategory/aa-1-1-1-3",   # Activewear Pants > Shorts
    "denim": "gid://shopify/TaxonomyCategory/aa-1-12-4",       # Pants > Jeans
    "dresses-skirts-1": "gid://shopify/TaxonomyCategory/aa-1-4",  # Dresses
    "tops": "gid://shopify/TaxonomyCategory/aa-1-1-2",         # Activewear Tops
}
# fallback productType per collection if a product has no scraped category4Name
TYPE_FALLBACK = {"leggings": "Leggings", "joggers": "Pants", "shorts-1": "Shorts",
                 "denim": "Jeans", "dresses-skirts-1": "Dresses", "tops": "Tops"}

M = ("mutation($input:ProductInput!){productUpdate(input:$input){"
     "product{id productType category{name}} userErrors{field message}}}")


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)
    prods = hc.read_json(hc.HALARA_PRODUCTS, {}) or {}
    n2s = {r["new_handle"]: r["slug"]
           for r in csv.DictReader(open(hc.OUTPUT / "halara_index.csv", encoding="utf-8"))}

    items, cur = [], None
    while True:
        d = sp.call('query($c:String){products(first:100,after:$c,query:"handle:celeste-*"){'
                    'pageInfo{hasNextPage endCursor} edges{node{id handle productType}}}}',
                    {"c": cur})["products"]
        items += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    changed = skipped = 0
    from collections import Counter
    newtypes = Counter()
    for p in items:
        slug = n2s.get(p["handle"])
        rec = prods.get(slug, {}) if slug else {}
        col = rec.get("collection")
        if col not in CATEGORY_TAXONOMY:
            skipped += 1
            continue
        ptype = rec.get("category") or TYPE_FALLBACK.get(col)
        cat_gid = CATEGORY_TAXONOMY[col]
        newtypes[ptype] += 1
        if dry:
            continue
        out = sp.call(M, {"input": {"id": p["id"], "productType": ptype, "category": cat_gid}})
        ue = out["productUpdate"]["userErrors"]
        if ue:
            LOG.error("%s: %s", p["handle"], ue[:1])
        else:
            changed += 1
        if changed and changed % 25 == 0:
            LOG.info("updated %d", changed)
    print("productType distribution to set:", dict(newtypes))
    print("%s %d products (skipped %d non-mapped)."
          % ("WOULD update" if dry else "updated", changed if not dry else sum(newtypes.values()), skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
