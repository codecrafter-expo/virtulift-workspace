# -*- coding: utf-8 -*-
"""Net payment, sales tax and ACTUAL processing fees per month.

    python -I pnl/monthly_fees.py 2026-08-01 2026-12-31

Fees come from transactions.fees[], never a rate guess - Shopify records the real
rate and flat fee per leg. Orders are binned by STORE time (America/New_York).
"""
import collections, datetime, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($q: String!, $after: String) {
  orders(first: 100, query: $q, after: $after, sortKey: CREATED_AT) {
    pageInfo { hasNextPage endCursor }
    nodes {
      name createdAt test cancelledAt
      netPaymentSet        { shopMoney { amount } }
      currentTotalTaxSet   { shopMoney { amount } }
      totalRefundedSet     { shopMoney { amount } }
      transactions(first: 20) {
        kind status
        amountSet { shopMoney { amount } }
        fees { amount { amount } }
      }
    }
  }
}
"""
EST = datetime.timezone(datetime.timedelta(hours=-5))


def main():
    a, b = sys.argv[1], sys.argv[2]
    q = "created_at:>=%sT00:00:00-05:00 created_at:<=%sT23:59:59-05:00" % (a, b)
    after, rows = None, []
    while True:
        r = W.gql(Q, {"q": q, "after": after})["orders"]
        rows += r["nodes"]
        sys.stderr.write("  %d\n" % len(rows))
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]

    agg = collections.defaultdict(lambda: {"orders": 0, "net": 0.0, "tax": 0.0,
                                           "ref": 0.0, "fees": 0.0, "nofee": 0})
    for o in rows:
        if o["cancelledAt"] or o["test"]:
            continue
        t = datetime.datetime.fromisoformat(
            o["createdAt"].replace("Z", "+00:00")).astimezone(EST)
        k = t.strftime("%Y-%m")
        g = agg[k]
        g["orders"] += 1
        g["net"] += float(o["netPaymentSet"]["shopMoney"]["amount"])
        g["tax"] += float(o["currentTotalTaxSet"]["shopMoney"]["amount"])
        g["ref"] += float(o["totalRefundedSet"]["shopMoney"]["amount"])
        seen_fee = False
        for tr in o["transactions"]:
            if tr["kind"] in ("SALE", "CAPTURE") and tr["status"] == "SUCCESS":
                if tr["fees"]:
                    seen_fee = True
                for f in tr["fees"]:
                    g["fees"] += float(f["amount"]["amount"])
        if not seen_fee:
            g["nofee"] += 1

    print("%-9s %7s %11s %8s %10s %10s %8s %s"
          % ("month", "orders", "net paid", "tax", "refunded", "fees", "fee %",
             "orders w/o a fee record"))
    print("-" * 96)
    for k in sorted(agg):
        g = agg[k]
        rev = g["net"] - g["tax"]
        print("%-9s %7d %11.2f %8.2f %10.2f %10.2f %7.2f%% %d of %d"
              % (k, g["orders"], g["net"], g["tax"], g["ref"], g["fees"],
                 (g["fees"] / rev * 100) if rev else 0, g["nofee"], g["orders"]))
    json.dump({k: v for k, v in agg.items()},
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "monthly.json"), "w", encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
