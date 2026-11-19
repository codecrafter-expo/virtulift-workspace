import csv, io, json, os, subprocess, collections

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/autods-v10-singles-20261116"
os.makedirs(OUT, exist_ok=True)
SHOPIFY_PRODUCT_ID = "8057659490355"
SM, LXL, XXL, X3, X4 = "Small-Medium","Large-X-Large","XX-Large","3X-Large","4X-Large"

# Owner crosswalk + Walifrey B0CBS1RSBD availability (2026-10-12 L2 audit).
WAL = {
 "Black":            ("Black", {SM:7.99, LXL:7.99, XXL:8.99, X3:9.99, X4:9.99}),
 "Volcanic Ash":     ("Grey",  {SM:9.99, LXL:9.99, XXL:9.99, X3:9.99, X4:9.99}),
 "Hot Fudge":        ("Brown", {SM:7.99, LXL:8.99, XXL:9.99}),
 "Evening Red":      ("Red",   {SM:9.99, LXL:9.99, XXL:9.99}),
 "Grass Grey Green": ("Green", {SM:9.99, LXL:9.99, XXL:9.99}),
 "Carbon":           ("Blue",  {SM:9.99, LXL:9.99, XXL:9.99}),
}
# Only this one cell is documented (candidates.csv: Black full length Small-Medium).
CHILD_ASIN = {("Black", SM): "B0CBS1RSBD"}
SIZE_LEVEL = {SM:"B0CBS1RSBD", LXL:"B0CBS423LL", XXL:"B0CBS17C2D", X3:"B0FVSMZC4W", X4:"B0FVSLB3MT"}

def band(size, colour):
    have = WAL[colour][1]
    if size in ("XS","S","M"): return SM
    if size in ("L","XL"):     return LXL
    if size == "2XL":          return XXL
    if size == "3XL":          return X3 if X3 in have else XXL
    if size == "4XL":          return X4 if X4 in have else (X3 if X3 in have else XXL)

# The 96 variants, generated in Shopify's own ordering and checked against the live read.
COLOURS = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
PFX = "hl-everyday-leggings-high-rise-full-length-side-pocket-"
CSLUG = {"Black":"black","Hot Fudge":"hot-fudge","Volcanic Ash":"volcanic-ash",
         "Carbon":"carbon","Evening Red":"evening-red","Grass Grey Green":"grass-grey-green"}
LSLUG = {"7/8 Length":"7-8-length","Full Length":"full-length"}
SSLUG = {"XS":"xs","S":"s","M":"m","L":"l","XL":"xl","2XL":"xxl","3XL":"3xl","4XL":"4xl"}
BASE_ID, STEP = 45292178112563, 32768

def build():
    combos = []
    for c in COLOURS:                                  # block A: 6 x 2 x 6 = 72
        for ln in ["7/8 Length","Full Length"]:
            for sz in ["XS","S","M","L","XL","2XL"]:
                combos.append((c, ln, sz))
    for c in COLOURS:                                  # block B: 6 x 4 = 24
        for ln, sz in [("7/8 Length","3XL"),("7/8 Length","4XL"),
                       ("Full Length","3XL"),("Full Length","4XL")]:
            combos.append((c, ln, sz))
    out = []
    for i, (c, ln, sz) in enumerate(combos):
        out.append({"id": "gid://shopify/ProductVariant/%d" % (BASE_ID + STEP * i),
                    "sku": PFX + "%s-%s-%s" % (CSLUG[c], LSLUG[ln], SSLUG[sz]),
                    "price": "64.95",
                    "selectedOptions": [{"name":"Color","value":c},
                                        {"name":"Length","value":ln},
                                        {"name":"Size","value":sz}]})
    return out

# Spot checks taken verbatim from the Shopify Admin read of product 8057659490355.
CHECKS = [
 (0,  "45292178112563", PFX+"black-7-8-length-xs"),
 (5,  "45292178276403", PFX+"black-7-8-length-xxl"),
 (11, "45292178473011", PFX+"black-full-length-xxl"),
 (12, "45292178505779", PFX+"hot-fudge-7-8-length-xs"),
 (36, "45292179292211", PFX+"carbon-7-8-length-xs"),
 (71, "45292180439091", PFX+"grass-grey-green-full-length-xxl"),
 (72, "45292180471859", PFX+"black-7-8-length-3xl"),
 (95, "45292181225523", PFX+"grass-grey-green-full-length-4xl"),
]
variants = build()
assert len(variants) == 96, len(variants)
for i, vid, sku in CHECKS:
    got_id = variants[i]["id"].rsplit("/",1)[-1]
    assert got_id == vid,   "row %d id %s != %s" % (i, got_id, vid)
    assert variants[i]["sku"] == sku, "row %d sku %s != %s" % (i, variants[i]["sku"], sku)
assert len({v["sku"] for v in variants}) == 96
print("variant generation verified against 8 live spot checks, 96 unique SKUs")
rows, connect = [], []
for v in variants:
    o = {s["name"]: s["value"] for s in v["selectedOptions"]}
    col, ln, sz = o["Color"], o["Length"], o["Size"]
    b = band(sz, col)
    wc = WAL[col][0]
    asin = CHILD_ASIN.get((wc, b), CHILD_ASIN.get((col, b), ""))
    nominal = {"XS":SM,"S":SM,"M":SM,"L":LXL,"XL":LXL,"2XL":XXL,"3XL":X3,"4XL":X4}[sz]
    rows.append(dict(
        ShopifyVariantID=v["id"].rsplit("/",1)[-1], VariantSKU=v["sku"],
        Colour=col, Length=ln, Size=sz, StorePrice=v["price"],
        WalifreyColour=wc, WalifreySizeBand=b,
        SizeSubstituted="no" if b == nominal else "YES (%s -> %s)" % (nominal, b),
        LengthSubstituted="YES (ships Full Length)" if ln == "7/8 Length" else "no",
        SupplierCostUSD="%.2f" % WAL[col][1][b],
        BuyId=asin or "NEEDS_CHILD_ASIN",
        BuyIdStatus="CONFIRMED" if asin else "PENDING",
        SizeLevelASINRecorded=SIZE_LEVEL[b],
    ))
    connect.append(dict(ProductId=SHOPIFY_PRODUCT_ID, BuyId=asin or "NEEDS_CHILD_ASIN",
                        Supplier="amazon", SupplierRegion="us", VariantSKU=v["sku"]))

with io.open(os.path.join(OUT,"V10-SINGLES-MAPPING.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
with io.open(os.path.join(OUT,"AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(connect[0].keys())); w.writeheader(); w.writerows(connect)

print("AutoDS untracked product: UltraSculpt V10.0, Shopify %s, 96 variations" % SHOPIFY_PRODUCT_ID)
print()
print("  rows built            : %d" % len(rows))
print("  every variant mapped  : %s" % all(r["WalifreySizeBand"] for r in rows))
print("  BuyId CONFIRMED       : %d" % sum(1 for r in rows if r["BuyIdStatus"]=="CONFIRMED"))
print("  BuyId PENDING         : %d" % sum(1 for r in rows if r["BuyIdStatus"]=="PENDING"))
print()
print("  distinct supplier cells needed: %d" %
      len({(r["WalifreyColour"], r["WalifreySizeBand"]) for r in rows}))
print()
print("  length substituted (7/8 -> Full): %d of 96" %
      sum(1 for r in rows if r["LengthSubstituted"].startswith("YES")))
print("  size substituted                : %d of 96" %
      sum(1 for r in rows if r["SizeSubstituted"].startswith("YES")))
print()
print("  size substitutions by colour and size:")
for (c, s, sub) in sorted({(r["Colour"], r["Size"], r["SizeSubstituted"]) for r in rows if r["SizeSubstituted"].startswith("YES")}):
    print("    %-18s %-4s %s" % (c, s, sub))
print()
cost = collections.Counter(r["SupplierCostUSD"] for r in rows)
print("  supplier cost per pair:", dict(sorted(cost.items())))
print()
print("Wrote V10-SINGLES-MAPPING.csv and AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv")
