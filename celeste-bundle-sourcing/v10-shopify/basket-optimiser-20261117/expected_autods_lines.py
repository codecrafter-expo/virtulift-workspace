"""Every supplier line a rewritten order SHOULD have produced in AutoDS.

    python -I expected_autods_lines.py            # print them
    python -I expected_autods_lines.py --json     # one line of JSON for the browser

AutoDS names each order line `#<orderNumber>-<shopifyVariantId>`, so the lines
the rewrite added can be looked for exactly rather than eyeballed. Anything in
this list that is missing from the Orders tab, or sitting there Unmonitored
with no ASIN, will not be bought - which looks identical to a quiet day.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($q: String!, $after: String) {
  orders(first: 50, query: $q, after: $after, sortKey: CREATED_AT, reverse: true) {
    pageInfo { hasNextPage endCursor }
    nodes {
      name createdAt
      lineItems(first: 50) {
        nodes { sku quantity currentQuantity
                variant { id }
                product { id } }
      }
    }
  }
}
"""

# The products the rewrite ADDS - the ones AutoDS is meant to buy.
FULFILMENT = {
    "8082323996723": "singles mirror",
    "8063828328499": "2 Pair",
    "8082244010035": "3 Pair",
    "8063827378227": "4 Pair",
    "8063827443763": "6 Pair",
    "8065744306227": "bra 3-pack",
}


def collect():
    after, rows = None, []
    while True:
        r = W.gql(Q, {"q": "tag:%s" % W.DONE_TAG, "after": after})["orders"]
        rows += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        after = r["pageInfo"]["endCursor"]

    want = []
    for o in rows:
        num = o["name"].lstrip("#")
        for ln in o["lineItems"]["nodes"]:
            pid = (ln.get("product") or {}).get("id", "").rsplit("/", 1)[-1]
            if pid not in FULFILMENT:
                continue
            if (ln["currentQuantity"] or 0) <= 0:
                continue
            vid = (ln.get("variant") or {}).get("id", "").rsplit("/", 1)[-1]
            want.append({"order": o["name"], "date": o["createdAt"][:10],
                         "key": "#%s-%s" % (num, vid),
                         "sku": ln["sku"], "qty": ln["currentQuantity"],
                         "product": FULFILMENT[pid]})
    return rows, want


def main():
    rows, want = collect()
    if "--json" in sys.argv:
        print(json.dumps([w["key"] for w in want]))
        return 0
    print("rewritten orders: %d" % len(rows))
    print("supplier lines they should have put in AutoDS: %d" % len(want))
    print("")
    print("%-8s %-11s %-26s %-14s %-3s %s" %
          ("order", "date", "key", "product", "qty", "sku"))
    for w in sorted(want, key=lambda x: x["order"], reverse=True):
        print("%-8s %-11s %-26s %-14s %-3s %s"
              % (w["order"], w["date"], w["key"], w["product"], w["qty"], w["sku"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
