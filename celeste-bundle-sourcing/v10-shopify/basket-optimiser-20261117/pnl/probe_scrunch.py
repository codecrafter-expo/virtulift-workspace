import json, os, sys, collections
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($id: ID!, $after: String) {
  product(id: $id) {
    id title handle totalInventory
    variants(first: 100, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes { id title sku price compareAtPrice
              inventoryItem { unitCost { amount } tracked }
              inventoryQuantity }
    }
  }
}
"""

def dump(pid):
    after, vs, title = None, [], None
    while True:
        p = W.gql(Q, {"id": "gid://shopify/Product/%s" % pid, "after": after})["product"]
        if not p:
            print("%s  NOT FOUND" % pid); return
        title = p["title"]
        vs += p["variants"]["nodes"]
        if not p["variants"]["pageInfo"]["hasNextPage"]: break
        after = p["variants"]["pageInfo"]["endCursor"]
    costs = collections.Counter()
    for v in vs:
        c = (v["inventoryItem"].get("unitCost") or {}).get("amount")
        costs[c if c is not None else "NONE"] += 1
    print("%s  %-60s  %d variants" % (pid, title[:60], len(vs)))
    print("     unitCost spread: %s" % dict(costs))
    print("     price spread   : %s" % dict(collections.Counter(v["price"] for v in vs)))

for pid in sys.argv[1:]:
    dump(pid)
