"""The two discounts the V5 pages need, ready to create - and NOT created by default.

    python prep_discounts.py             # print the exact payloads, check for clashes
    python prep_discounts.py --write     # actually create them (changes LIVE pricing)

Without these, both pages lie: `_sb_free` is a label the theme writes on a cart line, not
a price. Buy 1 Get 1 would charge $99.90 instead of $49.95, and Buy 2 Get 2 $199.80
instead of $99.90.

Creating an automatic discount changes what every shopper is charged the moment it exists,
on the live storefront, regardless of which theme is published. That is why this is a
separate script with a gate rather than part of push.py, and why the default run writes
nothing. Read docs/DISCOUNTS.md before passing --write.
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

# Each discount is scoped to ONE product. That is the whole reason the two offers got a
# product each: a discount that cannot see another offer's product cannot misfire on it,
# and neither can collide with the existing B2G1F function or Kaching.
PLAN = [
    {
        "key": "b1g1f",
        "title": "UltraSculpt V5 BOGO - Buy 1 Get 1 Free",
        "product": "gid://shopify/Product/8034695249971",
        "handle": "ultrasculpt-high-waisted-tummy-control-leggings-v5-0-bogo",
        "buy": 1, "get": 1,
        "charges": "$49.95 for two pairs (was $99.90)",
    },
    {
        "key": "b2g2f",
        "title": "UltraSculpt V5 - Buy 2 Get 2 Free",
        "product": "gid://shopify/Product/8034505982003",
        "handle": "ultrasculpt-high-waisted-tummy-control-leggings-v5-0",
        "buy": 2, "get": 2,
        "charges": "$99.90 for four pairs (was $199.80)",
    },
]

# Copied from the live BOGO discount (1470042931251) rather than chosen fresh, so the V5
# pages behave like the page they are replacing:
#   productDiscounts false - nothing else automatic stacks on a half-price offer.
#   orderDiscounts  true  - a code like WELCOME15 still comes off. Without this an order
#                           discount silently does nothing on a multi-buy cart, which is
#                           the trap that made coupons look broken here before.
#   shippingDiscounts true - free-shipping offers are unrelated.
COMBINES = {"orderDiscounts": True, "productDiscounts": False, "shippingDiscounts": True}

# The live Buy-1-Get-1 BXGY. It names its products ONE BY ONE, so a duplicated product
# gets the page's promise and none of its pricing - which is exactly the state both V5
# products are in. Reported on every run so the comparison is in front of you.
LIVE_BOGO = "gid://shopify/DiscountAutomaticNode/1470042931251"

M = """mutation($d:DiscountAutomaticBxgyInput!){
  discountAutomaticBxgyCreate(automaticBxgyDiscount:$d){
    automaticDiscountNode{ id
      automaticDiscount{ ... on DiscountAutomaticBxgy { title status startsAt } } }
    userErrors{ field message code } } }"""

Q_LIVE = """
query($id: ID!) {
  discountNode(id: $id) {
    id
    discount {
      ... on DiscountAutomaticBxgy {
        title
        status
        usesPerOrderLimit
        combinesWith { orderDiscounts productDiscounts shippingDiscounts }
        customerBuys {
          value { ... on DiscountQuantity { quantity } }
          items {
            ... on DiscountProducts { products(first: 50) { nodes { id handle } } }
          }
        }
        customerGets {
          value { ... on DiscountOnQuantity { quantity { quantity } } }
        }
      }
    }
  }
}
"""

Q_EXISTING = """query($after:String){ discountNodes(first:50, after:$after){
  nodes{ id discount{
    __typename
    ... on DiscountAutomaticBxgy { title status }
    ... on DiscountAutomaticApp { title status }
    ... on DiscountAutomaticBasic { title status } } }
  pageInfo{ hasNextPage endCursor } } }"""


def payload(spec):
    items = {"products": {"productsToAdd": [spec["product"]]}}
    return {
        "title": spec["title"],
        "startsAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "customerBuys": {"value": {"quantity": str(spec["buy"])}, "items": items},
        "customerGets": {
            "value": {"discountOnQuantity": {
                "quantity": str(spec["get"]),
                # 1.0 == 100% off, which is what "free" has to be expressed as
                "effect": {"percentage": 1.0}}},
            "items": items,
        },
        "combinesWith": COMBINES,
        # No usesPerOrderLimit: a cart of eight should get four free, not two. Leaving it
        # unset lets the discount apply as many times as the cart supports, which is what
        # the page promises.
    }


def existing_titles():
    """Every automatic discount already on the store, so a second run cannot double up.
    Paginated: a `first: 20` listing has hidden a live discount here before."""
    out, after = [], None
    while True:
        page = gql(Q_EXISTING, {"after": after})["discountNodes"]
        for n in page["nodes"]:
            d = n.get("discount") or {}
            if d.get("__typename", "").startswith("DiscountAutomatic"):
                out.append((n["id"], d.get("title"), d.get("status"), d["__typename"]))
        if not page["pageInfo"]["hasNextPage"]:
            return out
        after = page["pageInfo"]["endCursor"]


def main():
    write = "--write" in sys.argv

    print("checking what automatic discounts already exist ...")
    have = existing_titles()
    print("  %d automatic discount(s) on the store:" % len(have))
    for _id, title, status, kind in have:
        print("    %-10s %-26s %s" % (status, kind.replace("DiscountAutomatic", ""), title))

    clash = [h for h in have if h[1] and any(
        h[1].strip().lower() == s["title"].strip().lower() for s in PLAN)]

    # ---- the live BOGO, and whether it already reaches either V5 product
    print()
    node = gql(Q_LIVE, {"id": LIVE_BOGO}).get("discountNode")
    live_products = set()
    if node and node.get("discount"):
        d = node["discount"]
        items = (d.get("customerBuys") or {}).get("items") or {}
        live_products = {p["id"] for p in (items.get("products") or {}).get("nodes", [])}
        print("live BOGO: %r (%s)" % (d.get("title"), d.get("status")))
        print("  buy %s get %s, combines order=%s product=%s shipping=%s, per-order limit %s"
              % ((d.get("customerBuys") or {}).get("value", {}).get("quantity"),
                 ((d.get("customerGets") or {}).get("value", {}).get("quantity") or {}).get("quantity"),
                 d["combinesWith"]["orderDiscounts"], d["combinesWith"]["productDiscounts"],
                 d["combinesWith"]["shippingDiscounts"], d.get("usesPerOrderLimit")))
        print("  it names %d products one by one:" % len(live_products))
        for p in (items.get("products") or {}).get("nodes", []):
            print("      %s" % p["handle"])
    else:
        print("live BOGO: not found - check the id in LIVE_BOGO")

    for spec in PLAN:
        inside = spec["product"] in live_products
        print("  %-10s %s" % (spec["key"],
              "ALREADY in the live BOGO - creating a second discount would double it"
              if inside else "not in the live BOGO, so it is unpriced today"))
    if any(s["product"] in live_products for s in PLAN):
        raise SystemExit("\nREFUSED: a V5 product is already in the live BOGO discount. "
                         "Adding a second BXGY on the same product is how a shopper ends "
                         "up with more free pairs than the page promised.")
    print("\n  Alternative to creating the b1g1f discount below: add the BOGO product to")
    print("  %s instead. Lower sprawl and identical behaviour," % LIVE_BOGO.split("/")[-1])
    print("  but it means editing a discount that prices five LIVE products, so the")
    print("  isolated discount below is the safer way to stage. See docs/DISCOUNTS.md.")

    for spec in PLAN:
        print("\n" + "=" * 72)
        print("%s  ->  %s" % (spec["title"], spec["charges"]))
        print("  product : %s" % spec["handle"])
        print("  rule    : buy %d, get %d at 100%% off, applied as many times as the cart allows"
              % (spec["buy"], spec["get"]))
        print("  combines: order=%s product=%s shipping=%s"
              % (COMBINES["orderDiscounts"], COMBINES["productDiscounts"],
                 COMBINES["shippingDiscounts"]))
        print("  mutation: discountAutomaticBxgyCreate")
        print("  payload :")
        for line in json.dumps(payload(spec), indent=2).splitlines():
            print("    " + line)

    if clash:
        print("\nREFUSED: a discount with one of these titles already exists:")
        for _id, title, status, _k in clash:
            print("  %s  (%s)" % (title, status))
        print("Rename or remove it first - two BXGY discounts on one product is how a")
        print("shopper ends up with three free pairs.")
        raise SystemExit(1)

    if not write:
        print("\n" + "=" * 72)
        print("NOTHING WAS CREATED. These change live pricing for every shopper the moment")
        print("they exist. Re-run with --write once the owner has said so.")
        return

    for spec in PLAN:
        r = gql(M, {"d": payload(spec)})["discountAutomaticBxgyCreate"]
        if r["userErrors"]:
            raise SystemExit("%s failed: %s" % (spec["key"], r["userErrors"]))
        node = r["automaticDiscountNode"]
        d = node["automaticDiscount"]
        print("created %s  %s  %s" % (node["id"], d["status"], d["title"]))

    print("\nNow check the bag on both pages: the theme labels a line FREE from its own")
    print("_sb_free property, while Shopify decides which line it zeroes. If sb-cart shows")
    print("the label rather than Shopify's final_price, the FREE badge and the $0.00 can")
    print("land on different lines. See docs/DISCOUNTS.md.")


if __name__ == "__main__":
    main()
