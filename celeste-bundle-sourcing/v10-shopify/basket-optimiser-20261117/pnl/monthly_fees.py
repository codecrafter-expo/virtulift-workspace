# -*- coding: utf-8 -*-
"""Net payment, sales tax and ACTUAL processing fees per month.

    python -I pnl/monthly_fees.py

Pulls EVERY order the store has ever taken and bins by store time in code. The
`created_at:` search filter is not trustworthy here: #1072 is a live, partially
refunded 28 Aug order that the filter refuses to return in any August range,
whether or not status:any is set. It was found only by pulling unfiltered. So
August was short an order, $9.93 of revenue and $1.13 of fees.

Fees come from transactions.fees[], never a rate guess - Shopify records the real
rate and flat fee per leg.
"""
import collections, datetime, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($after: String) {
  orders(first: 250, after: $after, sortKey: CREATED_AT, query: "status:any") {
    pageInfo { hasNextPage endCursor }
    nodes {
      name createdAt test cancelledAt closed
      customer { id }
      netPaymentSet       { shopMoney { amount } }
      currentTotalTaxSet  { shopMoney { amount } }
      totalRefundedSet    { shopMoney { amount } }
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
MONTHS = ["2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]


def blank():
    return {"orders": 0, "net": 0.0, "tax": 0.0, "ref": 0.0, "fees": 0.0,
            "nofee": 0, "new": 0, "closed": 0}


def main():
    after, rows = None, []
    while True:
        r = W.gql(Q, {"after": after})["orders"]
        rows += r["nodes"]
        sys.stderr.write("  %d\n" % len(rows))
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]

    live = [o for o in rows if not o["test"] and not o["cancelledAt"]]
    month = lambda o: datetime.datetime.fromisoformat(
        o["createdAt"].replace("Z", "+00:00")).astimezone(EST).strftime("%Y-%m")

    # A customer's FIRST live order is the month they were acquired, judged over
    # the whole history so an August repeat buyer is not counted as new.
    first = {}
    for o in live:
        c = (o.get("customer") or {}).get("id")
        if c and (c not in first or o["createdAt"] < first[c][0]):
            first[c] = (o["createdAt"], month(o))

    agg = collections.defaultdict(blank)
    for o in live:
        g = agg[month(o)]
        g["orders"] += 1
        g["closed"] += 1 if o["closed"] else 0
        g["net"] += float(o["netPaymentSet"]["shopMoney"]["amount"])
        g["tax"] += float(o["currentTotalTaxSet"]["shopMoney"]["amount"])
        g["ref"] += float(o["totalRefundedSet"]["shopMoney"]["amount"])
        seen = False
        for t in o["transactions"]:
            if t["kind"] in ("SALE", "CAPTURE") and t["status"] == "SUCCESS":
                seen = seen or bool(t["fees"])
                for f in t["fees"]:
                    g["fees"] += float(f["amount"]["amount"])
        g["nofee"] += 0 if seen else 1
    for _, mth in first.values():
        agg[mth]["new"] += 1

    print("orders ever (live, non-test): %d of %d pulled" % (len(live), len(rows)))
    print("")
    print("%-9s %7s %6s %10s %8s %9s %9s %7s %s"
          % ("month", "orders", "new", "net paid", "tax", "refunded", "fees",
             "fee %", "no fee record"))
    print("-" * 94)
    for k in MONTHS:
        g = agg[k]
        rev = g["net"] - g["tax"]
        print("%-9s %7d %6d %10.2f %8.2f %9.2f %9.2f %6.2f%% %d of %d"
              % (k, g["orders"], g["new"], g["net"], g["tax"], g["ref"], g["fees"],
                 (g["fees"] / rev * 100) if rev else 0, g["nofee"], g["orders"]))
    print("-" * 94)
    t = blank()
    for k in MONTHS:
        for f in t:
            t[f] += agg[k][f]
    rev = t["net"] - t["tax"]
    print("%-9s %7d %6d %10.2f %8.2f %9.2f %9.2f %6.2f%% %d of %d"
          % ("TOTAL", t["orders"], t["new"], t["net"], t["tax"], t["ref"],
             t["fees"], t["fees"] / rev * 100, t["nofee"], t["orders"]))
    json.dump({k: agg[k] for k in MONTHS},
              open(os.path.join(PNL, "monthly.json"), "w", encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
