"""Did every rewritten order get the RIGHT basket, not just the right total?

    python -I audit_baskets.py

repair_totals.py checks the money. This checks the goods: for each rewritten
order it re-derives what the optimiser would buy today from the customer's
ORIGINAL lines, and compares that with the supplier lines actually on the
order. It also reports, per order, whether any garment ships a size other than
the one the customer bought.

Reading the output
------------------
`BASKET MISMATCH` means the lines on the order are not what the planner would
choose now - either the rewrite was wrong, or the book has changed since.

`ships smaller` is not necessarily a defect. The optimiser ranks fit first and
price second, and above XX-Large that is a real choice rather than a shortage.

No 2-pack is MADE above XX-Large, but the XX-Large pack is still usable at 3XL
and 4XL through the size cascade (3XL -> XX-Large), carrying subs=2 because
both garments ship a band small. So at 3XL the optimiser sees BOTH options and
picks on fit:

    Black              true-3XL single: yes  -> 2x single  $19.98  subs=0
    Carbon             true-3XL single: NO   -> pack       $14.99  subs=2
    Volcanic Ash       true-3XL single: NO   -> pack       $14.99  subs=2
    Grass Grey Green   true-3XL single: NO   -> pack       $14.99  subs=2
    Hot Fudge          3XL single ON HOLD    -> pack       $14.99  subs=2
    Evening Red        no 2x ER pack at all  -> 2x single  $19.98  subs=2

#1271 (2x Black, 3XL) took two true 3X-Large singles at $19.98 rather than the
$14.99 pack because Black is the one colour with a true-size single in stock.
That is the rule working, not a missing pack - and it is why AutoDS linking
"2 Pair / 3XL" to the 2XL ASIN is correct: it mirrors the same cascade, and is
genuinely taken for four of the six colours.
"""
import collections, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W
import order_to_basket as O
import order_rewrite as OR

Q = """
query($q: String!, $after: String) {
  orders(first: 50, query: $q, after: $after, sortKey: CREATED_AT, reverse: true) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id name createdAt tags
      netPaymentSet       { shopMoney { amount } }
      totalOutstandingSet { shopMoney { amount } }
      lineItems(first: 50) {
        nodes { id sku quantity currentQuantity variant { id }
                originalUnitPriceSet { shopMoney { amount } }
                discountAllocations { allocatedAmountSet { shopMoney { amount } } }
                customAttributes { key value } }
      }
    }
  }
}
"""


def planner_shape_from_original(o):
    """Like watch_orders.to_planner_shape, but using the ORIGINAL quantities.

    After a rewrite the customer's lines sit at currentQuantity 0, so the live
    shape would report "no V10 lines". The order still records what was bought,
    which is what we need to re-derive the basket.
    """
    items = []
    for ln in o["lineItems"]["nodes"]:
        if not ln.get("variant"):
            continue
        vid = int(str(ln["variant"]["id"]).rsplit("/", 1)[-1])
        if vid not in O.VARIANTS:
            continue
        items.append({
            "id": int(str(ln["id"]).rsplit("/", 1)[-1]),
            "variant_id": vid,
            "quantity": ln["quantity"] or 0,
            "price": ln["originalUnitPriceSet"]["shopMoney"]["amount"],
            "discount_allocations": [
                {"amount": d["allocatedAmountSet"]["shopMoney"]["amount"]}
                for d in (ln.get("discountAllocations") or [])],
            "properties": [{"name": a["key"], "value": a["value"]}
                           for a in (ln.get("customAttributes") or [])],
        })
    return {"id": int(str(o["id"]).rsplit("/", 1)[-1]), "name": o["name"],
            "line_items": items}


def main():
    after, rows = None, []
    while True:
        r = W.gql(Q, {"q": "tag:%s" % W.DONE_TAG, "after": after})["orders"]
        rows += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]

    print("rewritten orders: %d" % len(rows))
    print("")
    bad, subs, ok = [], [], 0
    for o in rows:
        shaped = planner_shape_from_original(o)
        p = OR.plan(shaped)

        on_order = collections.Counter()
        for ln in o["lineItems"]["nodes"]:
            sku = ln["sku"] or ""
            if sku.startswith("CLX-V10-") and (ln["currentQuantity"] or 0) > 0:
                on_order[sku] += ln["currentQuantity"]

        if not p.get("ok"):
            print("%-7s COULD NOT RE-PLAN: %s" % (o["name"], (p.get("why") or "")[:60]))
            bad.append((o["name"], "could not re-plan", dict(on_order), {}))
            continue

        want = collections.Counter()
        for a in p["adds"]:
            want[a["sku"]] += a["quantity"]

        size = p["size"]
        wrong_size = [s for s in on_order if not s.endswith("-" + size)]

        if want == on_order:
            ok += 1
            flag = ""
            if wrong_size:
                flag = "   ships a size other than %s: %s" % (size, ", ".join(wrong_size))
                subs.append((o["name"], flag))
            print("%-7s OK   %-28s $%-7s %s"
                  % (o["name"], "%s/%s" % (p["tier"], size), p["costUSD"],
                     ", ".join("%dx %s" % (v, k) for k, v in sorted(on_order.items()))))
            if flag:
                print("        %s" % flag.strip())
        else:
            bad.append((o["name"], "basket mismatch", dict(on_order), dict(want)))
            print("%-7s BASKET MISMATCH  %s" % (o["name"], "%s/%s" % (p["tier"], size)))
            print("        on the order : %s"
                  % ", ".join("%dx %s" % (v, k) for k, v in sorted(on_order.items())))
            print("        planner wants: %s"
                  % ", ".join("%dx %s" % (v, k) for k, v in sorted(want.items())))

    print("")
    print("baskets correct : %d" % ok)
    print("mismatches      : %d" % len(bad))
    for name, why, got, want in bad:
        print("   %-7s %s" % (name, why))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
