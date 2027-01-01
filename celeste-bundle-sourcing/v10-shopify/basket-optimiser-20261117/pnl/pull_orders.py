"""Pull every order created between two dates, with enough detail to cost it.

    python -I pnl/pull_orders.py 2026-12-11 2026-12-22

Writes pnl/orders-<from>-<to>.json. Reads nothing but Shopify; changes nothing.
"""
import json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($q: String!, $after: String) {
  orders(first: 25, query: $q, after: $after, sortKey: CREATED_AT) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id name createdAt processedAt tags test
      displayFinancialStatus displayFulfillmentStatus cancelledAt
      currentTotalPriceSet   { shopMoney { amount } }
      totalPriceSet          { shopMoney { amount } }
      netPaymentSet          { shopMoney { amount } }
      totalRefundedSet       { shopMoney { amount } }
      totalShippingPriceSet  { shopMoney { amount } }
      currentTotalTaxSet     { shopMoney { amount } }
      currentTotalDiscountsSet { shopMoney { amount } }
      totalOutstandingSet    { shopMoney { amount } }
      transactions(first: 20) {
        kind status
        amountSet { shopMoney { amount } }
        fees { rate flatFee { amount } amount { amount } type }
      }
      discountCodes
      lineItems(first: 100) {
        nodes {
          id name sku title variantTitle quantity currentQuantity
          variant { id }
          product { id title }
          originalUnitPriceSet { shopMoney { amount } }
          discountedUnitPriceSet { shopMoney { amount } }
          discountAllocations { allocatedAmountSet { shopMoney { amount } } }
          customAttributes { key value }
        }
      }
    }
  }
}
"""


def main():
    a, b = sys.argv[1], sys.argv[2]
    q = ("status:any created_at:>=%sT00:00:00-05:00 "
         "created_at:<=%sT23:59:59-05:00" % (a, b))
    after, rows = None, []
    while True:
        r = W.gql(Q, {"q": q, "after": after})["orders"]
        rows += r["nodes"]
        sys.stderr.write("  fetched %d\n" % len(rows))
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "orders-%s-%s.json" % (a, b))
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)
    print("%d orders -> %s" % (len(rows), out))
    for o in rows:
        print("%-7s %s  %-10s %-12s paid $%-9s  %d line(s)%s"
              % (o["name"], o["createdAt"][:10], o["displayFinancialStatus"],
                 o["displayFulfillmentStatus"],
                 o["netPaymentSet"]["shopMoney"]["amount"],
                 len(o["lineItems"]["nodes"]),
                 "  TEST" if o["test"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
