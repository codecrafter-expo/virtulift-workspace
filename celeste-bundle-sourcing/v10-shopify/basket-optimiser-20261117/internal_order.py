"""Turn a customer order into the INTERNAL order that AutoDS should buy from.

    python -I internal_order.py sample-order.json

**This module sends nothing.** It builds the `orderCreate` variables and prints
them. Creating real orders is a separate, deliberate step.

Why an internal order exists
----------------------------
AutoDS buys what is in a connected store's orders, mapping one variant to one
supplier item. The customer's order holds one line per pair from product
8057659490355, so AutoDS can only ever buy singles from it - there is no line
that says "one 4-pack", and no order-level view that could decide to make one.

So the basket is delivered as a second, non-customer-facing Shopify order that
contains the pack lines, carrying the customer's shipping address. AutoDS sees
it, buys the packs, ships to the customer. Middleware copies the tracking back
onto the real order. The customer's order is never edited.

The constraint that shapes everything here
------------------------------------------
Only **28.8%** of baskets are pure-pack. The other **71.2%** contain at least one
Walifrey single, because most colour multisets do not decompose into packs alone.

A single's ASIN is mapped on product 8057659490355 - the CUSTOMER product. That
creates a fork with no safe third option:

  * Leave 8057659490355 mapped, and AutoDS buys singles for the customer's order
    AND packs for the internal one. Every bundle is bought twice.
  * Unmap it, and nothing buys the singles, so 71.2% of orders cannot be filled.

The way out is a **singles mirror product** - and it now EXISTS:
`8082323996723`, *UltraSculpt V10 - Single (supplier mirror)*, ACTIVE, Online
Store only, 21 variants mapped in AutoDS on 2026-11-18. It mirrors the SUPPLIER,
not the customer product, which is why it is 21 variants and not 96: length is
not an option, because every garment ships Full Length whatever the customer
picked.

So this module can plan every basket in the book, not 28.8% of them. Internal
order #1251 (2026-11-19) routed two singles through this mirror and one 2-pack,
and AutoDS resolved all three to the right ASINs for exactly the book's $34.97.
See INTERNAL-ORDER-TEST-1251.md.

A basket it still cannot route comes back `complete: false` with the offending
ASINs named. It never emits a partial order: that would ship the customer some of
what they bought and silently drop the rest.

Unmapping 8057659490355 remains REQUIRED before Automatic orders goes on. It is
not just the double-buy-by-design problem described above - it was observed live.
AutoDS re-read the edited order #1250 and held its rewritten lines at Pending at
the same time as #1251 held identical ones, so the same basket was queued twice
from a single test.
"""
import collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
import order_to_basket as O

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, "PACK-ASIN-TO-VARIANT.json"), encoding="utf-8") as _fh:
    PACK_VARIANT = json.load(_fh)

# ASIN -> Shopify variant on the singles MIRROR product 8082323996723, built
# 2026-11-18. Never point this at 8057659490355: those are the customer's own
# variants, and using them is what causes the double-buy described above.
with open(os.path.join(HERE, "SINGLES-ASIN-TO-VARIANT.json"), encoding="utf-8") as _fh:
    SINGLES_MIRROR = {k: v["variantId"] for k, v in json.load(_fh).items()}

SINGLE_ASINS = {asin for colour in C.SINGLES for asin, _p in C.SINGLES[colour].values()}

ORDER_CREATE = """mutation CreateInternalOrder($order: OrderCreateOrderInput!, $options: OrderCreateOptionsInput) {
  orderCreate(order: $order, options: $options) {
    order { id name tags displayFinancialStatus }
    userErrors { field message }
  }
}"""


def plan(order):
    """Everything needed to create the internal order, or why it cannot be."""
    decision = O.decide(order)

    lines, unroutable = [], []
    for g in decision["groups"]:
        for item in g["buy"]:
            asin, qty = item["asin"], item["qty"]
            if asin in PACK_VARIANT:
                lines.append({"variantId": PACK_VARIANT[asin]["variantId"],
                              "quantity": qty,
                              "_asin": asin,
                              "_sku": PACK_VARIANT[asin]["sku"],
                              "_item": item["item"]})
            elif asin in SINGLES_MIRROR:
                lines.append({"variantId": SINGLES_MIRROR[asin],
                              "quantity": qty, "_asin": asin,
                              "_sku": "mirror", "_item": item["item"]})
            else:
                unroutable.append({"asin": asin, "qty": qty, "item": item["item"],
                                   "reason": "Walifrey single - singles mirror product not built"
                                             if asin in SINGLE_ASINS
                                             else "ASIN not in any mapped product"})

    merged = collections.OrderedDict()
    for ln in lines:
        k = ln["variantId"]
        if k in merged:
            merged[k]["quantity"] += ln["quantity"]
        else:
            merged[k] = dict(ln)

    ship = order.get("shipping_address") or {}
    variables = {
        "order": {
            "lineItems": [{"variantId": v["variantId"], "quantity": v["quantity"]}
                          for v in merged.values()],
            "shippingAddress": {k: ship.get(k) for k in
                                ("firstName", "lastName", "address1", "address2", "city",
                                 "provinceCode", "countryCode", "zip", "phone")
                                if ship.get(k)} or None,
            "email": order.get("email"),
            "tags": ["internal-fulfilment", "exclude-from-reporting",
                     "for-order-%s" % (order.get("name") or "?")],
            "note": "Internal fulfilment order for %s. Not a customer sale - "
                    "exclude from revenue, AOV and conversion." % (order.get("name") or "?"),
            "financialStatus": "PAID",
        },
        # Suppress every customer-facing notification. This order is not a sale.
        "options": {"sendReceipt": False, "sendFulfillmentReceipt": False,
                    "inventoryBehaviour": "BYPASS"},
    }

    return {
        "sourceOrder": decision.get("orderName"),
        "complete": not unroutable,
        "lines": list(merged.values()),
        "unroutable": unroutable,
        "costUSD": decision["totalCostUSD"],
        "savingUSD": decision["totalSavingUSD"],
        "mutation": ORDER_CREATE,
        "variables": variables,
        "customerOrderTags": O.tags_for(decision) + ["internal-order-pending"],
    }


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    order = json.load(open(sys.argv[1], encoding="utf-8"))
    p = plan(order)

    print("source order      : %s" % p["sourceOrder"])
    print("basket cost       : $%.2f   saving $%.2f" % (p["costUSD"], p["savingUSD"]))
    print("internal order     : %s" % ("COMPLETE - every line routable"
                                       if p["complete"] else "INCOMPLETE - see below"))
    print("")
    print("lines to create:")
    for ln in p["lines"]:
        print("   %dx  %-26s %-24s %s" % (ln["quantity"], ln["_item"], ln["_sku"], ln["_asin"]))
    if p["unroutable"]:
        print("")
        print("CANNOT ROUTE (%d):" % len(p["unroutable"]))
        for u in p["unroutable"]:
            print("   %dx  %-26s %-12s %s" % (u["qty"], u["item"], u["asin"], u["reason"]))
        print("")
        print("   This order cannot be fulfilled by an internal order alone.")
        print("   Build the singles mirror product first - see the module docstring.")
    print("")
    print("customer order gets tags: %s" % ", ".join(p["customerOrderTags"]))
    print("")
    print("--- orderCreate variables ---")
    print(json.dumps(p["variables"], indent=1))
    print("")
    print("Nothing was sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
