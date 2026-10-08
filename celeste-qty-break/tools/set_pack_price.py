"""Set an exact 6-Pack price by stacking a fixed automatic discount on top of the Buy 2 Get 1.

INCIDENT 2026-10-06 (read first): the Buy 2 Get 1 is now a Shopify FUNCTION, "Buy 2, Get 1 Free (per product)"
(DiscountAutomaticNode/1468850700339, app celeste-checkout-functions, created 08:42Z), and it COMBINES with product
discounts. A hand-set -$139.41 version of this discount (sized to OUTBID the old BXGY, which did not combine) then
STACKED with it: a real UltraSculpt 6-Pack cart came to $60.19 for ~4h (0 orders). Fixed at 12:32Z by resizing to the
top-up this tool computes (-$39.61): stacked = $159.99; if the function ever stops combining, Shopify picks the
larger single discount (the B2G1) and the 6-Pack is $199.60 - it can never undercharge. Never size this to the full gap.
Verify any change with a real cart (audit/price_probe.py, CelesteQAbot UA), not the admin.


The BXGY "Buy 2, Get 1 Free" (1466095829043) already fires twice at six units, which
lands UltraSculpt on $199.60. To hit an exact target this adds ONE fixed-amount
automatic discount, applied once per order, scoped to that product, with a minimum
quantity of 6:

    6 x unit  -  BXGY (2 free)  -  topup  =  target

It must carry combinesWith.productDiscounts: true, or it will not stack with the BXGY
(the old "N-Pack price" ladder discounts have it FALSE, which is why they never could).

This writes a LIVE discount: it changes what real shoppers pay as soon as it exists.
Dry run by default.

Usage:
    python tools/set_pack_price.py                       # dry run, shows the arithmetic
    python tools/set_pack_price.py --write
    python tools/set_pack_price.py --write --off         # deactivate it again
"""
import sys, os, json
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

# Customer-facing: this string renders in the cart and at checkout. No internal notes.
TITLE = "6-Pack Bundle"
BXGY_FREE_PER_3 = 1          # "Buy 2, Get 1 Free"

# 2026-10-06: the 6-Pack price belongs to the pack page ONLY (unlisted copy of UltraSculpt); the original UltraSculpt
# and every other product keep their original pricing (Buy 2 Get 1 alone).
TARGETS = [
    # handle, product gid, target 6-pack price
    ("ultrasculpt-high-rise-pocket-legging-packs",
     "gid://shopify/Product/7999863226419", "159.95"),   # owner 2026-10-06: $159.95 under the store-wide .95 rule
]


def cents(x):
    return int(round(float(x) * 100))


def product_state(handle):
    q = """query($h:String!){ productByHandle(handle:$h){ id title
      variants(first:1){ nodes { price } }
      collections(first:40){ nodes { handle } } } }"""
    p = gql(q, {"h": handle})["productByHandle"]
    return p


def find_existing():
    q = """{ automaticDiscountNodes(first:50){ nodes { id automaticDiscount {
      ... on DiscountAutomaticBasic { title status
        customerGets { items { ... on DiscountProducts { products(first:10){ nodes { id } } } } } } } } } }"""
    out = []
    for n in gql(q, {})["automaticDiscountNodes"]["nodes"]:
        a = n["automaticDiscount"] or {}
        if a.get("title") != TITLE:
            continue
        items = ((a.get("customerGets") or {}).get("items") or {})
        prods = [p["id"] for p in (items.get("products") or {}).get("nodes", [])]
        out.append({"id": n["id"], "status": a.get("status"), "products": prods})
    return out


def main():
    write = "--write" in sys.argv
    off = "--off" in sys.argv

    existing = find_existing()
    mine = [e for e in existing
            if any(t[1] in e["products"] for t in TARGETS)]

    if off:
        if not mine:
            raise SystemExit(f"no {TITLE!r} discount scoped to the target product - nothing to turn off")
        print(f"Will DEACTIVATE {len(mine)} discount(s) titled {TITLE!r}:")
        for e in mine:
            print("   ", e["id"], e["status"])
        if not write:
            print("\n  DRY RUN - nothing sent. Re-run with --write --off.")
            return
        m = """mutation($id:ID!){ discountAutomaticDeactivate(id:$id){
                 automaticDiscountNode { id automaticDiscount { ... on DiscountAutomaticBasic { status } } }
                 userErrors { field message } } }"""
        for e in mine:
            r = gql(m, {"id": e["id"]})["discountAutomaticDeactivate"]
            if r["userErrors"]:
                raise SystemExit(json.dumps(r["userErrors"], indent=1))
            print("  deactivated", e["id"])
        return

    plans = []
    for handle, gid, target in TARGETS:
        p = product_state(handle)
        if p["id"] != gid:
            raise SystemExit(f"handle {handle} resolves to {p['id']}, expected {gid}")
        unit = cents(p["variants"]["nodes"][0]["price"])
        cols = [c["handle"] for c in p["collections"]["nodes"]]
        if "buy-2-get-1-free" not in cols:
            raise SystemExit(f"{handle} is NOT in buy-2-get-1-free; the BXGY half of the "
                             f"maths would not fire. Aborting.")
        if "offer-volume-break" in cols:
            raise SystemExit(f"{handle} is in offer-volume-break AND buy-2-get-1-free - "
                             f"the stacking trap. Aborting.")
        gross = unit * 6
        bxgy = unit * 2 * BXGY_FREE_PER_3           # two free pairs at six units
        after_bxgy = gross - bxgy
        topup = after_bxgy - cents(target)
        plans.append(dict(handle=handle, gid=gid, title=p["title"], unit=unit,
                          gross=gross, bxgy=bxgy, after=after_bxgy,
                          topup=topup, target=cents(target)))

        print(f"{p['title']}  ({handle})")
        print(f"   unit            {unit/100:>9.2f}")
        print(f"   6 x unit        {gross/100:>9.2f}")
        print(f"   BXGY (2 free)  -{bxgy/100:>9.2f}  ->  {after_bxgy/100:.2f}")
        print(f"   this discount  -{topup/100:>9.2f}  ->  {cents(target)/100:.2f}   <- target")
        print(f"   per unit        {cents(target)/6/100:>9.2f}  (was {after_bxgy/6/100:.2f})")
        if topup <= 0:
            raise SystemExit(f"   target {target} is already met or exceeded by the BXGY alone "
                             f"({after_bxgy/100:.2f}). A discount cannot raise a price. Aborting.")

    if existing and not mine:
        print(f"\n  note: {len(existing)} other discount(s) already titled {TITLE!r} "
              f"(different scope) - the shopper would see the same wording twice if both ever fired.")
    if mine:
        print(f"\n  {len(mine)} existing {TITLE!r} discount(s) on this product: "
              + ", ".join(f"{e['id'].split('/')[-1]}={e['status']}" for e in mine)
              + "\n  They will be DEACTIVATED and replaced, so the amount cannot double-apply.")

    if not write:
        print("\n  DRY RUN - nothing sent. Re-run with --write.")
        print("  This creates a LIVE discount: it changes what real shoppers pay immediately.")
        return

    # retire any previous version of this discount on the same product first
    if mine:
        m = """mutation($id:ID!){ discountAutomaticDeactivate(id:$id){ userErrors { message } } }"""
        for e in mine:
            if e["status"] == "ACTIVE":
                gql(m, {"id": e["id"]})
                print("  deactivated previous", e["id"])

    created = []
    for pl in plans:
        d = {
            "title": TITLE,
            "startsAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            # MUST be true for productDiscounts, or this will not stack with the BXGY.
            "combinesWith": {"productDiscounts": True, "orderDiscounts": True, "shippingDiscounts": True},
            "minimumRequirement": {"quantity": {"greaterThanOrEqualToQuantity": "6"}},
            "customerGets": {
                "value": {"discountAmount": {"amount": f"{pl['topup']/100:.2f}",
                                             "appliesOnEachItem": False}},
                "items": {"products": {"productsToAdd": [pl["gid"]]}},
            },
        }
        m = """mutation($d:DiscountAutomaticBasicInput!){
                 discountAutomaticBasicCreate(automaticBasicDiscount:$d){
                   automaticDiscountNode { id automaticDiscount {
                     ... on DiscountAutomaticBasic { title status } } }
                   userErrors { field message } } }"""
        r = gql(m, {"d": d})["discountAutomaticBasicCreate"]
        if r["userErrors"]:
            raise SystemExit("CREATE FAILED: " + json.dumps(r["userErrors"], indent=1))
        node = r["automaticDiscountNode"]
        created.append(node["id"])
        print(f"\n  created {node['id']}  {node['automaticDiscount']['status']}  "
              f"-{pl['topup']/100:.2f} once, min qty 6, scoped to {pl['handle']}")

    # Write the same number onto the product, so the PDP cannot advertise a price the
    # discount no longer grants. One tool sets both, so they cannot drift apart
    # (the bundle offer already lives in several places on this store and has drifted before).
    mf = """
    mutation($m: [MetafieldsSetInput!]!) {
      metafieldsSet(metafields: $m) {
        metafields { key value }
        userErrors { field message }
      }
    }
    """
    inputs = [{"ownerId": pl["gid"], "namespace": "custom", "key": "pack_six_price",
               "type": "number_decimal", "value": "%.2f" % (pl["target"] / 100)} for pl in plans]
    rm = gql(mf, {"m": inputs})["metafieldsSet"]
    if rm["userErrors"]:
        raise SystemExit("METAFIELD FAILED: " + json.dumps(rm["userErrors"], indent=1))
    for m_ in rm["metafields"]:
        print("  metafield custom.%s = %s" % (m_["key"], m_["value"]))
    print()

    print("\n  VERIFY WITH A REAL CART before trusting this - the admin is not evidence.")
    print("  To undo:  python tools/set_pack_price.py --write --off")


if __name__ == "__main__":
    main()
