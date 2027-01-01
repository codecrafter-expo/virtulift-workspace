# -*- coding: utf-8 -*-
"""New customers acquired per month, for a real CAC.

    python -I pnl/new_customers.py

CAC is ad spend per NEW customer, not per order. A customer's first order decides
the month they were acquired, so this reads EVERY order the store has ever taken,
not just the window - otherwise an August repeat buyer who first bought in June
would be counted as newly acquired.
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
      name createdAt test cancelledAt
      customer { id }
      netPaymentSet { shopMoney { amount } }
    }
  }
}
"""
EST = datetime.timezone(datetime.timedelta(hours=-5))
MONTHS = ["2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]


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
    print("orders ever (live, non-test): %d   first %s   last %s"
          % (len(live), live[0]["createdAt"][:10], live[-1]["createdAt"][:10]))

    first_seen, guests = {}, 0
    for o in live:
        c = (o.get("customer") or {}).get("id")
        t = datetime.datetime.fromisoformat(
            o["createdAt"].replace("Z", "+00:00")).astimezone(EST)
        if not c:
            guests += 1
            continue
        if c not in first_seen or t < first_seen[c]:
            first_seen[c] = t

    acq = collections.Counter(t.strftime("%Y-%m") for t in first_seen.values())
    orders_m = collections.Counter()
    for o in live:
        t = datetime.datetime.fromisoformat(
            o["createdAt"].replace("Z", "+00:00")).astimezone(EST)
        orders_m[t.strftime("%Y-%m")] += 1

    print("orders with no customer attached: %d" % guests)
    print("")
    print("%-9s %8s %8s %10s %s"
          % ("month", "orders", "new", "repeat", "repeat share"))
    print("-" * 52)
    for k in MONTHS:
        o_, n_ = orders_m[k], acq[k]
        print("%-9s %8d %8d %10d %11.1f%%"
              % (k, o_, n_, o_ - n_, (o_ - n_) / o_ * 100 if o_ else 0))
    print("-" * 52)
    to, tn = sum(orders_m[k] for k in MONTHS), sum(acq[k] for k in MONTHS)
    print("%-9s %8d %8d %10d %11.1f%%" % ("TOTAL", to, tn, to - tn,
                                          (to - tn) / to * 100))
    json.dump({"new": dict(acq), "orders": dict(orders_m), "guests": guests},
              open(os.path.join(PNL, "customers.json"), "w", encoding="utf-8"),
              indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
