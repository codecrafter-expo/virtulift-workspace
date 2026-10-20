# -*- coding: utf-8 -*-
"""Take the build number out of the V3 product's name.

    python tools/rename_v3_product.py            # shows the change, writes nothing
    python tools/rename_v3_product.py --write

"V3.0" is ours, not the shopper's. It was a working name for a third PDP build and it had
no business reaching a cart line, which is where the owner found it - 2026-10-20.

THE HANDLE IS NOT TOUCHED. `productUpdate` only moves a handle when you hand it one, and
this hands it `title` alone - so /products/...-v3-0 keeps serving, the live ads keep
landing, and the theme redirect that points the old legging URL here keeps working. The
read-back below proves it rather than assuming it, because a moved handle would silently
404 every ad in flight.
"""
import argparse, os, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HANDLE = "ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
DROP = " V3.0"

READ = """query($h:String!){ productByIdentifier(identifier:{handle:$h}){
  id title handle status templateSuffix onlineStoreUrl } }"""
UPDATE = """mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
  product{ id title handle } userErrors{ field message } } }"""


def show(p, label):
    print("%s" % label)
    print("    title    : %r" % p["title"])
    print("    handle   : %s" % p["handle"])
    print("    template : %s   status: %s" % (p["templateSuffix"], p["status"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    before = gql(READ, {"h": HANDLE})["productByIdentifier"]
    if not before:
        raise SystemExit("no product at handle %s" % HANDLE)
    show(before, "\nBEFORE")

    want = before["title"].replace(DROP, "").strip()
    if want == before["title"]:
        print("\nnothing to do - %r is not in the title." % DROP)
        return
    print("\n    %r\n -> %r" % (before["title"], want))

    if not a.write:
        print("\nDRY RUN. nothing written. re-run with --write")
        return

    r = gql(UPDATE, {"p": {"id": before["id"], "title": want}})["productUpdate"]
    if r["userErrors"]:
        raise SystemExit("productUpdate: %s" % r["userErrors"])

    after = gql(READ, {"h": HANDLE})["productByIdentifier"]
    if not after:
        raise SystemExit("REGRESSION: nothing serves %s any more - the handle moved." % HANDLE)
    show(after, "\nAFTER")

    ok = True
    if after["handle"] != before["handle"]:
        print("\n    FAIL  the handle moved: %s -> %s" % (before["handle"], after["handle"]))
        ok = False
    if DROP.strip() in after["title"]:
        print("\n    FAIL  the title still carries %r" % DROP.strip())
        ok = False
    if after["templateSuffix"] != before["templateSuffix"]:
        print("\n    FAIL  the template changed")
        ok = False
    print("\n%s  handle unchanged, template unchanged, name clean."
          % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main() or 0)
