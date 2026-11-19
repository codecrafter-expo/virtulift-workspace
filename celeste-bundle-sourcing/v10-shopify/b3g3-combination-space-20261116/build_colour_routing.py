import csv, io, itertools, collections, os

OUT = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/b3g3-combination-space-20261116"
C = ["Black","Hot Fudge","Volcanic Ash","Carbon","Evening Red","Grass Grey Green"]
BK,HF,VA,CB,ER,GG = C

# Building blocks verified in pack-routing-20261110 / offer-leggings-only / bogo-15.
# Prices are the snapshot observations recorded Nov 10-11 2026, not current quotes.
BLOCKS = [
 ("six-1",  [BK]*6,              41.39, "LZYVOO"),
 ("six-2",  [BK,BK,BK,VA,CB,HF], 41.39, "LZYVOO"),
 ("six-3",  [BK,BK,VA,VA,CB,CB], 41.39, "LZYVOO"),
 ("six-4",  [BK,VA,CB,ER,GG,HF], 35.99, "LZYVOO"),
 ("four-1", [BK]*4,              24.99, "CHRLEISURE"),
 ("four-2", [BK,VA,CB,ER],       19.99, "CHRLEISURE"),
 ("four-3", [BK,VA,CB,GG],       24.99, "CHRLEISURE"),
 ("four-4", [BK,CB,HF,ER],       24.99, "CHRLEISURE"),
 ("two-1",  [BK,CB],             14.99, "Leafigure"),
 ("two-2",  [BK,BK],             13.99, "Leafigure"),
 ("two-3",  [BK,VA],             14.99, "Leafigure"),
 ("two-4",  [BK,GG],             14.99, "Leafigure"),
 # singles: NO Carbon/Navy route was ever verified (bogo-15/EXPANDED-COSTS.md)
 ("1x-Black",            [BK], 7.99, "SINOPHANT"),
 ("1x-Volcanic Ash",     [VA], 7.99, "SINOPHANT"),
 ("1x-Hot Fudge",        [HF], 7.99, "SINOPHANT"),
 ("1x-Evening Red",      [ER], 7.99, "SINOPHANT"),
 ("1x-Grass Grey Green", [GG], 7.99, "SINOPHANT"),
]
BLOCKS = [(n, collections.Counter(m), p, b, len(m)) for n,m,p,b in BLOCKS]

targets = list(itertools.combinations_with_replacement(C, 6))
best = {}   # target ctr key -> (cost, [names], brands)

def search(i, remaining, left, chosen, cost):
    """Enumerate block multisets totalling exactly 6 garments."""
    if left == 0:
        key = tuple(sorted(chosen))
        tot = collections.Counter()
        for n in chosen:
            tot += dict(BLOCKS[[b[0] for b in BLOCKS].index(n)][1])
        return
    return

# direct DP: build achievable colour multisets of exactly 6 garments, min cost
# state: (garments, frozen colour counter) -> (cost, route)
BRAND = dict((b[0], b[3]) for b in BLOCKS)
def score(route, cost):
    return (len(route), len({BRAND[n] for n in route}), round(cost, 2))
states = {(0, ()): (0.0, ())}
for _ in range(6):
    new = dict(states)
    for (g, ctup), (cost, route) in states.items():
        if g >= 6: continue
        ctr = collections.Counter(dict(ctup))
        for name, bctr, price, brand, size in BLOCKS:
            if g + size > 6: continue
            # keep route canonical (sorted) to collapse permutations
            if route and name < route[-1]: continue
            nctr = ctr + bctr
            key = (g + size, tuple(sorted(nctr.items())))
            cand = (cost + price, route + (name,))
            if key not in new or score(cand[1], cand[0]) < score(new[key][1], new[key][0]):
                new[key] = cand
    states = new

full = {ctup: v for (g, ctup), v in states.items() if g == 6}

rows = []
cover = collections.Counter()
for t in targets:
    ctr = collections.Counter(t)
    key = tuple(sorted(ctr.items()))
    label = " + ".join("%d x %s" % (ctr[c], c) for c in C if ctr[c])
    if key in full:
        cost, route = full[key]
        brands = sorted({dict((b[0],b[3]) for b in BLOCKS)[n] for n in route})
        kind = ("ONE_PACK" if len(route) == 1 and not route[0].startswith("1x")
                else "ALL_SINGLES" if all(n.startswith("1x") for n in route)
                else "COMPOSED")
        cover[kind] += 1
        rows.append(dict(ColourCombination=label, CarbonPairs=ctr[CB], Routable="YES",
                         RouteType=kind, Route=" + ".join(route),
                         SupplierOrders=len(route), BrandsMixed=len(brands),
                         Brands=", ".join(brands), ItemCostUSD="%.2f" % cost))
    else:
        cover["UNROUTABLE"] += 1
        rows.append(dict(ColourCombination=label, CarbonPairs=ctr[CB], Routable="NO",
                         RouteType="UNROUTABLE", Route="", SupplierOrders=0,
                         BrandsMixed=0, Brands="", ItemCostUSD=""))

with io.open(os.path.join(OUT, "colour-routing-462.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

tot = len(targets)
print("ROUTING THE 462 COLOUR SETS (colour is the only axis; size via your ladder, length always Full)")
print()
for k in ["ONE_PACK","COMPOSED","ALL_SINGLES","UNROUTABLE"]:
    print("  %-12s %4d  %5.1f%%" % (k, cover[k], 100.0*cover[k]/tot))
print("  %-12s %4d" % ("TOTAL", tot))
print()
routable = tot - cover["UNROUTABLE"]
print("  routable total : %d of %d (%.1f%%)" % (routable, tot, 100.0*routable/tot))
print()
print("CARBON IS THE CONSTRAINT")
nocb = [r for r in rows if r["CarbonPairs"] == 0]
wcb  = [r for r in rows if r["CarbonPairs"] > 0]
print("  sets with NO Carbon : %3d  routable %3d" % (len(nocb), sum(1 for r in nocb if r["Routable"]=="YES")))
print("  sets WITH Carbon    : %3d  routable %3d" % (len(wcb),  sum(1 for r in wcb  if r["Routable"]=="YES")))
print()
print("  unroutable by Carbon pair count:")
bad = collections.Counter(r["CarbonPairs"] for r in rows if r["Routable"]=="NO")
for k in sorted(bad): print("    %d x Carbon : %3d sets" % (k, bad[k]))
print()
print("COST / COMPLEXITY of the routable sets")
costs = sorted(float(r["ItemCostUSD"]) for r in rows if r["Routable"]=="YES")
print("  item cost  min $%.2f   median $%.2f   max $%.2f   (revenue $159.95)"
      % (costs[0], costs[len(costs)//2], costs[-1]))
so = collections.Counter(r["SupplierOrders"] for r in rows if r["Routable"]=="YES")
print("  supplier line items per order:", dict(sorted(so.items())))
bm = collections.Counter(r["BrandsMixed"] for r in rows if r["Routable"]=="YES")
print("  distinct brands per order    :", dict(sorted(bm.items())))
print()
print("IF CARBON WERE DROPPED FROM THE B3G3F PICKER (5 colours)")
print("  colour sets = C(9,5) = %d, all routable = %s"
      % (len(nocb), all(r["Routable"]=="YES" for r in nocb)))
print()
print("Wrote " + os.path.join(OUT, "colour-routing-462.csv"))
