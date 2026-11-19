import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/b3g3-combination-space-20261116"
C = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
BK,HF,VA,CB,ER,GG = C

# Owner crosswalk, confirmed 2026-11-16:
# navy->Carbon, gray->Volcanic Ash, burgundy/wine->Evening Red,
# army green->Grass Grey Green, brown->Hot Fudge.
PACKS = [
 ("six-1", [BK]*6,              41.39, "LZYVOO",     "six"),
 ("six-2", [BK,BK,BK,VA,CB,HF], 41.39, "LZYVOO",     "six"),
 ("six-3", [BK,BK,VA,VA,CB,CB], 41.39, "LZYVOO",     "six"),
 ("six-4", [BK,VA,CB,ER,GG,HF], 35.99, "LZYVOO",     "six"),
 ("four-1",[BK]*4,              24.99, "CHRLEISURE", "four"),
 ("four-2",[BK,VA,CB,ER],       19.99, "CHRLEISURE", "four"),
 ("four-3",[BK,VA,CB,GG],       24.99, "CHRLEISURE", "four"),
 ("four-4",[BK,CB,HF,ER],       24.99, "CHRLEISURE", "four"),
 ("two-1", [BK,CB],             14.99, "Leafigure",  "two"),
 ("two-2", [BK,BK],             13.99, "Leafigure",  "two"),
 ("two-3", [BK,VA],             14.99, "Leafigure",  "two"),
 ("two-4", [BK,GG],             14.99, "Leafigure",  "two"),
]
# SINOPHANT singles: no Carbon/Navy route verified anywhere (bogo-15/EXPANDED-COSTS.md)
SINGLE_COLOURS_SML = [BK, VA, HF, ER, GG]
SINGLE_COLOURS_3XL = [BK]                      # only Black exists at 3X-Large / 4X-Large

# Owner size rules 2026-11-16: 3XL->3XL, 4XL->3XL, 2XL->2XL. XS->S assumed (unconfirmed).
# Which block families exist at each Celeste size, from pack-routing-20261110/README.md.
SIZES = [
 # celeste, supplier label,        six,  four,  two,   singles
 ("XS",  "Small / Small-Medium",   True, True,  True,  SINGLE_COLOURS_SML),
 ("S",   "Small / Small-Medium",   True, True,  True,  SINGLE_COLOURS_SML),
 ("M",   "Medium / Small-Medium",  True, True,  True,  SINGLE_COLOURS_SML),
 ("L",   "Large / Large-X-Large",  True, True,  True,  SINGLE_COLOURS_SML),
 ("XL",  "X-Large / Large-X-Large",True, True,  True,  SINGLE_COLOURS_SML),
 ("2XL", "XX-Large",               True, True,  True,  SINGLE_COLOURS_SML),
 ("3XL", "3X-Large",               True, False, False, SINGLE_COLOURS_3XL),
 ("4XL", "3X-Large (4XL->3XL)",    True, False, False, SINGLE_COLOURS_3XL),
]

targets = list(itertools.combinations_with_replacement(C, 6))

def solve(has_six, has_four, has_two, singles):
    blocks = []
    for n, m, p, b, fam in PACKS:
        if fam == "six"  and not has_six:  continue
        if fam == "four" and not has_four: continue
        if fam == "two"  and not has_two:  continue
        blocks.append((n, collections.Counter(m), p, b, len(m)))
    for col in singles:
        blocks.append(("1x-" + col, collections.Counter([col]), 7.99, "SINOPHANT", 1))
    BRAND = dict((b[0], b[3]) for b in blocks)
    def score(route, cost):
        return (len(route), len({BRAND[n] for n in route}), round(cost, 2))
    states = {(0, ()): (0.0, ())}
    for _ in range(6):
        new = dict(states)
        for (g, ctup), (cost, route) in states.items():
            if g >= 6: continue
            ctr = collections.Counter(dict(ctup))
            for name, bctr, price, brand, size in blocks:
                if g + size > 6: continue
                if route and name < route[-1]: continue
                key = (g + size, tuple(sorted((ctr + bctr).items())))
                cand = (cost + price, route + (name,))
                if key not in new or score(cand[1], cand[0]) < score(new[key][1], new[key][0]):
                    new[key] = cand
        states = new
    return {ctup: v for (g, ctup), v in states.items() if g == 6}, BRAND

rows = []
summary = []
for cz, slabel, h6, h4, h2, sing in SIZES:
    full, BRAND = solve(h6, h4, h2, sing)
    n_ok = n_pack = 0
    for t in targets:
        ctr = collections.Counter(t)
        key = tuple(sorted(ctr.items()))
        label = " + ".join("%d x %s" % (ctr[c], c) for c in C if ctr[c])
        if key in full:
            cost, route = full[key]
            brands = sorted({BRAND[n] for n in route})
            one = len(route) == 1 and not route[0].startswith("1x")
            n_ok += 1; n_pack += one
            rows.append(dict(Size=cz, SupplierSize=slabel, Length="Full Length (always)",
                ColourCombination=label, CarbonPairs=ctr[CB], Routable="YES",
                RouteType="ONE_PACK" if one else "COMPOSED",
                Route=" + ".join(route), SupplierLineItems=len(route),
                BrandsMixed=len(brands), Brands=", ".join(brands),
                ItemCostUSD="%.2f" % cost))
        else:
            rows.append(dict(Size=cz, SupplierSize=slabel, Length="Full Length (always)",
                ColourCombination=label, CarbonPairs=ctr[CB], Routable="NO",
                RouteType="UNROUTABLE", Route="", SupplierLineItems=0,
                BrandsMixed=0, Brands="", ItemCostUSD=""))
    summary.append((cz, slabel, n_ok, n_pack))

with io.open(os.path.join(OUT, "colour-routing-by-size.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

T = len(targets)
print("ROUTING 462 COLOUR SETS x 8 SIZES  (length always Full; 3XL->3XL, 4XL->3XL, 2XL->2XL)")
print()

for cz, slabel, n_ok, n_pack in summary:
    print("  %-5s %-26s routable %3d/%d (%5.1f%%)   one-pack %d"
          % (cz, slabel, n_ok, T, 100.0*n_ok/T, n_pack))
print()
tot = len(rows); ok = sum(1 for r in rows if r["Routable"] == "YES")
print("  ALL combinations (462 x 8) : %s" % format(tot, ","))
print("  routable                   : %s (%.1f%%)" % (format(ok, ","), 100.0*ok/tot))
print("  unroutable                 : %s (%.1f%%)" % (format(tot-ok, ","), 100.0*(tot-ok)/tot))
print()
print("  3XL / 4XL collapse: only LZYVOO six-packs and Black singles exist at 3X-Large,")
print("  so no 4-packs, no 2-packs and no non-black singles are available there.")
print()
bysize_bad = collections.Counter(r["Size"] for r in rows if r["Routable"] == "NO")
print("  unroutable rows by size:", dict((cz, bysize_bad[cz]) for cz, *_ in SIZES))
print()
print("Wrote " + os.path.join(OUT, "colour-routing-by-size.csv"))
