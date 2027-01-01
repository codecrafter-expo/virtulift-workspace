# -*- coding: utf-8 -*-
"""Cache Shopify's cost-per-item for every supplier SKU seen on an order file.

    python -I pnl/supplier_costs.py pnl/orders-2026-12-01-2026-12-31.json

A rewritten order's cost is a decision already taken, so it is READ off the
supplier line rather than modelled. The first pass hardcoded a single SKU, which
silently costed the other four at $0.00 and made early December look free.
"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PNL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watch_orders as W

Q = """
query($ids: [ID!]!) {
  nodes(ids: $ids) {
    ... on ProductVariant {
      id sku price
      product { id title }
      inventoryItem { unitCost { amount } }
    }
  }
}
"""
# Supplier-side products: a line from one of these is a purchase, not a sale.
SUPPLIER_PRODUCTS = {
    "8063828328499": "V10 2-Pair pack",
    "8065744306227": "Sports Bras 3-pack (supplier)",
}


def main():
    paths = sys.argv[1:] or [os.path.join(PNL, "orders-2026-12-01-2026-12-31.json")]
    want = {}
    for p in paths:
        for o in json.load(open(p, encoding="utf-8")):
            for ln in o["lineItems"]["nodes"]:
                if not ln.get("variant"):
                    continue
                sku = ln["sku"] or ""
                pid = str((ln.get("product") or {}).get("id", "")).rsplit("/", 1)[-1]
                if sku.startswith("CLX-") or pid in SUPPLIER_PRODUCTS:
                    want[ln["variant"]["id"]] = sku
    print("supplier variants to price: %d" % len(want))
    out = {}
    ids = list(want)
    for i in range(0, len(ids), 50):
        for n in W.gql(Q, {"ids": ids[i:i + 50]})["nodes"]:
            if not n:
                continue
            c = (n["inventoryItem"].get("unitCost") or {}).get("amount")
            vid = n["id"].rsplit("/", 1)[-1]
            out[vid] = {"sku": n["sku"], "price": n["price"],
                        "unitCost": float(c) if c is not None else None,
                        "product": n["product"]["title"]}
            print("   %-26s price %-8s unitCost %-8s %s"
                  % (n["sku"] or vid, n["price"],
                     c if c is not None else "NONE", n["product"]["title"][:36]))
    missing = [v["sku"] or k for k, v in out.items() if v["unitCost"] is None]
    if missing:
        print("")
        print("NO cost-per-item on: %s" % ", ".join(missing))
        print("Those cannot be costed from Shopify and must not be read as $0.00.")
    json.dump(out, open(os.path.join(PNL, "supplier-costs.json"), "w",
                        encoding="utf-8"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
