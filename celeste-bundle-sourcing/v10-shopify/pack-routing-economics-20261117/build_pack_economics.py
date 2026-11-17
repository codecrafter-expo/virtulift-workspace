import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/pack-routing-economics-20261117"
os.makedirs(OUT, exist_ok=True)
C = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
BK,HF,VA,CB,ER,GG = C
SM,LXL,XXL = "Small-Medium","Large-X-Large","XX-Large"

# ---- supplier catalogue, Celeste colour terms -------------------------------
# Walifrey singles (live AutoDS prices, 2026-11-17)
SINGLE = {
 BK: {SM:7.99, LXL:7.99, XXL:8.99},
 VA: {SM:9.99, LXL:9.99, XXL:9.99},
 HF: {SM:7.99, LXL:8.99, XXL:9.99},
 ER: {SM:9.99, LXL:9.99, XXL:9.99},
 GG: {SM:9.99, LXL:9.99, XXL:9.99},
 CB: {SM:9.99, LXL:9.99, XXL:9.99},
}
# Leafigure 2-packs (Regular/ankle). Black 12.99/13.99/14.99, others 14.99.
TWO = [
 ("2x Black",        [BK,BK], {SM:12.99, LXL:13.99, XXL:14.99}, {SM:"B0D6B1RTF4",LXL:"B0D6B1PGNH",XXL:"B0D69X35QQ"}),
 ("2x Volcanic Ash", [VA,VA], {SM:14.99, LXL:14.99, XXL:14.99}, {SM:"B0GYX6BKYC",LXL:"B0GYWV17Y1",XXL:"B0GYYJQ5KC"}),
 ("2x Carbon",       [CB,CB], {SM:14.99, LXL:14.99, XXL:14.99}, {SM:"B0GYX2NGRC",LXL:"B0GYX3BZXT",XXL:"B0GYX635G9"}),
 ("2x Hot Fudge",    [HF,HF], {SM:14.99, LXL:14.99, XXL:14.99}, {SM:"B0GYX2KG16",LXL:"B0GYYLJ8C6",XXL:"B0GYX8RC76"}),
 ("2x Grass Grey Green",[GG,GG],{SM:14.99,LXL:14.99,XXL:14.99}, {SM:"B0GYYRTSTB",LXL:"B0GYYFBN1L",XXL:"B0GYX2KSLB"}),
 ("Black+Volcanic Ash",[BK,VA],{SM:14.99,LXL:14.99,XXL:14.99}, {SM:"B0DG28932G",LXL:"B0DG24M3VB",XXL:"B0DG2DSY4Z"}),
 ("Black+Carbon",    [BK,CB], {SM:14.99, LXL:14.99, XXL:14.99}, {SM:"B0DG27B6M6",LXL:"B0DG28C7C2",XXL:"B0DG2NGFBJ"}),
 ("Black+Hot Fudge", [BK,HF], {SM:14.99, LXL:14.99, XXL:14.99}, {SM:"B0DG22GYB6",LXL:"B0DG29X95G",XXL:"B0DG22WRXG"}),
 ("Black+Grass Grey Green",[BK,GG],{SM:14.99,LXL:14.99,XXL:14.99},{SM:"B0F1CN2GWF",LXL:"B0F1CQM3Z4",XXL:"B0F1CNYQW6"}),
 ("Black+Evening Red",[BK,ER],{SM:14.99, LXL:14.99, XXL:14.99}, {SM:"B0GYWPTSC7",LXL:"B0GYWXSGB4",XXL:"B0GYWZT7N6"}),
]
# CHRLEISURE 4-packs
FOUR = [
 ("4x Black",              [BK,BK,BK,BK], 24.99, "B0H98NXG6R"),
 ("BK+VA+CB+ER",           [BK,VA,CB,ER], 19.99, "B0H98PL5LQ"),
 ("BK+VA+CB+GG",           [BK,VA,CB,GG], 24.99, "B0H98NVNVP"),
 ("BK+CB+HF+ER",           [BK,CB,HF,ER], 24.99, "B0HKMVL47L"),
]
# LZYVOO 6-packs
SIX = [
 ("6x Black",              [BK]*6,                 41.39, "B0DHG8X7K4"),
 ("3BK+VA+CB+HF",          [BK,BK,BK,VA,CB,HF],    41.39, "B0F1D3MWZM"),
 ("2BK+2VA+2CB",           [BK,BK,VA,VA,CB,CB],    41.39, "B0F1CXR8RN"),
 ("All Colours",           [BK,VA,CB,ER,GG,HF],    35.99, "B0DHGBBJSZ"),
]

def blocks(band, tier):
    b = []
    for n, m, pr, asin in TWO:
        b.append((n, collections.Counter(m), pr[band], "Leafigure", 2, asin[band]))
    if tier >= 2:
        for n, m, pr, asin in FOUR:
            b.append((n, collections.Counter(m), pr, "CHRLEISURE", 4, asin))
    if tier >= 3:
        for n, m, pr, asin in SIX:
            b.append((n, collections.Counter(m), pr, "LZYVOO", 6, asin))
    for col, pr in SINGLE.items():
        b.append(("1x " + col, collections.Counter([col]), pr[band], "Walifrey", 1, ""))
    return b

def cheapest(target, band, tier, n):
    """min-cost exact cover of `target` (Counter) totalling n garments."""
    bl = blocks(band, tier)
    states = {(0, ()): (0.0, ())}
    for _ in range(n):
        new = dict(states)
        for (g, ct), (cost, route) in states.items():
            if g >= n: continue
            cur = collections.Counter(dict(ct))
            for i, (nm, m, pr, br, sz, asin) in enumerate(bl):
                if g + sz > n: continue
                nxt = cur + m
                if any(nxt[k] > target[k] for k in nxt): continue
                if route and nm < route[-1]: continue
                key = (g + sz, tuple(sorted(nxt.items())))
                cand = (round(cost + pr, 2), route + (nm,))
                if key not in new or cand[0] < new[key][0]: new[key] = cand
        states = new
    return states.get((n, tuple(sorted(target.items()))))

def singles_only(target, band):
    return round(sum(SINGLE[c][band] * k for c, k in target.items()), 2)

BANDS = [("XS/S/M", SM), ("L/XL", LXL), ("2XL", XXL)]
TIERS = [(1, 2, 64.95), (2, 4, 114.95), (3, 6, 159.95)]
rows, summary = [], []
for tier, n, revenue in TIERS:
    sets = list(itertools.combinations_with_replacement(C, n))
    for label, band in BANDS:
        saved_cnt = tot_save = 0
        for t in sets:
            ctr = collections.Counter(t)
            best = cheapest(ctr, band, tier, n)
            so = singles_only(ctr, band)
            if not best: continue
            cost, route = best
            save = round(so - cost, 2)
            usespack = any(not r.startswith("1x ") for r in route)
            if save > 0: saved_cnt += 1; tot_save += save
            rows.append(dict(Tier="B%dG%dF" % (tier, tier), Pairs=n, SizeBand=label,
                ColourSet=" + ".join("%d x %s" % (ctr[c], c) for c in C if ctr[c]),
                CheapestRoute=" + ".join(route), UsesPack="YES" if usespack else "no",
                PackCostUSD="%.2f" % cost, SinglesCostUSD="%.2f" % so,
                SavingUSD="%.2f" % save,
                SavingPct="%.1f" % (100.0 * save / so) if so else "",
                Revenue="%.2f" % revenue))
        summary.append((tier, n, label, len(sets), saved_cnt, tot_save))

with io.open(os.path.join(OUT, "PACK-VS-SINGLES.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

print("CHEAPEST FULFILMENT: packs vs all-singles  (sizes XS-2XL only; packs don't exist above 2XL)")
print()
print("  %-7s %-6s %-8s %7s %9s %11s %11s" % ("tier","pairs","size","sets","cheaper","total save","avg save"))
for tier, n, label, nsets, cnt, tot in summary:
    print("  B%dG%dF   %-6d %-8s %7d %9d %11s %11s"
          % (tier, tier, n, label, nsets, cnt,
             "$%.2f" % tot, "$%.2f" % (tot / cnt) if cnt else "-"))
print()
pack = [r for r in rows if r["UsesPack"] == "YES"]
print("  rows where a pack is used : %d of %d" % (len(pack), len(rows)))
sv = sorted(float(r["SavingUSD"]) for r in rows)
print("  saving per order          : min $%.2f  median $%.2f  max $%.2f" % (sv[0], sv[len(sv)//2], sv[-1]))
print()
for tier, n, rev in TIERS:
    sub = [r for r in rows if r["Pairs"] == n]
    best = max(sub, key=lambda r: float(r["SavingUSD"]))
    print("  biggest win at %d pairs: %s (%s) saves $%s  [%s]"
          % (n, best["ColourSet"], best["SizeBand"], best["SavingUSD"], best["CheapestRoute"]))
print()
print("Wrote PACK-VS-SINGLES.csv (%d rows)" % len(rows))
