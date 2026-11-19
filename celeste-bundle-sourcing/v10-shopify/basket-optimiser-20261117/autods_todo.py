"""The AutoDS mapping to-do list, read from the live store.

    python autods_todo.py

Writes AUTODS-TODO.csv: every variant on the five fulfilment products, the ASIN
it must be mapped to, and whether that mapping already exists.

Why it is generated rather than remembered
------------------------------------------
`resize_fulfilment_products.py` reports what it changed, but it is idempotent -
run it twice and the second run truthfully says "already correct" and forgets
which variants it created. The AutoDS work needs the opposite view: not what
changed, but what is still unmapped. So this reads the live product, joins to
the two mapping files that record what was mapped by hand, and names the gap.

A variant counts as already mapped only if its id appears in
PACK-ASIN-TO-VARIANT.json or SINGLES-ASIN-TO-VARIANT.json, which are the
readbacks taken at the time the mapping was done. Anything else is new and must
be mapped before an order can use it.

Read the Shipped column before mapping
--------------------------------------
Where SizeShown and Shipped differ the mapping is deliberate: the customer is
sold 3XL and the supplier ships their XX-Large because the colour is not made
larger. Map to the ASIN named here, not to whatever the AutoDS search suggests
for "3XL" - that is how a wrong ASIN gets committed to a row.
"""
import csv, json, os, sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
from fix_fulfilment_products import gql, mix_label, pack_index, PRODUCTS, HERE
from resize_fulfilment_products import asin_for, PRODUCT_Q

OUT = os.path.join(HERE, "AUTODS-TODO.csv")


def mapped_variant_ids():
    ids = {}
    for fn in ("PACK-ASIN-TO-VARIANT.json", "SINGLES-ASIN-TO-VARIANT.json"):
        path = os.path.join(HERE, fn)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            for asin, v in json.load(fh).items():
                ids[str(v["variantId"]).rsplit("/", 1)[-1]] = asin
    return ids


def main():
    known = mapped_variant_ids()
    rows, todo = [], 0
    for key in ("mirror", "pack2", "pack3", "pack4", "pack6"):
        spec = PRODUCTS[key]
        gid = "gid://shopify/Product/%s" % spec["id"]
        p = gql(PRODUCT_Q, {"id": gid})["product"]

        if spec["packs"]:
            label_to_mix = {mix_label(e[1]): e[1] for e in getattr(C, spec["packs"])}
        else:
            label_to_mix = {c: c for c in C.SINGLES}

        for v in p["variants"]["nodes"]:
            col = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Color"), None)
            size = next((o["value"] for o in v["selectedOptions"] if o["name"] == "Size"), None)
            mix = label_to_mix.get(col)
            if mix is None or size is None:
                continue
            asin, band = asin_for(key, mix, size)
            vid = v["id"].rsplit("/", 1)[-1]
            already = vid in known
            if not already:
                todo += 1
            rows.append([key, spec["id"], vid,
                         (v.get("sku") or ""), col, size,
                         asin or "", band or "",
                         "MAPPED" if already else "NEEDS MAPPING",
                         "substituted" if (asin and band and
                                           C.TIER.get(band, -1) < C.NOMINAL_TIER.get(size, -1))
                         else ""])

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Product", "ProductId", "VariantId", "SKU", "Colour",
                    "SizeShown", "ASIN", "Shipped", "Status", "Note"])
        w.writerows(sorted(rows, key=lambda r: (r[8] == "MAPPED", r[0], r[4], r[5])))

    print("variants on the five products : %d" % len(rows))
    print("already mapped in AutoDS      : %d" % (len(rows) - todo))
    print("NEEDS MAPPING                 : %d" % todo)
    subs = [r for r in rows if r[9] == "substituted"]
    print("of which ship a smaller size  : %d" % len(subs))
    print("")
    print("-> %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
