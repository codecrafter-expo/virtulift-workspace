"""Revenue for qty 1..8 per offer variation. Shipping excluded.
Free-unit offers use the standard paid-unit formula; fixed-price bundle offers
use DP to find the CHEAPEST way to buy N (what a correctly configured ladder gives)."""
import json, halara_common as hc

INF = float('inf')

def free_unit(price, every):
    """every=3 -> buy 2 get 1 free (every 3rd free)."""
    return lambda n: round(price * (n - n // every), 2)

def bundles(price, tiers):
    """tiers: {qty: total_price}. DP for min cost of exactly n (singles at `price`)."""
    def f(n):
        best = [0.0] + [INF] * n
        for i in range(1, n + 1):
            best[i] = best[i - 1] + price          # add a single
            for q, tp in tiers.items():
                if i >= q and best[i - q] + tp < best[i]:
                    best[i] = best[i - q] + tp
            best[i] = round(best[i], 2)
        return best[n]
    return f

def flat(price):
    return lambda n: round(price * n, 2)

# product -> (arm, handle, unit price, mechanic label, revenue fn)
P = [
 ("A","control-no-offer",            39.95,"no offer (straight price)", flat(39.95)),
 ("A","buy-2-get-1-free",            49.95,"every 3rd free",            free_unit(49.95,3)),
 ("A","buy-2-for-59",                34.95,"2/$59 · 4/$118",            bundles(34.95,{2:59.0,4:118.0})),
 ("A","buy-2-for-69",                39.95,"2/$69 · 4/$138",            bundles(39.95,{2:69.0,4:138.0})),
 ("A","clearance-sale",              44.95,"markdown only",             flat(44.95)),
 ("A","buy-3-get-4th-free",          39.95,"every 4th free",            free_unit(39.95,4)),
 ("A","buy-1-get-1-free",            34.95,"every 2nd free",            free_unit(34.95,2)),
 ("A","buy-3-for-59",                22.95,"3/$59 · 4/$78",             bundles(22.95,{3:59.0,4:78.0})),
 ("A","mix-match-3-for-99",          39.95,"3/$99",                     bundles(39.95,{3:99.0})),
 ("A","limited-time-sale",           44.95,"markdown only",             flat(44.95)),
 ("B","control-no-offer-compare-at", 39.95,"no offer (straight price)", flat(39.95)),
 ("B","buy-2-get-1-free-compare-at", 39.95,"every 3rd free",            free_unit(39.95,3)),
 ("B","buy-2-for-59-compare-at",     34.95,"2/$59 · 4/$118",            bundles(34.95,{2:59.0,4:118.0})),
 ("B","buy-2-for-69-compare-at",     39.95,"2/$69 · 4/$138",            bundles(39.95,{2:69.0,4:138.0})),
 ("B","buy-1-get-1-free-compare-at", 24.95,"every 2nd free",            free_unit(24.95,2)),
 ("B","buy-3-for-59-compare-at",     29.95,"3/$59 · 4/$78",             bundles(29.95,{3:59.0,4:78.0})),
 ("B","buy-3-get-4th-free-compare-at",49.95,"every 4th free",           free_unit(49.95,4)),
 ("C","limited-time-sale-compare-at",19.95,"markdown only",             flat(19.95)),
 ("C","sale-9-95",                    9.95,"markdown only",             flat(9.95)),
 ("C","sale-14-95",                  14.95,"markdown only",             flat(14.95)),
 ("C","sale-19-95",                  19.95,"markdown only",             flat(19.95)),
 ("C","sale-19-95-shallow",          19.95,"markdown only",             flat(19.95)),
 ("C","sale-24-95",                  24.95,"markdown only",             flat(24.95)),
]

rows = []
for arm, h, pr, mech, fn in P:
    rev = [fn(n) for n in range(1, 9)]
    rows.append({"arm": arm, "handle": h, "price": pr, "mech": mech,
                 "rev": rev, "aov8": rev[7], "eff8": round(rev[7] / 8, 2)})
hc.write_json(hc.OUTPUT.parent / "cache" / "revenue_ladder.json", rows)

hdr = "%-34s %-8s %-22s " % ("PRODUCT", "unit", "mechanic") + "".join("%9s" % ("x%d" % n) for n in range(1, 9)) + "%10s" % "$/unit@8"
print(hdr); print("-" * len(hdr))
cur = None
for r in rows:
    if r["arm"] != cur:
        cur = r["arm"]; print("--- ARM %s ---" % cur)
    print("%-34s $%-7.2f %-22s " % (r["handle"][:34], r["price"], r["mech"][:22])
          + "".join("%9.2f" % v for v in r["rev"]) + "%10.2f" % r["eff8"])
