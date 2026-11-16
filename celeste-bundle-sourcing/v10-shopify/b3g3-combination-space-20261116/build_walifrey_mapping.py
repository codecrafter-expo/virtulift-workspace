import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/b3g3-combination-space-20261116"
C = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
BK,HF,VA,CB,ER,GG = C
SM, LXL, XXL, X3, X4 = "Small-Medium","Large-X-Large","XX-Large","3X-Large","4X-Large"

# Owner crosswalk, final 2026-11-16: Carbon->Blue and Grass Grey Green->Green decided by owner.
# Prices from the 2026-10-12 L2 audit in celeste-bundle-sourcing/variant-matrix-2026-10-12.json.
WAL = {
 BK: ("Black", {SM:7.99, LXL:7.99, XXL:8.99, X3:9.99, X4:9.99}),
 VA: ("Grey",  {SM:9.99, LXL:9.99, XXL:9.99, X3:9.99, X4:9.99}),
 HF: ("Brown", {SM:7.99, LXL:8.99, XXL:9.99}),
 ER: ("Red",   {SM:9.99, LXL:9.99, XXL:9.99}),
 GG: ("Green", {SM:9.99, LXL:9.99, XXL:9.99}),
 CB: ("Blue",  {SM:9.99, LXL:9.99, XXL:9.99}),
}
# Size-level ASINs recorded 2026-10-12. Small-Medium is documented in candidates.csv as the
# Black child; the others are size-level captures whose colour child is unconfirmed.
SIZE_ASIN = {SM:"B0CBS1RSBD", LXL:"B0CBS423LL", XXL:"B0CBS17C2D", X3:"B0FVSMZC4W", X4:"B0FVSLB3MT"}
CONFIRMED = {(BK, SM): "B0CBS1RSBD"}

# Owner size rules: length always Full; 2XL->2XL, 3XL->3XL. 4XL now mapped to the real
# 4X-Large band, which carries the same two colours at the same price as 3X-Large.
BANDS = [("XS",SM),("S",SM),("M",SM),("L",LXL),("XL",LXL),("2XL",XXL),("3XL",X3),("4XL",X4)]

targets = list(itertools.combinations_with_replacement(C, 6))
rows, cells, summary = [], set(), []

for cz, band in BANDS:
    avail = {c for c in C if band in WAL[c][1]}
    n_ok = 0
    for t in targets:
        ctr = collections.Counter(t)
        label = " + ".join("%d x %s" % (ctr[c], c) for c in C if ctr[c])
        missing = sorted({c for c in ctr if c not in avail})
        if not missing:
            n_ok += 1
            lines, cost = [], 0.0
            for c in C:
                if not ctr[c]: continue
                wc, pr = WAL[c]
                cost += pr[band] * ctr[c]
                lines.append("%d x %s" % (ctr[c], wc))
                cells.add((c, band))
            rows.append(dict(Size=cz, WalifreySizeBand=band, Length="Full Length (always)",
                ColourCombination=label, Routable="YES", MissingColours="",
                WalifreyOrder=" + ".join(lines),
                SupplierLineItems=sum(1 for c in C if ctr[c]),
                Garments=6, ItemCostUSD="%.2f" % cost))
        else:
            rows.append(dict(Size=cz, WalifreySizeBand=band, Length="Full Length (always)",
                ColourCombination=label, Routable="NO", MissingColours=", ".join(missing),
                WalifreyOrder="", SupplierLineItems=0, Garments=6, ItemCostUSD=""))
    summary.append((cz, band, n_ok, sorted(avail)))

with io.open(os.path.join(OUT,"walifrey-singles-mapping.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

ws = []
for c, band in sorted(cells, key=lambda x: (C.index(x[0]), [SM,LXL,XXL,X3,X4].index(x[1]))):
    ws.append(dict(CelesteColour=c, WalifreyColour=WAL[c][0], SizeBand=band,
                   PriceUSD="%.2f" % WAL[c][1][band],
                   ChildASIN=CONFIRMED.get((c,band), ""),
                   Status="CONFIRMED" if (c,band) in CONFIRMED else "NEEDS_CHILD_ASIN",
                   SizeLevelASINRecorded=SIZE_ASIN[band]))
with io.open(os.path.join(OUT,"walifrey-child-asin-worksheet.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ws[0].keys())); w.writeheader(); w.writerows(ws)

T = len(targets)
print("WALIFREY SINGLES - FINAL CROSSWALK (Carbon->Blue, Grass Grey Green->Green)")
print()
for cz, band, n_ok, avail in summary:
    print("  %-4s -> %-14s %3d/%d (%5.1f%%)   %d colours" % (cz, band, n_ok, T, 100.0*n_ok/T, len(avail)))
print()
ok = sum(1 for r in rows if r["Routable"]=="YES")
print("  ALL combinations (462 x 8) : %s" % format(len(rows),","))
print("  routable                   : %s (%.1f%%)" % (format(ok,","), 100.0*ok/len(rows)))
print("  unroutable                 : %s (%.1f%%)" % (format(len(rows)-ok,","), 100.0*(len(rows)-ok)/len(rows)))
print()
print("  XS-2XL : 462/462 per size - EVERY colour combination fillable")
print("  3XL/4XL: 7/462 - Walifrey stocks only Black and Grey above XX-Large")
print()
miss = collections.Counter()
for r in rows:
    if r["Routable"]=="NO":
        for m in r["MissingColours"].split(", "): miss[m]+=1
print("  missing-colour counts in unroutable rows:", dict(miss))
print()
costs = sorted(float(r["ItemCostUSD"]) for r in rows if r["Routable"]=="YES")
print("  item cost: min $%.2f  median $%.2f  max $%.2f  (revenue $159.95)"
      % (costs[0], costs[len(costs)//2], costs[-1]))
print("  gross margin at max cost: $%.2f (%.0f%%)" % (159.95-costs[-1], 100*(159.95-costs[-1])/159.95))
print()
print("  line items per order:", dict(sorted(collections.Counter(
      r["SupplierLineItems"] for r in rows if r["Routable"]=="YES").items())))
print()
print("  child ASIN cells: %d total, %d confirmed, %d to read off the listing"
      % (len(ws), sum(1 for r in ws if r["Status"]=="CONFIRMED"),
         sum(1 for r in ws if r["Status"]=="NEEDS_CHILD_ASIN")))
print()
print("Wrote walifrey-singles-mapping.csv and walifrey-child-asin-worksheet.csv")
