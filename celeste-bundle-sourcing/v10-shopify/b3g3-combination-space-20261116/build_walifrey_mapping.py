import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/b3g3-combination-space-20261116"
C = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
BK,HF,VA,CB,ER,GG = C

# Walifrey B0CBS1RSBD family, audited 2026-10-12 (celeste-bundle-sourcing/variant-matrix-2026-10-12.json).
# 13 colours: Black Blue Brown Green Grey Khaki NeonYellow Purple Red White LightBlue NeonGreen Pink
# There is NO navy, so Carbon has no Walifrey colour.
WAL = {  # Celeste colour -> (Walifrey colour, {size band: price})
 BK: ("Black", {"Small-Medium":7.99, "Large-X-Large":7.99, "XX-Large":8.99, "3X-Large":9.99}),
 VA: ("Grey",  {"Small-Medium":9.99, "Large-X-Large":9.99, "XX-Large":9.99, "3X-Large":9.99}),
 HF: ("Brown", {"Small-Medium":7.99, "Large-X-Large":8.99, "XX-Large":9.99}),
 ER: ("Red",   {"Small-Medium":9.99, "Large-X-Large":9.99, "XX-Large":9.99}),
 GG: ("Khaki", {"Small-Medium":9.99, "Large-X-Large":9.99, "XX-Large":9.99}),
 CB: (None, {}),      # no navy in the family
}
# Base price per size row equals the Black column exactly, so the size-level ASIN is the Black child.
BLACK_ASIN = {"Small-Medium":"B0CBS1RSBD", "Large-X-Large":"B0CBS423LL",
              "XX-Large":"B0CBS17C2D", "3X-Large":"B0FVSMZC4W"}
# Owner rules 2026-11-16: length always Full; 2XL->2XL, 3XL->3XL, 4XL->3XL. XS->S assumed.
BAND = [("XS","Small-Medium"),("S","Small-Medium"),("M","Small-Medium"),
        ("L","Large-X-Large"),("XL","Large-X-Large"),("2XL","XX-Large"),
        ("3XL","3X-Large"),("4XL","3X-Large")]

targets = list(itertools.combinations_with_replacement(C, 6))
rows, worksheet, summary = [], {}, []

for cz, band in BAND:
    avail = {c for c in C if WAL[c][0] and band in WAL[c][1]}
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
                wc, prices = WAL[c]
                cost += prices[band] * ctr[c]
                lines.append("%d x %s(%s)" % (ctr[c], wc, band))
                worksheet[(wc, band)] = BLACK_ASIN.get(band, "") if wc == "Black" else "NEEDS_CHILD_ASIN"
            rows.append(dict(Size=cz, WalifreySizeBand=band, Length="Full Length (always)",
                ColourCombination=label, Routable="YES", MissingColours="",
                WalifreyLines=" + ".join(lines), SupplierLineItems=sum(1 for c in C if ctr[c]),
                Garments=6, ItemCostUSD="%.2f" % cost))
        else:
            rows.append(dict(Size=cz, WalifreySizeBand=band, Length="Full Length (always)",
                ColourCombination=label, Routable="NO", MissingColours=", ".join(missing),
                WalifreyLines="", SupplierLineItems=0, Garments=6, ItemCostUSD=""))
    summary.append((cz, band, n_ok, sorted(avail)))

with io.open(os.path.join(OUT,"walifrey-singles-mapping.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

ws = [dict(CelesteColour=cc, WalifreyColour=WAL[cc][0], SizeBand=b,
           PriceUSD="%.2f" % WAL[cc][1][b], ChildASIN=worksheet[(WAL[cc][0], b)])
      for cc in C if WAL[cc][0] for b in ["Small-Medium","Large-X-Large","XX-Large","3X-Large"]
      if b in WAL[cc][1]]
with io.open(os.path.join(OUT,"walifrey-child-asin-worksheet.csv"),"w",encoding="utf-8",newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ws[0].keys())); w.writeheader(); w.writerows(ws)

T = len(targets)
print("WALIFREY SINGLES ONLY  (one brand, 6 line items, length always Full)")
print()
for cz, band, n_ok, avail in summary:
    print("  %-4s -> %-14s routable %3d/%d (%5.1f%%)   colours: %s"
          % (cz, band, n_ok, T, 100.0*n_ok/T, ", ".join(avail)))
print()
ok = sum(1 for r in rows if r["Routable"]=="YES")
print("  ALL combinations (462 x 8) : %s" % format(len(rows), ","))
print("  routable                   : %s (%.1f%%)" % (format(ok,","), 100.0*ok/len(rows)))
print("  unroutable                 : %s (%.1f%%)" % (format(len(rows)-ok,","), 100.0*(len(rows)-ok)/len(rows)))
print()
miss = collections.Counter()
for r in rows:
    if r["Routable"]=="NO":
        for m in r["MissingColours"].split(", "): miss[m]+=1
print("  unroutable rows by missing colour:", dict(miss))
print()
costs = sorted(float(r["ItemCostUSD"]) for r in rows if r["Routable"]=="YES")
print("  item cost: min $%.2f  median $%.2f  max $%.2f   (revenue $159.95)"
      % (costs[0], costs[len(costs)//2], costs[-1]))
print()
print("  IF CARBON IS DROPPED FROM THE PICKER (5 colours, C(10,6)=210 sets):")
for cz, band, n_ok, avail in summary:
    tgt5 = 210 if CB not in avail and len(avail)==5 else n_ok
    print("    %-4s %3d/210 (%5.1f%%)" % (cz, n_ok, 100.0*n_ok/210))
print()
print("  child ASINs needed: %d colour x size cells, %d known (Black), %d to read off the listing"
      % (len(ws), sum(1 for r in ws if r["ChildASIN"] and r["ChildASIN"]!="NEEDS_CHILD_ASIN"),
         sum(1 for r in ws if r["ChildASIN"]=="NEEDS_CHILD_ASIN")))
print()
print("Wrote walifrey-singles-mapping.csv and walifrey-child-asin-worksheet.csv")
