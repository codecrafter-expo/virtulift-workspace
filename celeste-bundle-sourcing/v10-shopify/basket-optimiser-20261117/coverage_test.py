"""Run EVERY row of BASKET-BOOK.csv through the rewrite planner.

    python coverage_test.py

Answers one question with a number instead of a shrug: can the automation
rewrite every order the book can describe, or only the ones we happened to try?
Each row is turned into a synthetic order whose V10 lines match that row's tier,
size and colour set, and planned exactly as watch_orders would plan a real one.
"""
import collections, csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order_to_basket as O
import order_rewrite as OR

# (colour, size) -> a V10 customer variant id, 7/8 length arbitrarily
REV = {}
for vid, (colour, length, size) in O.VARIANTS.items():
    REV.setdefault((colour, size), vid)

TIER_PAIRS = {"B1G1F": 2, "B2G2F": 4, "B3G3F": 6}


def synth(row):
    colours = []
    for part in row["ColourSet"].split("+"):
        part = part.strip()
        n, _, name = part.partition("x ")
        colours += [name.strip()] * int(n)
    size = row["Size"]
    tier = {"B1G1F": "1", "B2G2F": "2", "B3G3F": "3"}[row["Tier"]]
    items = []
    for c in colours:
        vid = REV.get((c, size))
        if not vid:
            return None
        items.append({"id": len(items) + 1, "variant_id": vid, "quantity": 1,
                      "price": "64.95",
                      "discount_allocations": [{"amount": "0.00"}],
                      "properties": [{"name": "_clx_v10_bundle", "value": "bndl"},
                                     {"name": "_clx_v10_tier", "value": tier}]})
    return {"id": 1, "name": "#SYNTH", "line_items": items}


def main():
    rows = list(csv.DictReader(open(os.path.join(os.path.dirname(
        os.path.abspath(__file__)), "BASKET-BOOK.csv"), encoding="utf-8")))
    ok = 0
    why = collections.Counter()
    bad = []
    for r in rows:
        o = synth(r)
        if o is None:
            why["could not build a synthetic order"] += 1
            continue
        p = OR.plan(o)
        if p.get("ok"):
            ok += 1
            # the size on every added line must be the size ordered
            for a in p["adds"]:
                if not a["sku"].endswith("-" + r["Size"]):
                    why["added line SKU size != ordered size"] += 1
                    bad.append((r["Tier"], r["Size"], a["sku"]))
                    break
        else:
            w = (p.get("why") or "?")[:60]
            why[w] += 1
            if len(bad) < 6:
                bad.append((r["Tier"], r["Size"], w))
    print("book rows planned : %d" % len(rows))
    print("rewrite OK        : %d  (%.1f%%)" % (ok, 100.0 * ok / len(rows)))
    print("")
    if why:
        print("not OK / flagged:")
        for w, n in why.most_common():
            print("   %-62s %d" % (w, n))
    if bad:
        print("")
        print("examples:")
        for b in bad[:6]:
            print("   %-7s %-4s %s" % b)
    return 0 if ok == len(rows) and not why else 1


if __name__ == "__main__":
    sys.exit(main())
