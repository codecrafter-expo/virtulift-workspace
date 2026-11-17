"""Emit the exact Shopify mutations that record a basket decision on an order.

This builds the payloads; it does not send them. The webhook consumer owns the
transport and credentials.

    python -I write_to_shopify.py sample-order.json gid://shopify/Order/6543210987654

Two calls per order, in this order:

  1. metafieldsSet  - writes the decision to celeste.fulfilment_basket
  2. tagsAdd        - applies the descriptive tags

The metafield definition already exists on the store:

    gid://shopify/MetafieldDefinition/428609372211
    owner ORDER · namespace celeste · key fulfilment_basket · type json
    admin PUBLIC_READ_WRITE · storefront NONE · customerAccount NONE

Tags need no setup. Shopify order tags are free-form strings that exist the moment
they are applied, so there is nothing to create in advance - only a vocabulary to
keep to, which `order_to_basket.tags_for()` enforces.

Neither call changes the order itself: no line, price, discount or fulfilment is
touched. The metafield is admin-only and the customer never sees either.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order_to_basket as O

METAFIELD_SET = """mutation SetBasket($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    metafields { id namespace key type owner { ... on Order { id name } } }
    userErrors { field message code }
  }
}"""

TAGS_ADD = """mutation TagOrder($id: ID!, $tags: [String!]!) {
  tagsAdd(id: $id, tags: $tags) {
    node { ... on Order { id name tags } }
    userErrors { field message }
  }
}"""


def payloads(order, order_gid):
    """Return (metafieldsSet variables, tagsAdd variables) for one order."""
    decision = O.decide(order)
    tags = O.tags_for(decision)
    mf = {"metafields": [{
        "ownerId": order_gid,
        "namespace": "celeste",
        "key": "fulfilment_basket",
        "type": "json",
        "value": json.dumps(decision, separators=(",", ":")),
    }]}
    return decision, mf, {"id": order_gid, "tags": tags}


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    order = json.load(open(sys.argv[1], encoding="utf-8"))
    gid = sys.argv[2]
    decision, mf, tg = payloads(order, gid)

    print("order %s -> %s" % (decision.get("orderName"), gid))
    print("  groups: %d   to buy: $%.2f   saving: $%.2f"
          % (len(decision["groups"]), decision["totalCostUSD"], decision["totalSavingUSD"]))
    print("  tags  : %s" % ", ".join(tg["tags"]))
    print("  metafield payload: %d bytes" % len(mf["metafields"][0]["value"]))
    print("")
    print("--- 1. metafieldsSet ---")
    print(METAFIELD_SET)
    print("variables:")
    print(json.dumps(mf, indent=1)[:1200] + ("\n ... (truncated)" if len(json.dumps(mf)) > 1200 else ""))
    print("")
    print("--- 2. tagsAdd ---")
    print(TAGS_ADD)
    print("variables:")
    print(json.dumps(tg, indent=1))
    print("")
    print("Nothing was sent. Wire these into the orders/create consumer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
