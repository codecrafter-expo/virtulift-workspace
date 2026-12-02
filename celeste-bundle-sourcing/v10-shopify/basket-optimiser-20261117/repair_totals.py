"""Put a mis-priced rewritten order back to the total the customer actually paid.

    python -I repair_totals.py                 # audit every rewritten order
    python -I repair_totals.py #1265           # stage the repair, commit nothing
    python -I repair_totals.py #1265 --send    # commit it

Why this is needed
------------------
Two defects in the rewrite moved money on orders that were already paid:

  * a fixedValue line discount is applied PER UNIT, so a line added at quantity
    2 took twice the intended discount (#1265: $129.90 instead of $64.95, which
    left the customer owed $64.95 they had paid);
  * an order-level code is re-allocated when the line set changes, so the net
    the planner read before the edit was not the net that existed after it
    (#1257, CELESTE5: $2.37 light).

watch_orders.py no longer has either defect. This repairs what they already
did. It does NOT re-plan the basket - the basket on these orders is correct and
AutoDS may already have acted on it. It only restores the money: the supplier
lines are re-staged one per unit and discounted until Shopify itself reports
nothing outstanding against what was paid.

Like the watcher, it refuses to commit an edit that does not balance.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W

ORDER_Q = """
query($q: String!) {
  orders(first: 1, query: $q) {
    nodes {
      id name createdAt tags
      displayFinancialStatus displayFulfillmentStatus
      netPaymentSet        { shopMoney { amount } }
      currentTotalPriceSet { shopMoney { amount } }
      totalOutstandingSet  { shopMoney { amount } }
      lineItems(first: 50) {
        nodes { id sku quantity currentQuantity variant { id }
                originalUnitPriceSet { shopMoney { amount } }
                discountedTotalSet   { shopMoney { amount } } }
      }
    }
  }
}
"""


def out_of(co):
    return round(float(co["totalOutstandingSet"]["shopMoney"]["amount"]), 2)


def repair(name, send):
    o = W.gql(ORDER_Q, {"q": "name:%s" % name})["orders"]["nodes"][0]
    paid = float(o["netPaymentSet"]["shopMoney"]["amount"])
    before = float(o["totalOutstandingSet"]["shopMoney"]["amount"])
    print("%s  paid $%.2f  total now $%s  outstanding $%.2f  (%s / %s)"
          % (o["name"], paid, o["currentTotalPriceSet"]["shopMoney"]["amount"],
             before, o["displayFinancialStatus"], o["displayFulfillmentStatus"]))
    if abs(before) < 0.005:
        print("   already balanced - nothing to do")
        return True

    # The supplier lines this rewrite added, as they stand now.
    adds = [ln for ln in o["lineItems"]["nodes"]
            if (ln["sku"] or "").startswith("CLX-V10-")
            and (ln["currentQuantity"] or 0) > 0]
    if not adds:
        print("   no supplier lines to re-stage - leaving it alone")
        return False
    for ln in adds:
        print("   re-staging %-24s qty %s at $%s"
              % (ln["sku"], ln["currentQuantity"],
                 ln["originalUnitPriceSet"]["shopMoney"]["amount"]))

    d = W.gql(W.BEGIN, {"id": o["id"]})["orderEditBegin"]
    if d["userErrors"]:
        print("   BEGIN FAILED %s" % json.dumps(d["userErrors"])[:200]); return False
    calc = d["calculatedOrder"]
    calc_id = calc["id"]

    # Zero the mis-priced supplier lines rather than trying to unpick their
    # discounts: a discount already applied per unit cannot be rescaled onto a
    # whole-cent per-unit value on a quantity-2 line, which is what caused this.
    # Match by VARIANT, not by line id: a CalculatedLineItem carries its own id,
    # not the order line's, so matching on the Order query's ids silently
    # matches nothing. watch_orders.rewrite matches by variant for the same
    # reason.
    want = set()
    for ln in adds:
        want.add(int(str(ln["variant"]["id"]).rsplit("/", 1)[-1]))
    zeroed = 0
    for cl in calc["lineItems"]["nodes"]:
        v = cl.get("variant")
        vid = int(str(v["id"]).rsplit("/", 1)[-1]) if v else 0
        if vid in want and (cl["sku"] or "").startswith("CLX-V10-") \
                and cl["editableQuantity"] > 0:
            r = W.gql(W.SET_QTY, {"id": calc_id, "lineItemId": cl["id"], "quantity": 0})
            e = r["orderEditSetQuantity"]["userErrors"]
            if e:
                print("   SET_QTY FAILED %s" % json.dumps(e)[:200]); return False
            zeroed += 1
    if zeroed != len(adds):
        print("   could only zero %d of %d supplier lines - stopping"
              % (zeroed, len(adds)))
        return False

    # Re-add them one line per unit, then discount by measurement.
    units = []
    for ln in adds:
        vid = ln["variant"]["id"]
        for _ in range(int(ln["currentQuantity"])):
            r = W.gql(W.ADD_VARIANT, {"id": calc_id, "variantId": vid, "quantity": 1})
            res = r["orderEditAddVariant"]
            if res["userErrors"]:
                print("   ADD FAILED %s" % json.dumps(res["userErrors"])[:200]); return False
            cl = res["calculatedLineItem"]
            units.append((ln["sku"], cl["id"],
                          float(cl["originalUnitPriceSet"]["shopMoney"]["amount"]),
                          res["calculatedOrder"]))

    # The same solver the watcher uses, so the repair and the thing it repairs
    # cannot drift apart.
    owed = W.balance_lines(calc_id, [(u[0], u[1], u[2]) for u in units],
                           0.0, lambda m: print("   " + m.strip()),
                           out_of(units[-1][3]))
    if owed is None:
        return False

    print("   staged outstanding: $%.2f  (was $%.2f)" % (owed, before))
    if abs(owed) >= 0.005:
        print("   NOT BALANCED - refusing to commit, nothing changed")
        return False
    if not send:
        print("   dry run - staged and balanced, NOT committed")
        return True

    note = ("Corrected the fulfilment adjustment: the supplier lines were "
            "re-staged one per unit and re-discounted so the order total "
            "matches what the customer paid.")
    r = W.gql(W.COMMIT, {"id": calc_id, "note": note})
    e = r["orderEditCommit"]["userErrors"]
    if e:
        print("   COMMIT FAILED %s" % json.dumps(e)[:200]); return False
    print("   COMMITTED")
    return True


def audit():
    Q = """
    query($q: String!, $after: String) {
      orders(first: 50, query: $q, after: $after, sortKey: CREATED_AT, reverse: true) {
        pageInfo { hasNextPage endCursor }
        nodes { name netPaymentSet { shopMoney { amount } }
                currentTotalPriceSet { shopMoney { amount } }
                totalOutstandingSet { shopMoney { amount } } }
      }
    }
    """
    after, rows = None, []
    while True:
        r = W.gql(Q, {"q": "tag:%s" % W.DONE_TAG, "after": after})["orders"]
        rows += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]
    bad = [n for n in rows
           if abs(float(n["totalOutstandingSet"]["shopMoney"]["amount"])) >= 0.005]
    print("rewritten orders: %d    out of balance: %d" % (len(rows), len(bad)))
    for n in bad:
        print("   %-8s paid $%-9s total $%-9s outstanding $%s"
              % (n["name"], n["netPaymentSet"]["shopMoney"]["amount"],
                 n["currentTotalPriceSet"]["shopMoney"]["amount"],
                 n["totalOutstandingSet"]["shopMoney"]["amount"]))
    return 0 if not bad else 1


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    send = "--send" in sys.argv
    if not args:
        return audit()
    ok = True
    for name in args:
        ok &= repair(name if name.startswith("#") else "#" + name, send)
        print("")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
