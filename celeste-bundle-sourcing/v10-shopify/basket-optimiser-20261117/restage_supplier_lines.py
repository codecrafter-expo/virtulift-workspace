"""Re-stage supplier lines on an already-rewritten order, to make AutoDS see them.

    python -I restage_supplier_lines.py "#1273" --product 8065744306227
    python -I restage_supplier_lines.py "#1273" --product 8065744306227 --send

Why
---
AutoDS imports an order's lines when it reads the order. A product that was
UNTRACKED at that moment contributes nothing, and AutoDS does not backfill it
later: mapping the product afterwards does not make the missing line appear,
and tagging the order does not either - measured on 2026-12-02, twelve minutes
after an `autods-resync` tag, with no change.

What does stand a chance is a real order edit. Zeroing the line and adding the
same variant back produces a NEW line item, which is a change to the order
itself rather than to its tags. This does not GUARANTEE AutoDS picks it up; it
is the strongest lever available on this side. Check the Orders tab afterwards
with expected_autods_lines.py - do not assume.

Choosing what to re-stage MATTERS
---------------------------------
Pass --product and name only the products whose lines are missing. Never
re-stage a line AutoDS has already Ordered: on #1273 the two legging singles
were bought and are in transit, and zeroing them could leave the order asking
to buy them again. That is why this tool takes an explicit product list rather
than re-staging everything it finds.

Money is driven back to the balance the order started with, by the same solver
the watcher uses, and nothing is committed unless it balances.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W

ORDER_Q = """
query($q: String!) {
  orders(first: 1, query: $q) {
    nodes {
      id name tags
      displayFinancialStatus displayFulfillmentStatus
      netPaymentSet       { shopMoney { amount } }
      totalOutstandingSet { shopMoney { amount } }
      lineItems(first: 50) {
        nodes { id sku title quantity currentQuantity
                variant { id }
                product { id }
                originalUnitPriceSet { shopMoney { amount } }
                discountedTotalSet   { shopMoney { amount } } }
      }
    }
  }
}
"""


def restage(name, product_ids, send):
    o = W.gql(ORDER_Q, {"q": "name:%s" % name})["orders"]["nodes"][0]
    before = round(float(o["totalOutstandingSet"]["shopMoney"]["amount"]), 2)
    print("%s  paid $%s  outstanding $%.2f  (%s / %s)"
          % (o["name"], o["netPaymentSet"]["shopMoney"]["amount"], before,
             o["displayFinancialStatus"], o["displayFulfillmentStatus"]))

    targets = []
    for ln in o["lineItems"]["nodes"]:
        pid = (ln.get("product") or {}).get("id", "").rsplit("/", 1)[-1]
        if pid in product_ids and (ln["currentQuantity"] or 0) > 0:
            targets.append(ln)
    if not targets:
        print("   no live lines on this order for %s" % ", ".join(sorted(product_ids)))
        return False
    for ln in targets:
        print("   re-staging %-22s qty %s  at $%s"
              % (ln["sku"], ln["currentQuantity"],
                 ln["originalUnitPriceSet"]["shopMoney"]["amount"]))

    if not send:
        print("   dry run - pass --send to do it")
        return True

    d = W.gql(W.BEGIN, {"id": o["id"]})["orderEditBegin"]
    if d["userErrors"]:
        print("   BEGIN FAILED %s" % json.dumps(d["userErrors"])[:200]); return False
    calc = d["calculatedOrder"]
    calc_id = calc["id"]
    baseline = round(float(calc["totalOutstandingSet"]["shopMoney"]["amount"]), 2)

    want = {int(str(ln["variant"]["id"]).rsplit("/", 1)[-1]) for ln in targets}
    skus = {(ln["sku"] or "") for ln in targets}
    zeroed = 0
    for cl in calc["lineItems"]["nodes"]:
        v = cl.get("variant")
        vid = int(str(v["id"]).rsplit("/", 1)[-1]) if v else 0
        if vid in want and (cl["sku"] or "") in skus and cl["editableQuantity"] > 0:
            r = W.gql(W.SET_QTY, {"id": calc_id, "lineItemId": cl["id"], "quantity": 0})
            e = r["orderEditSetQuantity"]["userErrors"]
            if e:
                print("   SET_QTY FAILED %s" % json.dumps(e)[:200]); return False
            zeroed += 1
    if zeroed != len(targets):
        print("   zeroed %d of %d - stopping rather than half-editing"
              % (zeroed, len(targets)))
        return False

    units = []
    for ln in targets:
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

    owed_now = round(float(units[-1][3]["totalOutstandingSet"]["shopMoney"]["amount"]), 2) - baseline
    owed = W.balance_lines(calc_id, [(u[0], u[1], u[2]) for u in units], baseline,
                           lambda m: print("   " + m.strip()), owed_now)
    if owed is None:
        return False
    print("   staged outstanding: $%.2f" % owed)
    if abs(owed) >= 0.005:
        print("   NOT BALANCED - refusing to commit, nothing changed")
        return False

    note = ("Supplier line re-staged so the dropshipper imports it; the basket "
            "and the customer total are unchanged.")
    r = W.gql(W.COMMIT, {"id": calc_id, "note": note})
    e = r["orderEditCommit"]["userErrors"]
    if e:
        print("   COMMIT FAILED %s" % json.dumps(e)[:200]); return False
    print("   COMMITTED - the order now carries a NEW line item for it")
    return True


def main():
    names = [a for a in sys.argv[1:] if a.startswith("#")]
    send = "--send" in sys.argv
    pids = set()
    if "--product" in sys.argv:
        pids = set(sys.argv[sys.argv.index("--product") + 1].split(","))
    if not names or not pids:
        print(__doc__)
        return 1
    ok = True
    for n in names:
        ok &= restage(n, pids, send)
        print("")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
