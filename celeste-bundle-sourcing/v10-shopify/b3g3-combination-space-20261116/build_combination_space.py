import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/b3g3-combination-space-20261116"

COLOURS = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
LENGTHS = ["7/8 Length","Full Length"]
SIZES   = ["XS","S","M","L","XL","2XL","3XL","4XL"]

# Celeste store label -> literal LZYVOO supplier colour (crosswalk from pack-routing README)
XWALK = {"Black":"black","Volcanic Ash":"gray","Carbon":"navy",
         "Evening Red":"burgundy","Grass Grey Green":"army Green","Hot Fudge":"brown"}

SUPPLIER_SIZES = {"S":"Small","M":"Medium","L":"Large","XL":"X-Large","2XL":"XX-Large","3XL":"3X-Large"}

# The 4 LZYVOO six-packs expressible in Celeste's palette, with exact child ASINs
PRESETS = {
 "six-1": {"label":"All Black",
   "mix":["Black"]*6,
   "asin":{"S":"B0DHG8LHF3","M":"B0DHG8RQ78","L":"B0DHGCB4H6","XL":"B0DHG8X7K4","2XL":"B0DHG8HX91","3XL":"B0DHG9M1X3"}},
 "six-2": {"label":"Dark Mix",
   "mix":["Black","Black","Black","Volcanic Ash","Carbon","Hot Fudge"],
   "asin":{"S":"B0F1CXRZ6T","M":"B0F1D3Q73B","L":"B0F1D3QGTF","XL":"B0F1D3MWZM","2XL":"B0F1D44P1T","3XL":"B0F1D3XHPL"}},
 "six-3": {"label":"Core Mix",
   "mix":["Black","Black","Volcanic Ash","Volcanic Ash","Carbon","Carbon"],
   "asin":{"S":"B0F1CZB297","M":"B0F1D3K8GD","L":"B0F1D1BK6X","XL":"B0F1CXR8RN","2XL":"B0F1D5L8YM","3XL":"B0F1D4C4VY"}},
 "six-4": {"label":"All Colours",
   "mix":["Black","Volcanic Ash","Carbon","Evening Red","Grass Grey Green","Hot Fudge"],
   "asin":{"S":"B0DHG8SR94","M":"B0DHG6WYJY","L":"B0DHG8THCB","XL":"B0DHGBBJSZ","2XL":"B0DHGCKBWN","3XL":"B0DHG6XY6C"}},
}
for p in PRESETS.values():
    p["ctr"] = collections.Counter(p["mix"])

# ---- the selectable space -------------------------------------------------
ordered   = len(COLOURS)**6                                   # slot order matters in the UI
multisets = list(itertools.combinations_with_replacement(COLOURS, 6))

def nearest(ctr):
    """(preset_id, wrong_garments) for the closest supplier pack."""
    best = None
    for pid, p in PRESETS.items():
        wrong = 6 - sum((ctr & p["ctr"]).values())
        if best is None or wrong < best[1]:
            best = (pid, wrong)
    return best

# ---- file 1: the 462 colour combinations ---------------------------------
rows1 = []
for ms in multisets:
    ctr = collections.Counter(ms)
    exact = next((pid for pid, p in PRESETS.items() if ctr == p["ctr"]), "")
    pid, wrong = nearest(ctr)
    rows1.append({
      "ColourCombination": " + ".join("%d x %s" % (ctr[c], c) for c in COLOURS if ctr[c]),
      "DistinctColours": len(ctr),
      "SupplierColours": ",".join(sorted(XWALK[c] for c in ms)),
      "ExactSupplierPack": exact,
      "ExactPackLabel": PRESETS[exact]["label"] if exact else "",
      "NearestPack": pid, "NearestPackLabel": PRESETS[pid]["label"],
      "WrongGarmentsIfSubstituted": wrong,
      "Mappable": "EXACT" if exact else "NO_EXACT_SUPPLIER_PACK",
    })

with io.open(os.path.join(OUT,"colour-combinations-462.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows1[0].keys())); w.writeheader(); w.writerows(rows1)

# ---- file 2: full space incl. shared size + length -----------------------
rows2 = []
for r in rows1:
    for ln in LENGTHS:
        for sz in SIZES:
            sup_sz = SUPPLIER_SIZES.get(sz,"")
            if not sup_sz:
                status, asin = "NO_SUPPLIER_SIZE", ""
            elif r["ExactSupplierPack"]:
                status = "EXACT"
                asin = PRESETS[r["ExactSupplierPack"]]["asin"][sz]
            else:
                status, asin = "NO_EXACT_SUPPLIER_PACK", ""
            rows2.append({
              "ColourCombination": r["ColourCombination"], "Length": ln, "Size": sz,
              "SupplierSize": sup_sz or "none",
              "LengthHonoured": "NO - supplier six-pack has no length option",
              "ExactSupplierPack": r["ExactSupplierPack"], "BuyID": asin,
              "NearestPack": r["NearestPack"],
              "WrongGarmentsIfSubstituted": r["WrongGarmentsIfSubstituted"],
              "Status": status,
            })

with io.open(os.path.join(OUT,"full-selection-space-7392.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows2[0].keys())); w.writeheader(); w.writerows(rows2)

# ---- summary -------------------------------------------------------------
exact_ms = sum(1 for r in rows1 if r["ExactSupplierPack"])
dist = collections.Counter(r["WrongGarmentsIfSubstituted"] for r in rows1)
st   = collections.Counter(r["Status"] for r in rows2)

print("CUSTOMER-SELECTABLE SPACE (Buy 3 Get 3 Free = 6 pairs)")
print("  colour slots            : 6, each any of %d colours, repeats allowed" % len(COLOURS))
print("  ordered UI selections   : 6^6              = %s" % format(ordered,","))
print("  distinct colour SETS    : C(11,6)          = %s" % format(len(multisets),","))
print("  shared Length x Size    : %d x %d           = %d" % (len(LENGTHS),len(SIZES),len(LENGTHS)*len(SIZES)))
print("  -> fulfilment-distinct  : %s x %d = %s" % (format(len(multisets),","),len(LENGTHS)*len(SIZES),format(len(rows2),",")))
print("  -> ordered incl. s/l    : %s" % format(ordered*len(LENGTHS)*len(SIZES),","))
print()
print("SUPPLIER-PURCHASABLE (LZYVOO six-pack family)")
print("  colour mixes listed     : 16  (only %d expressible in Celeste's palette)" % len(PRESETS))
print("  supplier sizes          : 6   (S M L XL XXL 3XL - no XS, no 4XL)")
print("  supplier length options : 0")
print("  -> purchasable combos   : %d x 6 = %d" % (len(PRESETS), len(PRESETS)*6))
print()
print("COVERAGE")
print("  colour sets exactly buyable : %d of %d  (%.2f%%)" % (exact_ms,len(multisets),100.0*exact_ms/len(multisets)))
print("  full combos exactly buyable : %s of %s  (%.2f%%)" % (format(st['EXACT'],','),format(len(rows2),','),100.0*st['EXACT']/len(rows2)))
print()
print("  status breakdown of the %s fulfilment-distinct combos:" % format(len(rows2),","))
for k,v in st.most_common(): print("    %-24s %s" % (k, format(v,",")))
print()
print("  if an off-preset order were substituted to its nearest pack,")
print("  garments that would arrive the WRONG colour (over %d colour sets):" % len(multisets))
for k in sorted(dist): print("    %d wrong : %4d colour sets" % (k, dist[k]))
print()
print("Wrote:")
print("  "+os.path.join(OUT,"colour-combinations-462.csv"))
print("  "+os.path.join(OUT,"full-selection-space-7392.csv"))
