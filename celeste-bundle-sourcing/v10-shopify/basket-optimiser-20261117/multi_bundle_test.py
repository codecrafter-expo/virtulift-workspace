"""Plan orders that hold MORE THAN ONE bundle, the shape that used to be refused.

    python multi_bundle_test.py            # 600 pairs + 200 triples
    python multi_bundle_test.py 2000       # more pairs

Why this is its own test
------------------------
`coverage_test.py` proves every BASKET-BOOK row plans correctly on its own. It
cannot catch anything about combining them, and combining is where the new risk
sits: the per-line discounts have to reproduce ONE order total across baskets
that were priced separately, and two bundles at the same size can resolve to the
same pack variant, which has to end up as one line of qty 2 rather than two
lines that look like a duplicate.

What it asserts, per order
--------------------------
1. the plan is accepted at all, and reports the right number of bundles
2. the added lines reconcile to the net the customer paid, to the cent
3. no added line is negative or zero-priced into nonsense
4. every added SKU ends in the size of the bundle that asked for it
5. the merged quantities still equal the sum of what the book rows asked for -
   merging must not quietly drop or double a pack
6. no variant appears on two separate added lines
"""
import collections, csv, json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order_to_basket as O
import order_rewrite as OR

HERE = os.path.dirname(os.path.abspath(__file__))
TIER_CODE = {"B1G1F": "1", "B2G2F": "2", "B3G3F": "3"}

# (colour, size) -> a V10 customer variant id
REV = {}
for vid, (colour, length, size) in O.VARIANTS.items():
    REV.setdefault((colour, size), vid)


def colours_of(row):
    out = []
    for part in row["ColourSet"].split("+"):
        part = part.strip()
        n, _, name = part.partition("x ")
        out += [name.strip()] * int(n)
    return out


def lines_for(row, bundle_id, start_id, unit):
    """V10 customer lines for one bundle, priced so the order nets a real sum."""
    items = []
    for i, c in enumerate(colours_of(row)):
        vid = REV.get((c, row["Size"]))
        if not vid:
            return None
        # Half the garments carry the money, half are the "free" ones - the same
        # shape the live B1G1F/B2G2F/B3G3F carts produce.
        price = unit if i % 2 == 0 else "0.00"
        items.append({"id": start_id + i, "variant_id": vid, "quantity": 1,
                      "price": price,
                      "discount_allocations": [{"amount": "0.00"}],
                      "properties": [{"name": "_clx_v10_bundle", "value": bundle_id},
                                     {"name": "_clx_v10_tier",
                                      "value": TIER_CODE[row["Tier"]]}]})
    return items


def synth(rows):
    items, nid = [], 1
    for n, row in enumerate(rows):
        got = lines_for(row, "bndl-%d" % n, nid, "64.95")
        if got is None:
            return None
        items += got
        nid += len(got)
    return {"id": 1, "name": "#MULTI", "line_items": items}


def check(rows, p, fail):
    if not p.get("ok"):
        fail[(p.get("why") or "?")[:58]] += 1
        return False
    if p.get("bundleCount") != len(rows):
        fail["bundleCount != bundles ordered"] += 1
        return False

    charged = round(sum(a["chargeUSD"] for a in p["adds"]), 2)
    if abs(charged - p["targetTotalUSD"]) >= 0.005:
        fail["added lines do not reconcile to what was paid"] += 1
        return False
    if any(a["chargeUSD"] < 0 for a in p["adds"]):
        fail["a line was discounted below zero"] += 1
        return False

    # every SKU must end in the size of the bundle that wanted it
    want_sizes = collections.Counter(r["Size"] for r in rows)
    got_sizes = collections.Counter()
    for a in p["adds"]:
        tail = a["sku"].rsplit("-", 1)[-1]
        got_sizes[tail] += 1
        if tail not in want_sizes:
            fail["added SKU is in a size nobody ordered"] += 1
            return False

    # merging must conserve packs: units added == units the book rows asked for
    want_units = 0
    for r in rows:
        want_units += sum(q for q, _i, _a in OR.parse_basket(r["Basket"]))
    got_units = sum(a["quantity"] for a in p["adds"])
    if want_units != got_units:
        fail["merge changed the number of packs bought"] += 1
        return False

    vids = [a["variantId"] for a in p["adds"]]
    if len(vids) != len(set(vids)):
        fail["same variant on two separate added lines"] += 1
        return False
    return True


def run(rows_all, n_orders, per_order, rnd, label):
    ok, fail = 0, collections.Counter()
    worst = []
    for _ in range(n_orders):
        rows = [rnd.choice(rows_all) for _ in range(per_order)]
        o = synth(rows)
        if o is None:
            fail["could not build a synthetic order"] += 1
            continue
        p = OR.plan(o)
        if check(rows, p, fail):
            ok += 1
        elif len(worst) < 5:
            worst.append((" + ".join("%s/%s" % (r["Tier"], r["Size"]) for r in rows),
                          (p.get("why") or "see above")[:52]))
    print("%-22s %4d / %-4d planned correctly" % (label, ok, n_orders))
    for w, c in fail.most_common():
        print("    %-58s %d" % (w, c))
    for ex in worst:
        print("    e.g. %-28s %s" % ex)
    return ok == n_orders


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    rows = list(csv.DictReader(open(os.path.join(HERE, "BASKET-BOOK.csv"),
                                    encoding="utf-8")))
    rnd = random.Random(20261119)        # fixed seed: a failure is reproducible
    print("book rows available   : %d" % len(rows))
    print("")
    good = run(rows, n, 2, rnd, "two bundles / order")
    good &= run(rows, max(1, n // 3), 3, rnd, "three bundles / order")

    # The case worth naming: the same bundle twice. Both resolve to the same
    # packs at the same size, so EVERY added line should merge to double
    # quantity - the shape most likely to be silently double-counted.
    same = [r for r in rows if r["Size"] == "M"][:1] * 2
    p = OR.plan(synth(same))
    print("")
    print("same bundle ordered twice (%s / %s):" % (same[0]["Tier"], same[0]["Size"]))
    if p.get("ok"):
        for a in p["adds"]:
            print("    %dx %-26s %-22s $%.2f" % (a["quantity"], a["item"][:26],
                                                 a["sku"], a["chargeUSD"]))
        print("    total charged $%.2f  vs paid $%.2f"
              % (sum(a["chargeUSD"] for a in p["adds"]), p["targetTotalUSD"]))
        doubled = all(a["quantity"] % 2 == 0 for a in p["adds"])
        print("    every line merged to an even quantity: %s" % doubled)
        good &= doubled
    else:
        print("    REFUSED: %s" % p.get("why"))
        good = False

    print("")
    print("RESULT: %s" % ("all multi-bundle orders plan correctly" if good
                          else "FAILURES ABOVE - do not ship"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
