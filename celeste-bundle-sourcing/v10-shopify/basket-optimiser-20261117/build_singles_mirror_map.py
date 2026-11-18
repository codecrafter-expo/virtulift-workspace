"""Join every usable Walifrey single ASIN to its mirror-product variant.

    python -I build_singles_mirror_map.py

Writes SINGLES-ASIN-TO-VARIANT.json.

The mirror carries ONE variant per distinct supplier item - six colours by their
real size bands, 21 in all - not the customer product's 96. Length is not an
option because every garment ships Full Length whatever the customer picked, so
a 7/8 and a Full Length pair of the same colour and band are the same purchase.

ASINs in catalog.UNAVAILABLE are deliberately absent. The optimiser never routes
to them, so a variant for one would be a SKU that looks buyable and is not.
Clear the hold in catalog.py, add the variant, and re-run.
"""
import csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = {"Black": "BK", "Hot Fudge": "HF", "Volcanic Ash": "VA",
        "Carbon": "CB", "Evening Red": "ER", "Grass Grey Green": "GG"}
BAND = {"Small-Medium": "SM", "Large-X-Large": "LXL", "XX-Large": "2XL",
        "3X-Large": "3XL", "4X-Large": "4XL"}


def main():
    ids = {}
    with open(os.path.join(HERE, "SINGLES-MIRROR-VARIANT-IDS.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            ids[r["SKU"]] = r["VariantId"]

    mapping, problems, held = {}, [], []
    for colour, bands in C.SINGLES.items():
        for band, (asin, price) in bands.items():
            if asin in C.UNAVAILABLE:
                held.append("%s %s (%s)" % (colour, band, asin))
                continue
            sku = "CLX-V10-S1-%s-%s" % (CODE[colour], BAND[band])
            vid = ids.get(sku)
            if not vid:
                problems.append("%s has no mirror variant (%s %s)" % (sku, colour, band))
                continue
            mapping[asin] = {"variantId": vid, "sku": sku,
                             "colour": colour, "band": band, "costUSD": price}

    used = set(ids) - {m["sku"] for m in mapping.values()}
    for sku in sorted(used):
        problems.append("mirror variant %s maps to no catalogue ASIN" % sku)

    if problems:
        print("FAIL - %d problem(s):" % len(problems))
        for p in problems:
            print("  " + p)
        return 1

    with open(os.path.join(HERE, "SINGLES-ASIN-TO-VARIANT.json"), "w", encoding="utf-8") as fh:
        json.dump(mapping, fh, indent=1, sort_keys=True)

    print("wrote SINGLES-ASIN-TO-VARIANT.json")
    print("  ASINs mapped          : %d" % len(mapping))
    print("  mirror variants used  : %d of %d" % (len({m["sku"] for m in mapping.values()}), len(ids)))
    print("  deliberately excluded : %d (AutoDS is holding these)" % len(held))
    for h in held:
        print("     " + h)
    return 0


if __name__ == "__main__":
    sys.exit(main())
