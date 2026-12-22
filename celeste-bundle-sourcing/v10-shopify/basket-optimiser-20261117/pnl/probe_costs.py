"""What does Shopify itself say each variant in the window costs?

    python -I pnl/probe_costs.py

InventoryItem.unitCost is the admin's "Cost per item". If the owner filled it,
it is the authoritative landed cost and beats any reconstruction. Reads only.
"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($ids: [ID!]!) {
  nodes(ids: $ids) {
    ... on ProductVariant {
      id title sku price
      product { id title handle productType vendor status
                metafields(first: 30) { nodes { namespace key value } } }
      inventoryItem { id unitCost { amount } tracked }
    }
  }
}
"""

def main():
    rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                       "orders-2026-12-11-2026-12-22.json"),
                          encoding="utf-8"))
    vids = []
    for o in rows:
        for ln in o["lineItems"]["nodes"]:
            if ln.get("variant"):
                v = ln["variant"]["id"]
                if v not in vids:
                    vids.append(v)
    print("distinct variants in window: %d" % len(vids))
    seen_products = {}
    for i in range(0, len(vids), 50):
        for n in W.gql(Q, {"ids": vids[i:i + 50]})["nodes"]:
            if not n:
                continue
            cost = (n["inventoryItem"].get("unitCost") or {}).get("amount")
            p = n["product"]
            print("%-18s %-26s price %-8s unitCost %-8s  %s"
                  % (n["id"].rsplit("/", 1)[-1], (n["title"] or "")[:26],
                     n["price"], cost if cost is not None else "NONE",
                     p["title"][:40]))
            seen_products.setdefault(p["id"].rsplit("/", 1)[-1], p)
    print("")
    for pid, p in seen_products.items():
        print("=" * 90)
        print("%s  %s" % (pid, p["title"]))
        print("   handle=%s type=%s vendor=%s status=%s"
              % (p["handle"], p["productType"], p["vendor"], p["status"]))
        for m in p["metafields"]["nodes"]:
            print("   mf %s.%s = %s" % (m["namespace"], m["key"], (m["value"] or "")[:160]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
