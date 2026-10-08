"""Swap the UltraSculpt 6-Pack price from a once-per-order discount to one that repeats every six leggings.

The 6-Pack price is the Buy 2 Get 1 function (2 free per 6) plus a $39.61 top-up = $159.99. Native "amount off"
discounts apply once per order and two of them never share a line, so 12 leggings were $359.59 (not 2 x $159.99).
A Buy-X-Get-Y repeats per application: buy 5 UltraSculpt, get 1 UltraSculpt $39.61 off, unlimited uses per order.

    python tools/six_pack_per6.py --write          # retire the old discounts, create the BXGY
    python tools/six_pack_per6.py --write --rollback   # deactivate the BXGY, restore the once-per-order discount
"""
import sys, os, json
from datetime import datetime, timezone
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402
US = "gid://shopify/Product/7990595289139"
OLD6 = "gid://shopify/DiscountAutomaticNode/1468772778035"           # basic, -$39.61 once per order, min 6
TIERS = ["gid://shopify/DiscountAutomaticNode/1468906962995", "gid://shopify/DiscountAutomaticNode/1468906995763"]  # 12/18 tiers (don't stack)
TOPUP = "39.61"
now = lambda: datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
def run(q, v):
    r = gql(q, v); return r
def deactivate(i):
    r = run("mutation($id:ID!){ discountAutomaticDeactivate(id:$id){ automaticDiscountNode { id } userErrors { message } } }", {"id": i})
    print("  deactivated", i.split("/")[-1], r["discountAutomaticDeactivate"]["userErrors"])
def activate(i):
    r = run("mutation($id:ID!){ discountAutomaticActivate(id:$id){ automaticDiscountNode { id } userErrors { message } } }", {"id": i})
    print("  activated", i.split("/")[-1], r["discountAutomaticActivate"]["userErrors"])
def retitle_basic(i, title):
    r = run("""mutation($id:ID!,$d:DiscountAutomaticBasicInput!){ discountAutomaticBasicUpdate(id:$id, automaticBasicDiscount:$d){ userErrors { message } } }""",
            {"id": i, "d": {"title": title}})
    print("  retitled", i.split("/")[-1], "->", title, r["discountAutomaticBasicUpdate"]["userErrors"])
def find_bxgy():
    q = """{ discountNodes(first: 20, query: "title:'6-Pack Bundle'") { nodes { id discount { __typename ... on DiscountAutomaticBxgy { title status } } } } }"""
    return [n["id"] for n in run(q, {})["discountNodes"]["nodes"] if n["discount"].get("__typename") == "DiscountAutomaticBxgy"]
def main():
    if "--write" not in sys.argv:
        print(__doc__); return
    if "--rollback" in sys.argv:
        for i in find_bxgy(): deactivate(i)
        for i in find_bxgy():
            r = run("""mutation($id:ID!,$d:DiscountAutomaticBxgyInput!){ discountAutomaticBxgyUpdate(id:$id, automaticBxgyDiscount:$d){ userErrors { message } } }""",
                    {"id": i, "d": {"title": "6-Pack Bundle (per 6, retired)"}})
        retitle_basic(OLD6, "6-Pack Bundle"); activate(OLD6); return
    for i in TIERS: deactivate(i)
    deactivate(OLD6); retitle_basic(OLD6, "6-Pack Bundle (once per order, retired)")
    d = {"title": "6-Pack Bundle", "startsAt": now(), "usesPerOrderLimit": None,
         "combinesWith": {"productDiscounts": True, "orderDiscounts": True, "shippingDiscounts": True},
         "customerBuys": {"items": {"products": {"productsToAdd": [US]}}, "value": {"quantity": "5"}},
         "customerGets": {"items": {"products": {"productsToAdd": [US]}},
                          "value": {"discountOnQuantity": {"quantity": "1", "effect": {"amount": TOPUP}}}}}
    r = run("""mutation($d:DiscountAutomaticBxgyInput!){ discountAutomaticBxgyCreate(automaticBxgyDiscount:$d){
             automaticDiscountNode { id automaticDiscount { ... on DiscountAutomaticBxgy { title status usesPerOrderLimit } } } userErrors { field message } } }""", {"d": d})
    print(json.dumps(r["discountAutomaticBxgyCreate"], indent=1))
if __name__ == "__main__":
    main()
