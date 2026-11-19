"""Generate FOUR-PACK-VARIANT-TO-ASIN.csv from catalog.FOUR_PACKS.

    python -I build_fourpack_asin_map.py

The CHRLEISURE four-packs use DISCRETE sizes (Small, Medium, Large, X-Large,
XX-Large), not the grouped bands the Walifrey singles and Leafigure two-packs
use. Do not assume the banded shape here.

Unit cost is NOT flat: the Black/Grey/Navy/Wine mix is $19.99 while the other
three are $24.99. Copying one price across all twenty would overstate margin on
the single most-used four-pack in the book.

The Shopify Color option uses customer-facing words; the catalogue uses Celeste
colour names. The crosswalk is explicit in SHOPIFY_COLOUR below so it can be
checked rather than inferred.
"""
import csv, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "FOUR-PACK-VARIANT-TO-ASIN.csv")

SIZES = ["Small", "Medium", "Large", "X-Large", "XX-Large"]
SUFFIX = {"Small": "S", "Medium": "M", "Large": "L",
          "X-Large": "XL", "XX-Large": "2XL"}

# catalogue mix name -> (Shopify Color option value, SKU stem, Celeste contents)
SHOPIFY_COLOUR = {
    "4x Black": ("4 Packs - Black/Black/Black/Black", "FOUR1",
                 "4x Black"),
    "BK+VA+CB+ER": ("4 Packs - Black/Grey/Navy/Wine", "FOUR2",
                    "Black + Volcanic Ash + Carbon + Evening Red"),
    "BK+VA+CB+GG": ("4 Packs - Black/Grey/Navy/Army Green", "FOUR3",
                    "Black + Volcanic Ash + Carbon + Grass Grey Green"),
    "BK+CB+HF+ER": ("4 Packs - Black/Navy/Brown/Wine", "FOUR4",
                    "Black + Carbon + Hot Fudge + Evening Red"),
}


def main():
    rows = []
    for name, colours, price, sizes in C.FOUR_PACKS:
        if name not in SHOPIFY_COLOUR:
            print("FAIL: catalogue mix %r has no Shopify colour" % name)
            return 1
        colour, stem, contents = SHOPIFY_COLOUR[name]
        # the crosswalk must agree with the catalogue's own colour list
        expected = contents.replace("4x Black", "Black + Black + Black + Black")
        if sorted(colours) != sorted(expected.split(" + ")):
            print("FAIL: %s contents %r do not match catalogue %r"
                  % (name, expected, colours))
            return 1
        for sz in SIZES:
            if sz not in sizes:
                print("FAIL: %s has no size %s" % (name, sz))
                return 1
            rows.append({
                "ShopifyColour": colour,
                "ShopifySize": sz,
                "SKU": "CLX-V10-P4-%s-%s" % (stem, SUFFIX[sz]),
                "CelesteContents": contents,
                "SupplierSize": sz,
                "BuyId": sizes[sz],
                "CostUSD": "%.2f" % price,
                "AmazonURL": "https://www.amazon.com/dp/%s" % sizes[sz],
            })

    asins = [r["BuyId"] for r in rows]
    if len(set(asins)) != len(asins):
        print("FAIL: duplicate ASIN in the generated map")
        return 1

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("wrote %s" % os.path.basename(OUT))
    print("  rows            : %d" % len(rows))
    print("  distinct ASINs  : %d" % len(set(asins)))
    print("  unit costs      : %s" % sorted({r["CostUSD"] for r in rows}))
    print("")
    print("  costs that are not $24.99:")
    for r in rows:
        if r["CostUSD"] != "24.99":
            print("    %-24s $%s  %s" % (r["SKU"], r["CostUSD"], r["ShopifyColour"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
