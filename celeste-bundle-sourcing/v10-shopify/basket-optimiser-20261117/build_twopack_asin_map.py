import sys, csv, io, os, re, collections
D = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/basket-optimiser-20261117"
sys.path.insert(0, D)
import catalog as C

# Shopify Color option value  ->  catalog.py TWO_PACKS item name
Y = {
 "Black":            "2x Black",
 "Grey":             "2x Volcanic Ash",
 "Navy Blue":        "2x Carbon",
 "Brown":            "2x Hot Fudge",
 "Army Green":       "2x Grass Grey Green",
 "Black/Grey":       "Black + Volcanic Ash",
 "Black/Navy Blue":  "Black + Carbon",
 "Black/Brown":      "Black + Hot Fudge",
 "Black/Army Green": "Black + Grass Grey Green",
 "Black/Red":        "Black + Evening Red",
}
SKUPFX = {"Black/Navy Blue":"TWO1","Black":"TWO2","Black/Grey":"TWO3","Black/Army Green":"TWO4",
          "Grey":"TWO5","Brown":"TWO6","Navy Blue":"TWO7","Army Green":"TWO8",
          "Black/Red":"TWO9","Black/Brown":"TWO10"}
BAND = {"Small-Medium":"SM","Large-X-Large":"LXL","XX-Large":"2XL"}
PACKS = {name: bysize for name, mix, bysize in C.TWO_PACKS}

rows, missing = [], []
for colour, item in Y.items():
    if item not in PACKS:
        missing.append("catalog has no TWO_PACKS entry named %r" % item); continue
    for band, suffix in BAND.items():
        asin, price = PACKS[item][band]
        rows.append(dict(ShopifyColour=colour, ShopifySize=band,
                         SKU="CLX-V10-P2-%s-%s" % (SKUPFX[colour], suffix),
                         CelesteContents=item, SupplierSize=band,
                         BuyId=asin, CostUSD="%.2f" % price,
                         AmazonURL="https://www.amazon.com/dp/" + asin))
out = os.path.join(D, "TWO-PACK-VARIANT-TO-ASIN.csv")
with io.open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("2-PACK PRODUCT 8063828328499  ->  Leafigure ASIN map")
print()
print("  rows: %d   distinct ASINs: %d   problems: %s"
      % (len(rows), len({r['BuyId'] for r in rows}), missing or "none"))
print()
# does every 2-pack the baskets use now have a Shopify variant?
book = list(csv.DictReader(io.open(os.path.join(D, "BASKET-BOOK.csv"), encoding="utf-8")))
used = collections.Counter()
for r in book:
    if r["Basket"] == "UNFILLABLE": continue
    for part in r["Basket"].split(" | "):
        m = re.match(r"(\d+)x (.+?) \[(B0[A-Z0-9]{8})\]", part)
        if m and not m.group(2).startswith("1x "):
            used[(m.group(2), m.group(3))] += int(m.group(1))
twopack_asins = {r["BuyId"] for r in rows}
covered = uncovered = 0
gaps = []
for (name, asin), n in used.items():
    if name in Y.values():
        if asin in twopack_asins: covered += n
        else: uncovered += n; gaps.append((name, asin, n))
print("  2-pack garment-uses covered by the new product: %d" % covered)
print("  2-pack garment-uses still uncovered           : %d %s" % (uncovered, gaps or ""))
print()
print("  sample rows:")
for r in rows[:4]:
    print("    %-22s %-14s %-24s %s" % (r["SKU"], r["ShopifySize"][:12], r["CelesteContents"], r["BuyId"]))
print()
print("Wrote TWO-PACK-VARIANT-TO-ASIN.csv")
