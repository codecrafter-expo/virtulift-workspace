import sys, collections, itertools, statistics, os
D = r"C:/Users/keita/OneDrive/Desktop/.claude/worktrees/variant-combinations-mapping-edc22f/celeste-bundle-sourcing/v10-shopify/basket-optimiser-20261117"
sys.path.insert(0, D)
import catalog as C, resolve_basket as R

def limited(colours, size, allow):
    """allow: set of families from {'Leafigure','CHRLEISURE','LZYVOO'}; Walifrey always on."""
    target = collections.Counter(colours); n = sum(target.values())
    blocks = [b for b in R.available_blocks(size, n) if b[4] == "Walifrey" or b[4] in allow]
    states = {(0, ()): (0, 0.0, ())}
    for _ in range(n):
        nxt = dict(states)
        for (u, ct), (sb, cost, route) in states.items():
            if u >= n: continue
            cur = collections.Counter(dict(ct))
            for i, blk in enumerate(blocks):
                mix, pr, sz, bs = blk[1], blk[2], blk[5], blk[7]
                if u + sz > n: continue
                m = cur + mix
                if any(m[k] > target[k] for k in m): continue
                if route and i < route[-1]: continue
                key = (u + sz, tuple(sorted(m.items())))
                cand = (sb + bs, round(cost + pr, 2), route + (i,))
                if key not in nxt or (cand[0], cand[1]) < (nxt[key][0], nxt[key][1]): nxt[key] = cand
        states = nxt
    h = states.get((n, tuple(sorted(target.items()))))
    return h[1] if h else None

SC = {"all three": {"Leafigure","CHRLEISURE","LZYVOO"},
      "2-pack only": {"Leafigure"},
      "2+4 pack": {"Leafigure","CHRLEISURE"},
      "singles only": set()}
tot = {k: 0.0 for k in SC}
n = 0
for tier, pairs in R.PAIRS.items():
    for combo in itertools.combinations_with_replacement(C.COLOURS, pairs):
        for size in C.SIZES:
            base = R.singles_only(list(combo), size)
            n += 1
            for k, allow in SC.items():
                c = limited(list(combo), size, allow)
                tot[k] += (base - c) if c is not None else 0.0
print("SAVING BY HOW MANY PACK PRODUCTS YOU BUILD   (%d orders)" % n)
print()
base = tot["all three"]
print("  %-14s %14s %10s %12s" % ("scope", "total saving", "share", "avg/order"))
for k in ["singles only", "2-pack only", "2+4 pack", "all three"]:
    print("  %-14s %14s %9.1f%% %12s"
          % (k, "$%.2f" % tot[k], 100.0 * tot[k] / base if base else 0, "$%.2f" % (tot[k] / n)))
