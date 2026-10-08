"""Create the FALLSALE promo code so it STACKS on top of the pack discounts.

Why this has to be an ORDER-class discount
------------------------------------------
Shopify applies at most ONE product-class discount per line item. On 2026-10-05 the
BXGY "Buy 2, Get 1 Free" was observed attached to all six lines of a 6-pack cart, and a
second product discount worth less than it simply never applied - Shopify kept the
larger one. So a product-class code would COMPETE with "6-Pack Bundle" ($139.41) rather
than stack: 20% of $299.40 is $59.88, it would lose, and the shopper would click
"Apply Code" and see nothing change.

An ORDER-class discount is a different class, so it layers on top of product discounts
provided both sides allow it. In GraphQL the class is implied by customerGets.items:

    items = DiscountProducts    -> PRODUCT   (78 of this store's codes)
    items = AllDiscountItems    -> ORDER     (18 of them, 4 already combine with product)

So: all: true + percentage + combinesWith.productDiscounts: true.

This creates a LIVE, publicly usable discount code. Dry run by default.

Usage:
    python tools/set_promo_code.py                 # dry run, shows projected prices
    python tools/set_promo_code.py --write
    python tools/set_promo_code.py --write --off   # deactivate it again
"""
import sys, os, json
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

CODE = "FALLSALE"
TITLE = "FALLSALE"
PERCENT = 0.20

# what the pack tiers cost BEFORE the code (measured on the live cart 2026-10-05)
TIERS = [
    ("UltraSculpt  single",  4990),
    ("UltraSculpt  3-Pack",  9980),
    ("UltraSculpt  6-Pack", 15999),
    ("Scrunch      single",  3995),
    ("Scrunch      3-Pack",  7990),
    ("Scrunch      6-Pack", 15980),
]


def find():
    q = """
    { codeDiscountNodes(first: 100) { nodes { id codeDiscount {
        ... on DiscountCodeBasic { title status discountClass
          codes(first: 5) { nodes { code } } } } } } }
    """
    out = []
    for n in gql(q, {})["codeDiscountNodes"]["nodes"]:
        c = n["codeDiscount"] or {}
        codes = [x["code"].upper() for x in (c.get("codes") or {}).get("nodes", [])]
        if CODE.upper() in codes:
            out.append({"id": n["id"], "status": c.get("status"), "class": c.get("discountClass")})
    return out


def main():
    write = "--write" in sys.argv
    off = "--off" in sys.argv
    existing = find()

    if off:
        if not existing:
            raise SystemExit(f"no {CODE} code found - nothing to turn off")
        print(f"Will DEACTIVATE {len(existing)} discount(s) carrying code {CODE}:")
        for e in existing:
            print("   ", e["id"], e["status"])
        if not write:
            print("\n  DRY RUN - re-run with --write --off.")
            return
        m = """mutation($id: ID!) { discountCodeDeactivate(id: $id) {
                 userErrors { field message } } }"""
        for e in existing:
            r = gql(m, {"id": e["id"]})["discountCodeDeactivate"]
            if r["userErrors"]:
                raise SystemExit(json.dumps(r["userErrors"], indent=1))
            print("  deactivated", e["id"])
        return

    print(f"{CODE} = {PERCENT:.0%} off, ORDER class, stacking on the pack discounts.")
    print("Projected (verify against a real cart afterwards - this is arithmetic, not evidence):\n")
    print(f"   {'tier':22s} {'before':>9s} {'after':>9s} {'saved':>8s} {'per unit':>9s}")
    for name, cents in TIERS:
        after = round(cents * (1 - PERCENT))
        units = 6 if "6-Pack" in name else (3 if "3-Pack" in name else 1)
        print(f"   {name:22s} {cents/100:>9.2f} {after/100:>9.2f} {(cents-after)/100:>8.2f} "
              f"{after/units/100:>9.2f}")

    if existing:
        print(f"\n  {CODE} already exists: "
              + ", ".join(f"{e['id'].split('/')[-1]}={e['status']}/{e['class']}" for e in existing))
        print("  It will be DEACTIVATED and replaced, so there is only ever one live FALLSALE.")

    if not write:
        print("\n  DRY RUN - nothing sent. Re-run with --write.")
        print(f"  This creates a LIVE, publicly usable {PERCENT:.0%} code.")
        return

    if existing:
        m = """mutation($id: ID!) { discountCodeDeactivate(id: $id) { userErrors { message } } }"""
        for e in existing:
            if e["status"] == "ACTIVE":
                gql(m, {"id": e["id"]})
                print("  deactivated previous", e["id"])

    d = {
        "title": TITLE,
        "code": CODE,
        "startsAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        # productDiscounts MUST be true or it will not layer on the pack discounts.
        "combinesWith": {"productDiscounts": True, "orderDiscounts": False, "shippingDiscounts": True},
        "customerSelection": {"all": True},
        "customerGets": {
            "value": {"percentage": PERCENT},
            # all: true -> AllDiscountItems -> ORDER class. This is the whole point.
            "items": {"all": True},
        },
    }
    m = """
    mutation($d: DiscountCodeBasicInput!) {
      discountCodeBasicCreate(basicCodeDiscount: $d) {
        codeDiscountNode { id codeDiscount { ... on DiscountCodeBasic {
          title status discountClass
          combinesWith { productDiscounts orderDiscounts }
          customerGets { items { __typename } } } } }
        userErrors { field message }
      }
    }
    """
    r = gql(m, {"d": d})["discountCodeBasicCreate"]
    if r["userErrors"]:
        raise SystemExit("CREATE FAILED: " + json.dumps(r["userErrors"], indent=1))
    node = r["codeDiscountNode"]
    print("\n  created", node["id"])
    print("  ", json.dumps(node["codeDiscount"], ensure_ascii=False))
    cls = node["codeDiscount"].get("discountClass")
    if cls != "ORDER":
        print(f"\n  WARNING: class came back {cls}, not ORDER - it will COMPETE with the pack "
              f"discounts instead of stacking. Verify before advertising it.")
    print("\n  VERIFY WITH A REAL CART. To undo:  python tools/set_promo_code.py --write --off")


if __name__ == "__main__":
    main()
