import csv, io, os
OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/autods-v10-singles-20261116"
SM,LXL,XXL,X3,X4 = "Small-Medium","Large-X-Large","XX-Large","3X-Large","4X-Large"

# Live AutoDS option indices read from the Connect screen, 2026-11-17.
IDX = {
 "Black": {SM:(0,"B0CBS1RSBD"), LXL:(18,"B0CBS423LL"), XXL:(25,"B0CBS17C2D"), X3:(39,"B0FVSMZC4W"), X4:(48,"B0FVSLB3MT")},
 "Grey":  {SM:(7,"B0CBS6N1SF"), LXL:(29,"B0CBS1WKKB"), XXL:(8,"B0CBS4LKXJ"),                        X4:(24,"B0FVSK4JJW")},
 "Brown": {SM:(37,"B0D97R33WW"),LXL:(42,"B0D97Q17WR"), XXL:(10,"B0D97RL3FM"), X3:(19,"B0FVSL6RXW"), X4:(31,"B0FVSNPY34")},
 "Blue":  {SM:(38,"B0CBT8GD3M"),LXL:(12,"B0CBT8V717"), XXL:(26,"B0CBT9R4FM"),                       X4:(13,"B0FVSL7S5H")},
 "Red":   {SM:(49,"B0D97Z5ZT4"),LXL:(11,"B0D97Z21S9"), XXL:(57,"B0D97ZP6T9")},
 "Green": {SM:(59,"B0D97RX9YZ"),LXL:(44,"B0D97PM81C"), XXL:(28,"B0D97Q34M6")},
}
XW = {"Black":"Black","Hot Fudge":"Brown","Volcanic Ash":"Grey",
      "Carbon":"Blue","Evening Red":"Red","Grass Grey Green":"Green"}
COLS = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]

def band(size, wc):
    have = IDX[wc]
    if size in ("XS","S","M"): return SM
    if size in ("L","XL"):     return LXL
    if size == "2XL":          return XXL
    if size == "3XL":          return X3 if X3 in have else XXL
    if size == "4XL":          return X4 if X4 in have else (X3 if X3 in have else XXL)

rows = []
for c in COLS:                                   # block A
    for ln in ["7/8 Length","Full Length"]:
        for sz in ["XS","S","M","L","XL","2XL"]:
            rows.append((c, ln, sz))
for c in COLS:                                   # block B
    for ln, sz in [("7/8 Length","3XL"),("7/8 Length","4XL"),
                   ("Full Length","3XL"),("Full Length","4XL")]:
        rows.append((c, ln, sz))
assert len(rows) == 96

out = []
for n, (c, ln, sz) in enumerate(rows, 1):
    wc = XW[c]; b = band(sz, wc); i, asin = IDX[wc][b]
    nominal = {"XS":SM,"S":SM,"M":SM,"L":LXL,"XL":LXL,"2XL":XXL,"3XL":X3,"4XL":X4}[sz]
    out.append(dict(Row=n, Colour=c, Length=ln, Size=sz, WalifreyColour=wc,
                    WalifreySizeBand=b, OptionIndex=i, BuyId=asin,
                    SizeSubstituted="" if b == nominal else "%s->%s" % (nominal, b),
                    ExpectedLabel="Fit Type: Full Length / Size: %s / Color: %s" % (b, wc)))

with io.open(os.path.join(OUT,"AUTODS-MANUAL-MAPPING-PLAN.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

print("96-row selection plan (OptionIndex = number of ArrowDown presses)")
print()
for r in out[:14]:
    print("  row %2d  %-17s %-12s %-4s -> idx %2d  %s %s" %
          (r["Row"], r["Colour"], r["Length"], r["Size"], r["OptionIndex"], r["BuyId"], r["SizeSubstituted"]))
print("  ...")
print()
import collections
print("distinct option indices used:", sorted({r["OptionIndex"] for r in out}))
print("distinct ASINs:", len({r["BuyId"] for r in out}))
print()
print("size substitutions now needed (live availability):")
for k in sorted({(r["Colour"], r["Size"], r["SizeSubstituted"]) for r in out if r["SizeSubstituted"]}):
    print("   ", k)
print()
print("TRUE SIZE at 3XL/4XL:", sorted({r["Colour"] for r in out if r["Size"] in ("3XL","4XL") and not r["SizeSubstituted"]}))
print("Wrote AUTODS-MANUAL-MAPPING-PLAN.csv")
