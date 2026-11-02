"""Phase 5 - bundle pricing plan for V6. DRY RUN ONLY.

Shopify, not the storefront, has to charge the offer totals. This works out which
platform mechanism can do that, prints the exact mutations it would run, and refuses to
run them: an automatic discount is live the moment it exists with a start date in the
past, which is a live-surface change and needs the owner's word first.

Run:  python tools/phase5_bundle_pricing.py            (plan + conflict scan)
      python tools/phase5_bundle_pricing.py --unit 109.99
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "build"

V6_PRODUCT_GID = "gid://shopify/Product/8045043548211"

TIERS = [
    {"key": "b1g1f", "title": "UltraSculpt V6 - Buy 1, Get 1 Free", "total": 109.99, "pairs": 2},
    {"key": "b2g2f", "title": "UltraSculpt V6 - Buy 2 + 2 Free Gifts", "total": 159.00, "pairs": 3},
    {"key": "b3g3f", "title": "UltraSculpt V6 - Buy 3 + 3 Free Gifts", "total": 189.00, "pairs": 4},
]


def v6_prices():
    prices, cur = set(), None
    while True:
        d = sapi.gql(
            """query($id: ID!, $after: String){ product(id:$id){
                 variants(first: 100, after: $after){
                   pageInfo{ hasNextPage endCursor } nodes{ price } } } }""",
            {"id": V6_PRODUCT_GID, "after": cur})
        v = d["product"]["variants"]
        prices |= {float(n["price"]) for n in v["nodes"]}
        if not v["pageInfo"]["hasNextPage"]:
            return sorted(prices)
        cur = v["pageInfo"]["endCursor"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unit", type=float, default=None,
                    help="V6 unit price to plan against (default: the live V6 variant price)")
    args = ap.parse_args()

    prices = v6_prices()
    print("V6 variant prices on Shopify:", prices)
    unit = args.unit if args.unit is not None else prices[0]
    print(f"planning against a unit price of ${unit:.2f}\n")

    plan = {"unit_price": unit, "current_v6_prices": prices, "tiers": [], "blockers": []}

    for t in TIERS:
        list_total = round(unit * t["pairs"], 2)
        delta = round(list_total - t["total"], 2)
        row = {
            "key": t["key"], "title": t["title"], "leggings_in_bundle": t["pairs"],
            "offer_total": t["total"], "list_total": list_total,
            "discount_needed": delta,
            "implementable_as_discount": delta >= 0,
        }
        plan["tiers"].append(row)
        verdict = "OK" if delta >= 0 else "IMPOSSIBLE - offer costs MORE than list"
        print(f"  {t['key']:6} {t['pairs']} pairs x ${unit:.2f} = ${list_total:>7.2f} "
              f"-> offer ${t['total']:>6.2f}   discount ${delta:>8.2f}   {verdict}")

    bad = [r for r in plan["tiers"] if not r["implementable_as_discount"]]
    if bad:
        plan["blockers"].append(
            f"At ${unit:.2f} per pair, {len(bad)} of 3 tiers would have to RAISE the price "
            "(" + ", ".join(r["key"] for r in bad) + "). A Shopify discount can only reduce a "
            "total, so these tiers cannot be built at this unit price. The V6 unit price has "
            "to change, and that is the owner's call."
        )
        cheapest = max(t["total"] / t["pairs"] for t in TIERS)
        plan["minimum_workable_unit_price"] = round(cheapest + 0.005, 2)
        print(f"\n  minimum unit price at which all three tiers are discountable: "
              f"${plan['minimum_workable_unit_price']:.2f}")

    # Anything already active that would stack on or outbid these.
    print("\nactive automatic discounts that resolve to V6:")
    conflicts = []
    cur = None
    while True:
        d = sapi.gql(
            """query($a: String){ automaticDiscountNodes(first: 50, after: $a){
                 pageInfo{ hasNextPage endCursor }
                 nodes{ id automaticDiscount{ __typename
                   ... on DiscountAutomaticBasic{ title status combinesWith{ productDiscounts orderDiscounts }
                     customerGets{ items{ __typename
                       ... on DiscountProducts{ products(first: 50){ nodes{ id } } }
                       ... on DiscountCollections{ collections(first: 50){ nodes{ handle } } }
                       ... on AllDiscountItems{ allItems } } } }
                   ... on DiscountAutomaticBxgy{ title status combinesWith{ productDiscounts orderDiscounts }
                     customerGets{ items{ __typename
                       ... on DiscountProducts{ products(first: 50){ nodes{ id } } }
                       ... on DiscountCollections{ collections(first: 50){ nodes{ handle } } }
                       ... on AllDiscountItems{ allItems } } } }
                 } } } }""", {"a": cur})
        n = d["automaticDiscountNodes"]
        for x in n["nodes"]:
            a = x["automaticDiscount"]
            if a.get("status") != "ACTIVE":
                continue
            items = (a.get("customerGets") or {}).get("items") or {}
            if items.get("__typename") == "AllDiscountItems":
                conflicts.append({"id": x["id"], "title": a["title"], "scope": "all items",
                                  "combinesWith": a.get("combinesWith")})
            elif items.get("__typename") == "DiscountProducts":
                if V6_PRODUCT_GID in [p["id"] for p in items["products"]["nodes"]]:
                    conflicts.append({"id": x["id"], "title": a["title"], "scope": "V6 listed",
                                      "combinesWith": a.get("combinesWith")})
        if not n["pageInfo"]["hasNextPage"]:
            break
        cur = n["pageInfo"]["endCursor"]
    plan["active_conflicts"] = conflicts
    for c in conflicts:
        print("  -", c["title"], "|", c["scope"])
    if not conflicts:
        print("  (none - V6 is a duplicate, so the product-by-product B1G1F BXGY does not list it)")

    # The mutations this plan would run, printed but never sent.
    plan["would_run"] = []
    for row, t in zip(plan["tiers"], TIERS):
        if not row["implementable_as_discount"]:
            continue
        plan["would_run"].append({
            "mutation": "discountAutomaticBasicCreate",
            "variables": {
                "automaticBasicDiscount": {
                    "title": t["title"],
                    "startsAt": "<owner-approved start>",
                    "combinesWith": {"orderDiscounts": False, "productDiscounts": False,
                                     "shippingDiscounts": True},
                    "minimumRequirement": {"quantity": {"greaterThanOrEqualToQuantity": str(t["pairs"])}},
                    "customerGets": {
                        "value": {"discountAmount": {"amount": row["discount_needed"],
                                                     "appliesOnEachItem": False}},
                        "items": {"products": {"productsToAdd": [V6_PRODUCT_GID]}},
                    },
                    "customerSelection": {"all": True},
                }
            }
        })

    (OUT / "bundle-pricing-plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print("\nDRY RUN - nothing was created, changed or activated.")
    print("wrote", OUT / "bundle-pricing-plan.json")
    for bl in plan["blockers"]:
        print("\nBLOCKER:", bl)


if __name__ == "__main__":
    main()
