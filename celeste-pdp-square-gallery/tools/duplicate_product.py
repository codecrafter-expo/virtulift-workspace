# -*- coding: utf-8 -*-
"""Duplicate the everyday legging, rename it, and put it on the square-hero template.

    python tools/duplicate_product.py            # dry run
    python tools/duplicate_product.py --write

Created as DRAFT on purpose: a draft product is not reachable from the storefront, so
nothing becomes shopper-visible without a separate, deliberate step. The two existing
template-carrier copies on this shop (the Packs page and the Mix & Match bundle) are
UNLISTED - reachable by direct URL, kept out of search and the sitemap - which is what
this one would be switched to once the owner says so:

    python tools/duplicate_product.py --set-status UNLISTED --id <new id> --write
"""
import argparse, sys, time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

SOURCE_HANDLE = "ultrasculpt-everyday-legging-b2g1f-49-95"
NEW_TITLE = "UltraSculpt High-Waisted Tummy Control Leggings"
SUFFIX = "square-hero"

FIND = """query($q:String!){ products(first:2, query:$q){ nodes{
  id title handle status templateSuffix
  variantsCount{ count } mediaCount{ count } } } }"""
DUP = """mutation($id:ID!,$t:String!,$s:ProductStatus,$img:Boolean,$sync:Boolean){
  productDuplicate(productId:$id, newTitle:$t, newStatus:$s, includeImages:$img, synchronous:$sync){
    newProduct{ id title handle status templateSuffix }
    userErrors{ field message } } }"""
STATE = """query($id:ID!){ product(id:$id){ id title handle status templateSuffix
  variantsCount{ count } mediaCount{ count } onlineStoreUrl
  metafields(first:60){ nodes{ namespace key } } } }"""
UPDATE = """mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
  product{ id title handle status templateSuffix } userErrors{ field message } } }"""


def src():
    n = gql(FIND, {"q": "handle:%s" % SOURCE_HANDLE})["products"]["nodes"]
    if not n:
        raise SystemExit("source product not found: %s" % SOURCE_HANDLE)
    return n[0]


def show(p, label):
    print("%s %s" % (label, p["id"].split("/")[-1]))
    print("   title    = %s" % p["title"])
    print("   handle   = %s" % p["handle"])
    print("   status   = %s" % p["status"])
    print("   template = %r" % p["templateSuffix"])
    if "variantsCount" in p:
        print("   variants = %s   media = %s" % (p["variantsCount"]["count"], p["mediaCount"]["count"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--set-status", choices=["DRAFT", "UNLISTED", "ACTIVE"],
                    help="change an existing duplicate's status instead of creating one")
    ap.add_argument("--id", help="product id, with --set-status")
    a = ap.parse_args()

    if a.set_status:
        if not a.id:
            raise SystemExit("--set-status needs --id")
        gid = "gid://shopify/Product/%s" % a.id
        cur = gql(STATE, {"id": gid})["product"]
        if not cur:
            raise SystemExit("product %s not found" % a.id)
        show(cur, "current:")
        print("\n-> status %s to %s" % (cur["status"], a.set_status))
        if a.set_status == "ACTIVE":
            raise SystemExit("REFUSED: ACTIVE puts it in storefront search and the sitemap. "
                             "UNLISTED is the house pattern for a template carrier.")
        if not a.write:
            print("DRY RUN. add --write"); return
        r = gql(UPDATE, {"p": {"id": gid, "status": a.set_status}})["productUpdate"]
        if r["userErrors"]:
            raise SystemExit(r["userErrors"])
        show(r["product"], "now:")
        return

    s = src()
    show(s, "source:")
    dup = gql(FIND, {"q": 'title:"%s"' % NEW_TITLE})["products"]["nodes"]
    if dup:
        # productDuplicate(synchronous:false) returns newProduct:null, so a run that looked
        # like it failed has in fact created the copy. Finish it instead of making a second.
        print("\nA product with that title already exists:")
        show(dup[0], "existing:")
        if dup[0]["templateSuffix"] == SUFFIX:
            print("\nnothing to do: it is already on %r." % SUFFIX)
            return
        print("\n-> set its template to %r" % SUFFIX)
        if not a.write:
            print("DRY RUN. add --write"); return
        u = gql(UPDATE, {"p": {"id": dup[0]["id"], "templateSuffix": SUFFIX}})["productUpdate"]
        if u["userErrors"]:
            raise SystemExit("productUpdate: %s" % u["userErrors"])
        show(gql(STATE, {"id": dup[0]["id"]})["product"], "now:")
        return

    print("\n-> duplicate as DRAFT, title %r, template %r" % (NEW_TITLE, SUFFIX))
    if not a.write:
        print("DRY RUN. add --write"); return

    r = gql(DUP, {"id": s["id"], "t": NEW_TITLE, "s": "DRAFT", "img": True, "sync": False})
    r = r["productDuplicate"]
    if r["userErrors"]:
        raise SystemExit("productDuplicate: %s" % r["userErrors"])
    # synchronous:false -> newProduct is null; the copy shows up by title a moment later
    gid = (r["newProduct"] or {}).get("id")
    for _ in range(30):
        if gid:
            break
        found = gql(FIND, {"q": 'title:"%s"' % NEW_TITLE})["products"]["nodes"]
        if found:
            gid = found[0]["id"]
            break
        time.sleep(3)
    if not gid:
        raise SystemExit("duplicate was accepted but has not appeared yet; re-run to finish it")
    print("created %s (async; waiting for variants and media to land)" % gid.split("/")[-1])

    want_v, want_m = s["variantsCount"]["count"], s["mediaCount"]["count"]
    last = None
    for _ in range(90):
        p = gql(STATE, {"id": gid})["product"]
        got = (p["variantsCount"]["count"], p["mediaCount"]["count"])
        if got != last:
            print("   variants %s/%s   media %s/%s" % (got[0], want_v, got[1], want_m))
            last = got
        if got[0] >= want_v and got[1] >= want_m:
            break
        time.sleep(5)

    u = gql(UPDATE, {"p": {"id": gid, "templateSuffix": SUFFIX}})["productUpdate"]
    if u["userErrors"]:
        raise SystemExit("productUpdate: %s" % u["userErrors"])

    p = gql(STATE, {"id": gid})["product"]
    print()
    show(p, "new product:")
    print("   metafields copied = %d" % len(p["metafields"]["nodes"]))
    print("   onlineStoreUrl    = %s" % p["onlineStoreUrl"])


if __name__ == "__main__":
    main()
