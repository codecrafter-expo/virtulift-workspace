"""Turn the mapping plan into the CSV AutoDS imports, so nothing is hand-clicked.

    python autods_todo.py                 # refresh from the live store first
    python build_autods_import_csv.py     # writes AUTODS-IMPORT.csv

AutoDS's Untracked Products screen has an "Import with CSV" that takes:

    ProductId,BuyId,Supplier,SupplierRegion,VariantSKU
    381836848275,3289689967,amazon,us,w00ai3r9o4

which is a per-VARIANT mapping, keyed on the Shopify variant's SKU. That turns
248 selections through a dropdown UI into one file - and it removes the failure
mode that UI has already produced once, where selections committed to the wrong
row and six ASINs ended up on the wrong variants while the screen reported
success.

It also means the SKU repair was not cosmetic. The import matches on VariantSKU,
so the twelve variants whose SKU still said `-SM` or `-LXL` while their title
said XS or L would have been matched to the wrong row or skipped outright. Run
`fix_variant_stock_and_skus.py` before this, and `autods_todo.py` immediately
before it, so the SKUs here are the live ones.

On the substituted rows
-----------------------
Where SizeShown and Shipped disagree the BuyId is deliberately the smaller
band's ASIN - the customer is sold 3XL and the supplier ships their XX-Large
because that colour is not made larger. The CSV carries the correct ASIN, which
is safer than a human picking from a dropdown that will happily offer the 3XL
listing for the same colour.
"""
import csv, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
TODO = os.path.join(HERE, "AUTODS-TODO.csv")
OUT = os.path.join(HERE, "AUTODS-IMPORT.csv")

SUPPLIER = "amazon"
REGION = "us"


def main():
    rows, skipped = [], []
    with open(TODO, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            sku, asin, pid = r["SKU"].strip(), r["ASIN"].strip(), r["ProductId"].strip()
            if not sku or not asin or not pid:
                skipped.append(r)
                continue
            rows.append({"ProductId": pid, "BuyId": asin, "Supplier": SUPPLIER,
                         "SupplierRegion": REGION, "VariantSKU": sku})

    # A duplicate SKU would make the import ambiguous about which row wins.
    dupes = [s for s, n in Counter(r["VariantSKU"] for r in rows).items() if n > 1]
    if dupes:
        print("REFUSING: %d duplicate VariantSKU values, e.g. %s"
              % (len(dupes), ", ".join(dupes[:5])))
        return 1

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["ProductId", "BuyId", "Supplier",
                                           "SupplierRegion", "VariantSKU"])
        w.writeheader()
        w.writerows(rows)

    byproduct = Counter(r["ProductId"] for r in rows)
    print("rows written      : %d" % len(rows))
    print("distinct ASINs    : %d" % len({r["BuyId"] for r in rows}))
    print("distinct products : %d" % len(byproduct))
    for pid, n in byproduct.most_common():
        print("   %-16s %3d variants" % (pid, n))
    if skipped:
        print("")
        print("SKIPPED %d rows with a missing SKU or ASIN:" % len(skipped))
        for r in skipped[:10]:
            print("   %-10s %-30s %-5s sku=%r asin=%r"
                  % (r["Product"], r["Colour"][:30], r["SizeShown"],
                     r["SKU"], r["ASIN"]))
    print("")
    print("-> %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
