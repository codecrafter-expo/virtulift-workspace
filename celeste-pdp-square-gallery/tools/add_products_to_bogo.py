# -*- coding: utf-8 -*-
"""Put the square-hero products into the live Buy 1, Get 1 Free discount.

    python tools/add_products_to_bogo.py            # shows the change, writes nothing
    python tools/add_products_to_bogo.py --write

The free pair on the live legging comes from discount 1470042931251, "UltraSculpt Pocket
Legging - Buy 1, Get 1 Free" - a native DiscountAutomaticBxgy that names its products ONE
AT A TIME in both its buys and its gets list. A duplicated product therefore inherits the
PDP, the promo bar and the "$49.95 for two" button and none of the offer: two pairs bill
$99.90 while every surface promises $49.95. That is what this fixes, with the owner's
word, 2026-10-20, before ads run to the V3 page.

Only ever ADDS. `productsToAdd` leaves the two products already on the discount alone;
there is no path through this script that removes one, changes the quantities, the 100%
effect, the combines-with flags or the schedule. It also refuses to run unless the
discount still looks like the one described above, so a renamed or restructured discount
stops it rather than being edited blind.
"""
import argparse, json, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

DISCOUNT = "gid://shopify/DiscountAutomaticNode/1470042931251"
ADD = ["8021324103731", "8021462777907", "8021469331507"]   # V1, V2, V3

READ = """query($id:ID!){
  discountNode(id:$id){
    discount{
      ... on DiscountAutomaticBxgy{
        title
        status
        customerBuys{
          value{ ... on DiscountQuantity{ quantity } }
          items{ ... on DiscountProducts{ products(first:50){ nodes{ id title } } } }
        }
        customerGets{
          value{
            ... on DiscountOnQuantity{
              quantity{ quantity }
              effect{ ... on DiscountPercentage{ percentage } }
            }
          }
          items{ ... on DiscountProducts{ products(first:50){ nodes{ id title } } } }
        }
      }
    }
  }
}"""

UPDATE = """mutation($id:ID!,$d:DiscountAutomaticBxgyInput!){
  discountAutomaticBxgyUpdate(id:$id, automaticBxgyDiscount:$d){
    userErrors{ code field message } } }"""


def read():
    d = gql(READ, {"id": DISCOUNT})["discountNode"]["discount"]
    buys = [p["id"] for p in d["customerBuys"]["items"]["products"]["nodes"]]
    gets = [p["id"] for p in d["customerGets"]["items"]["products"]["nodes"]]
    return d, buys, gets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    d, buys, gets = read()
    print("discount: %r  [%s]" % (d["title"], d["status"]))
    print("  buy %s  ->  get %s at %d%% off"
          % (d["customerBuys"]["value"]["quantity"],
             d["customerGets"]["value"]["quantity"]["quantity"],
             round(d["customerGets"]["value"]["effect"]["percentage"] * 100)))

    # refuse anything that is not the offer this script was written for
    if d["status"] != "ACTIVE":
        raise SystemExit("REFUSED: discount is %s, not ACTIVE" % d["status"])
    if d["customerBuys"]["value"]["quantity"] != "1":
        raise SystemExit("REFUSED: buy quantity is not 1")
    if d["customerGets"]["value"]["quantity"]["quantity"] != "1":
        raise SystemExit("REFUSED: get quantity is not 1")
    if abs(d["customerGets"]["value"]["effect"]["percentage"] - 1.0) > 1e-6:
        raise SystemExit("REFUSED: the effect is not 100% off")

    print("\n  currently on it:")
    for p in d["customerBuys"]["items"]["products"]["nodes"]:
        print("    %s  %s" % (p["id"].split("/")[-1], p["title"][:50]))

    want = ["gid://shopify/Product/%s" % p for p in ADD]
    add_buys = [g for g in want if g not in buys]
    add_gets = [g for g in want if g not in gets]
    print("\n  to add: buys %d, gets %d" % (len(add_buys), len(add_gets)))
    for g in sorted(set(add_buys + add_gets)):
        print("    + %s" % g.split("/")[-1])
    if not add_buys and not add_gets:
        print("\n  every product is already on the discount. nothing to do.")
        return

    if not a.write:
        print("\nDRY RUN. the discount is unchanged. re-run with --write")
        return

    payload = {}
    if add_buys:
        payload["customerBuys"] = {"items": {"products": {"productsToAdd": add_buys}}}
    if add_gets:
        payload["customerGets"] = {"items": {"products": {"productsToAdd": add_gets}}}
    r = gql(UPDATE, {"id": DISCOUNT, "d": payload})["discountAutomaticBxgyUpdate"]
    if r["userErrors"]:
        raise SystemExit("discountAutomaticBxgyUpdate: %s"
                         % json.dumps(r["userErrors"], indent=2))

    d2, buys2, gets2 = read()
    print("\n  after:")
    for p in d2["customerBuys"]["items"]["products"]["nodes"]:
        print("    %s  %s" % (p["id"].split("/")[-1], p["title"][:50]))
    missing = [g for g in want if g not in buys2 or g not in gets2]
    if missing:
        raise SystemExit("WROTE, BUT: still missing %s"
                         % ", ".join(m.split("/")[-1] for m in missing))
    print("\n  all three are on both lists.")


if __name__ == "__main__":
    main()
