"""(ASIN, customer size) -> Shopify variant. The only safe key since the resize.

    python build_variant_index.py     # writes VARIANT-INDEX.json

Why the old maps are no longer safe
-----------------------------------
PACK-ASIN-TO-VARIANT.json and SINGLES-ASIN-TO-VARIANT.json are keyed on ASIN
alone. That was correct when one ASIN meant one supplier band meant one Shopify
variant. It stopped being correct the moment the fulfilment products were
rebuilt to carry the CUSTOMER's sizes, because a band now fans out:

    B0CBS1RSBD  (Small-Medium)  ->  XS, S, M
    B0CBT9R4FM  (XX-Large)      ->  2XL, 3XL, 4XL

84 of the 117 ASINs in use now serve more than one size. A lookup keyed on ASIN
alone picks whichever of them happens to be first, so an order for M could be
rewritten to a line labelled XS - the exact defect the renaming work existed to
prevent, reintroduced through the back door.

This index is keyed "ASIN|SIZE", built from the live store via autods_todo.py,
so the size on the customer's rewritten line is the size they ordered and the
ASIN behind it is whatever actually ships.
"""
import csv, json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "AUTODS-TODO.csv")
OUT = os.path.join(HERE, "VARIANT-INDEX.json")


def main():
    if not os.path.exists(SRC):
        print("run autods_todo.py first - it reads the live store")
        return 1
    idx = {}
    for r in csv.DictReader(open(SRC, encoding="utf-8")):
        asin, size = r["ASIN"].strip(), r["SizeShown"].strip()
        if not asin or not size:
            continue
        key = "%s|%s" % (asin, size)
        if key in idx:
            print("REFUSING: duplicate %s (variants %s and %s)"
                  % (key, idx[key]["variantId"], r["VariantId"]))
            return 1
        idx[key] = {"variantId": "gid://shopify/ProductVariant/%s" % r["VariantId"],
                    "sku": r["SKU"], "product": r["Product"],
                    "shipped": r["Shipped"], "substituted": bool(r["Note"])}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, indent=1, sort_keys=True)
    fan = Counter(k.split("|")[0] for k in idx)
    multi = sum(1 for a, n in fan.items() if n > 1)
    print("entries              : %d" % len(idx))
    print("distinct ASINs       : %d" % len(fan))
    print("ASINs serving >1 size: %d  (these are why ASIN alone is unsafe)" % multi)
    print("substituted entries  : %d" % sum(1 for v in idx.values() if v["substituted"]))
    print("-> %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
