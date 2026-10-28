"""Drop the " V3.0" suffix from the V3 product title, so the bag stops showing it.

    python rename_v3_title.py           # show the change
    python rename_v3_title.py --write   # apply it
    python rename_v3_title.py --undo    # put the old title back

The bag prints the raw product title - `assign line_name = item.product.title` in
snippets/hl-bag-line.liquid - so no amount of CSS removes "V3.0" from the cart. Only the
product record does. The same title is what the customer sees at checkout and on the
order confirmation.

The HANDLE is deliberately left alone. Ad traffic lands on
/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0 and changing the handle
would break every live ad link; a title change does not touch the URL.

Heads up: the base product 8021324103731 is already titled
"UltraSculpt High-Waisted Tummy Control Leggings", so after this the two share a title.
Shopify allows that - handles stay unique - but they look alike in the admin list.
"""
import json
import os
import pathlib
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

PID = "gid://shopify/Product/8021469331507"
SUFFIX = " V3.0"
ROLLBACK = pathlib.Path(__file__).parent / "docs" / "tablet" / "v3-title-rollback.json"

Q = """query($id: ID!) { product(id: $id) { id title handle status } }"""
M = """mutation($p: ProductUpdateInput!) {
  productUpdate(product: $p) { product { id title handle } userErrors { field message } } }"""


def main():
    write = "--write" in sys.argv
    undo = "--undo" in sys.argv

    p = gql(Q, {"id": PID})["product"]
    print("product : %s" % p["handle"])
    print("status  : %s   (handle is NOT changed by this script)" % p["status"])
    print("title   : %r" % p["title"])

    if undo:
        if not ROLLBACK.exists():
            raise SystemExit("no rollback file at %s" % ROLLBACK)
        old = json.loads(ROLLBACK.read_text(encoding="utf-8"))["previous_title"]
        print("\nrestoring: %r" % old)
        if not write:
            print("NOTHING WAS WRITTEN. Add --write to restore.")
            return
        r = gql(M, {"p": {"id": PID, "title": old}})["productUpdate"]
        if r["userErrors"]:
            raise SystemExit("failed: %s" % r["userErrors"])
        print("restored: %r" % r["product"]["title"])
        return

    if not p["title"].endswith(SUFFIX):
        print("\nnothing to do - the title does not end in %r" % SUFFIX)
        return
    new = p["title"][: -len(SUFFIX)].rstrip()
    print("new     : %r" % new)
    print("\nthis is what the bag, the checkout and the order email will say.")

    if not write:
        print("\nNOTHING WAS WRITTEN. Re-run with --write to apply.")
        return

    ROLLBACK.parent.mkdir(parents=True, exist_ok=True)
    ROLLBACK.write_text(json.dumps(
        {"product_id": PID, "handle": p["handle"],
         "previous_title": p["title"], "new_title": new}, indent=2), encoding="utf-8")

    r = gql(M, {"p": {"id": PID, "title": new}})["productUpdate"]
    if r["userErrors"]:
        raise SystemExit("failed: %s" % r["userErrors"])
    print("\nrenamed : %r" % r["product"]["title"])
    print("handle  : %s  (unchanged)" % r["product"]["handle"])
    print("rollback saved to %s  -  undo with --undo --write" % ROLLBACK.name)


if __name__ == "__main__":
    main()
