import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/b3g3-combination-space-20261116"
C = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
BK,HF,VA,CB,ER,GG = C
SM, LXL, XXL, X3, X4 = "Small-Medium","Large-X-Large","XX-Large","3X-Large","4X-Large"
LADDER = [SM, LXL, XXL, X3, X4]

# Walifrey B0CBS1RSBD family, 2026-10-12 L2 audit. Owner crosswalk:
# Carbon->Blue, Grass Grey Green->Green, Volcanic Ash->Grey, Hot Fudge->Brown, Evening Red->Red.
WAL = {
 BK: ("Black", {SM:7.99, LXL:7.99, XXL:8.99, X3:9.99, X4:9.99}),
 VA: ("Grey",  {SM:9.99, LXL:9.99, XXL:9.99, X3:9.99, X4:9.99}),
 HF: ("Brown", {SM:7.99, LXL:8.99, XXL:9.99}),
 ER: ("Red",   {SM:9.99, LXL:9.99, XXL:9.99}),
 GG: ("Green", {SM:9.99, LXL:9.99, XXL:9.99}),
 CB: ("Blue",  {SM:9.99, LXL:9.99, XXL:9.99}),
}
SIZE_ASIN = {SM:"B0CBS1RSBD", LXL:"B0CBS423LL", XXL:"B0CBS17C2D", X3:"B0FVSMZC4W", X4:"B0FVSLB3MT"}
CONFIRMED = {(BK, SM): "B0CBS1RSBD"}

def target(celeste_size, colour):
    """Owner's per-colour fallback cascade, 2026-11-16."""
    have = WAL[colour][1]
    if celeste_size in ("XS","S","M"): return SM
    if celeste_size in ("L","XL"):     return LXL
    if celeste_size == "2XL":          return XXL
    if celeste_size == "3XL":          return X3 if X3 in have else XXL
    if celeste_size == "4XL":
        return X4 if X4 in have else (X3 if X3 in have else XXL)

NOMINAL = {"XS":SM,"S":SM,"M":SM,"L":LXL,"XL":LXL,"2XL":XXL,"3XL":X3,"4XL":X4}
SIZES = ["XS","S","M","L","XL","2XL","3XL","4XL"]
targets = list(itertools.combinations_with_replacement(C, 6))
rows, cells, summary = [], set(), []

for cz in SIZES:
    n_ok = n_mixed = n_true = 0
    for t in targets:
        ctr = collections.Counter(t)
        label = " + ".join("%d x %s" % (ctr[c], c) for c in C if ctr[c])
        lines, cost, bands, steps = [], 0.0, set(), 0
        ok = True
        for c in C:
            if not ctr[c]: continue
            b = target(cz, c)
            if b not in WAL[c][1]: ok = False; break
            cost += WAL[c][1][b] * ctr[c]
            lines.append("%d x %s @ %s" % (ctr[c], WAL[c][0], b))
            bands.add(b)
            steps = max(steps, LADDER.index(NOMINAL[cz]) - LADDER.index(b))
            cells.add((c, b))
        if not ok:
            rows.append(dict(Size=cz, NominalBand=NOMINAL[cz], Length="Full Length (always)",
                ColourCombination=label, Routable="NO", WalifreyOrder="", BandsInParcel=0,
                MixedSizeParcel="", MaxSizeStepsDown="", SupplierLineItems=0,
                Garments=6, ItemCostUSD=""))
            continue
        n_ok += 1
        mixed = len(bands) > 1
        n_mixed += mixed
        n_true += (steps == 0)
        rows.append(dict(Size=cz, NominalBand=NOMINAL[cz], Length="Full Length (always)",
            ColourCombination=label, Routable="YES", WalifreyOrder=" + ".join(lines),
            BandsInParcel=len(bands), MixedSizeParcel="YES" if mixed else "no",
            MaxSizeStepsDown=steps, SupplierLineItems=sum(1 for c in C if ctr[c]),
            Garments=6, ItemCostUSD="%.2f" % cost))
    summary.append((cz, n_ok, n_true, n_mixed))

with io.open(os.path.join(OUT,"walifrey-singles-mapping.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

ws = [dict(CelesteColour=c, WalifreyColour=WAL[c][0], SizeBand=b,
           PriceUSD="%.2f" % WAL[c][1][b], ChildASIN=CONFIRMED.get((c,b),""),
           Status="CONFIRMED" if (c,b) in CONFIRMED else "NEEDS_CHILD_ASIN",
           SizeLevelASINRecorded=SIZE_ASIN[b])
      for c, b in sorted(cells, key=lambda x: (C.index(x[0]), LADDER.index(x[1])))]
with io.open(os.path.join(OUT,"walifrey-child-asin-worksheet.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ws[0].keys())); w.writeheader(); w.writerows(ws)

T = len(targets)
print("WALIFREY SINGLES - per-colour size fallback cascade (owner rule 2026-11-16)")
print()
print("  per-colour targets at the top two sizes:")
for c in C:
    print("    %-18s 3XL -> %-13s   4XL -> %s" % (c, target("3XL",c), target("4XL",c)))
print()
print("  %-5s %-9s %-9s %s" % ("size","fillable","true size","mixed-size parcel"))
for cz, n_ok, n_true, n_mixed in summary:
    print("  %-5s %3d/%d    %3d       %3d" % (cz, n_ok, T, n_true, n_mixed))
print()
ok = sum(1 for r in rows if r["Routable"]=="YES")
print("  ALL combinations (462 x 8) : %s" % format(len(rows),","))
print("  fillable                   : %s (%.1f%%)" % (format(ok,","), 100.0*ok/len(rows)))
mixed = sum(1 for r in rows if r["MixedSizeParcel"]=="YES")
print("  ship two size bands in one parcel : %s (%.1f%%)" % (format(mixed,","), 100.0*mixed/len(rows)))
d2 = sum(1 for r in rows if r["MaxSizeStepsDown"] == 2)
print("  include a garment 2 bands undersized : %s" % format(d2,","))
print()
costs = sorted(float(r["ItemCostUSD"]) for r in rows if r["Routable"]=="YES")
print("  item cost: min $%.2f  median $%.2f  max $%.2f  (revenue $159.95)"
      % (costs[0], costs[len(costs)//2], costs[-1]))
print("  worst-case gross margin: $%.2f (%.0f%%)" % (159.95-costs[-1], 100*(159.95-costs[-1])/159.95))
print()
print("  child ASIN cells: %d total, %d confirmed, %d to read off the listing"
      % (len(ws), sum(1 for r in ws if r["Status"]=="CONFIRMED"),
         sum(1 for r in ws if r["Status"]=="NEEDS_CHILD_ASIN")))
