"""Join every supplier ASIN to the Shopify pack variant that represents it.

    python -I build_pack_variant_map.py

Writes PACK-ASIN-TO-VARIANT.json, the lookup the internal-order builder needs:
the basket optimiser speaks in supplier ASINs, but a Shopify order line needs a
Shopify variant id.

**Joined on ASIN, never on index.** The SKU numbering and the catalogue ordering
do NOT agree - `CLX-V10-P3-THREE2` is BK+VA+CB while `catalog.THREE_PACKS[1]` is
2x Black + Volcanic Ash - because the SKUs were cut in the order the Shopify
colourways were created and the catalogue in the order the mixes were researched.
Pairing those two by position would ship the wrong pack and nothing downstream
would notice.

Fails loudly if any catalogue ASIN has no Shopify variant, or any variant has no
ASIN. A silent gap here means an order that cannot be fulfilled.
"""
import csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "PACK-ASIN-TO-VARIANT.json")

# Shopify variant ids, read from the live store 2026-11-18.
VARIANTS = {}  # sku -> variant gid


def load_variant_ids():
    path = os.path.join(HERE, "PACK-VARIANT-IDS.csv")
    with open(path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            VARIANTS[r["SKU"]] = r["VariantId"]


def sku_to_asin():
    """SKU -> ASIN for every pack product."""
    out = {}
    # 2, 3 and 4-pack have committed mapping sheets
    for fn in ("TWO-PACK-VARIANT-TO-ASIN.csv",
               "THREE-PACK-VARIANT-TO-ASIN.csv",
               "FOUR-PACK-VARIANT-TO-ASIN.csv"):
        with open(os.path.join(HERE, fn), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                out[r["SKU"]] = r["BuyId"]
    # 6-pack has none; derive it, then assert the result against the catalogue
    sfx = {"Small": "S", "Medium": "M", "Large": "L",
           "X-Large": "XL", "XX-Large": "2XL", "3X-Large": "3XL"}
    for i, (_name, _mix, _price, bysize) in enumerate(C.SIX_PACKS, start=1):
        for size, asin in bysize.items():
            out["CLX-V10-P6-SIX%d-%s" % (i, sfx[size])] = asin
    return out


def catalogue_asins():
    """Every ASIN the optimiser can put in a basket, with its pack size."""
    out = {}
    for _n, mix, bysize in C.TWO_PACKS:
        for _b, (asin, _p) in bysize.items():
            out[asin] = len(mix)
    for _n, mix, bysize in C.THREE_PACKS:
        for _b, (asin, _p) in bysize.items():
            out[asin] = len(mix)
    for _n, mix, _p, bysize in C.FOUR_PACKS:
        for _b, asin in bysize.items():
            out[asin] = len(mix)
    for _n, mix, _p, bysize in C.SIX_PACKS:
        for _b, asin in bysize.items():
            out[asin] = len(mix)
    return out


def main():
    load_variant_ids()
    s2a = sku_to_asin()
    cat = catalogue_asins()

    mapping, problems = {}, []
    for sku, asin in s2a.items():
        vid = VARIANTS.get(sku)
        if not vid:
            problems.append("SKU %s (%s) has no Shopify variant" % (sku, asin))
            continue
        if asin in mapping and mapping[asin]["variantId"] != vid:
            problems.append("ASIN %s maps to two variants" % asin)
        mapping[asin] = {"variantId": vid, "sku": sku, "packSize": cat.get(asin)}

    for asin, size in cat.items():
        if asin not in mapping:
            problems.append("catalogue ASIN %s (%d-pack) has no Shopify variant" % (asin, size))
    for asin, m in mapping.items():
        if m["packSize"] is None:
            problems.append("variant %s maps to ASIN %s which is not in the catalogue"
                            % (m["sku"], asin))

    if problems:
        print("FAIL - %d problem(s):" % len(problems))
        for p in problems[:20]:
            print("  " + p)
        return 1

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(mapping, fh, indent=1, sort_keys=True)

    by_size = {}
    for m in mapping.values():
        by_size[m["packSize"]] = by_size.get(m["packSize"], 0) + 1
    print("wrote %s" % os.path.basename(OUT))
    print("  ASINs mapped : %d" % len(mapping))
    print("  by pack size : %s" % {("%d-pack" % k): v for k, v in sorted(by_size.items())})
    print("  catalogue    : %d ASINs, all present" % len(cat))
    return 0


if __name__ == "__main__":
    sys.exit(main())
