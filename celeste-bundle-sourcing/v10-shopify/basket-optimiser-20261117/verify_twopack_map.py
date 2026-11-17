"""Cross-check TWO-PACK-VARIANT-TO-ASIN.csv against catalog.TWO_PACKS.

    python -I verify_twopack_map.py

Exits non-zero if any SKU, ASIN or unit cost disagrees between the mapping
sheet and the supplier catalogue. Run it after any catalogue edit, and before
re-mapping anything in AutoDS.

Why this exists: the per-variant unit cost is NOT a flat $14.99. The 2x Black
pack is $12.99 in Small-Medium and $13.99 in Large-X-Large, and that pack is
the most-used mix in the basket book. A flat cost copied across all 30 would
overstate margin and never surface on its own.

The catalogue is the source of truth. The CSV is a convenience sheet for the
AutoDS Connect screen, so it is the one that can drift.
"""
import csv, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "TWO-PACK-VARIANT-TO-ASIN.csv")

BANDS = ["Small-Medium", "Large-X-Large", "XX-Large"]
SUFFIX = {"Small-Medium": "SM", "Large-X-Large": "LXL", "XX-Large": "2XL"}

# Which TWOn the Shopify SKUs use for each pack. TWO1-TWO4 were created first,
# so the numbering is historical, not catalogue order.
SKU_INDEX = {
    "Black + Carbon": 1,
    "2x Black": 2,
    "Black + Volcanic Ash": 3,
    "Black + Grass Grey Green": 4,
    "2x Volcanic Ash": 5,
    "2x Hot Fudge": 6,
    "2x Carbon": 7,
    "2x Grass Grey Green": 8,
    "Black + Evening Red": 9,
    "Black + Hot Fudge": 10,
}


def expected():
    """SKU -> (asin, cost, pack name), built from the catalogue alone."""
    out = {}
    for name, _colours, sizes in C.TWO_PACKS:
        n = SKU_INDEX[name]
        for band in BANDS:
            asin, cost = sizes[band]
            out["CLX-V10-P2-TWO%d-%s" % (n, SUFFIX[band])] = (asin, cost, name)
    return out


def main():
    exp = expected()
    rows = list(csv.DictReader(open(SHEET, encoding="utf-8")))
    print("catalog.py TWO_PACKS -> %d SKUs" % len(exp))
    print("mapping CSV          -> %d rows" % len(rows))

    bad = 0
    for r in rows:
        sku = r["SKU"]
        if sku not in exp:
            print("  CSV SKU absent from catalogue: %s" % sku)
            bad += 1
            continue
        asin, cost, _name = exp.pop(sku)
        if r["BuyId"] != asin:
            print("  ASIN MISMATCH %s: csv %s, catalogue %s" % (sku, r["BuyId"], asin))
            bad += 1
        if abs(float(r["CostUSD"]) - cost) > 0.001:
            print("  COST MISMATCH %s: csv %s, catalogue %.2f" % (sku, r["CostUSD"], cost))
            bad += 1
    for sku in sorted(exp):
        print("  catalogue SKU missing from CSV: %s" % sku)
        bad += 1

    if bad:
        print("FAIL - %d problem(s)" % bad)
        return 1

    print("OK - SKU, ASIN and unit cost agree on all %d" % len(rows))
    print("")
    print("unit costs that are not $14.99 (set these per variant in Shopify):")
    for r in rows:
        if abs(float(r["CostUSD"]) - 14.99) > 0.001:
            print("  %-22s $%s  %s %s"
                  % (r["SKU"], r["CostUSD"], r["CelesteContents"], r["SupplierSize"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
