# -*- coding: utf-8 -*-
"""Duplicate the square-hero product as V2.0 / V3.0 and put it on its template.

    python tools/duplicate_v2.py --version 3 --write

Duplicated from the copy that already carries the square photography and the six colours,
not from the original 29-colour product, so the two versions differ in exactly one thing:
how a colour is chosen. That is the whole point of having both.

    python tools/duplicate_v2.py            # dry run
    python tools/duplicate_v2.py --write
"""
import argparse, sys, time
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

SOURCE = 8021324103731          # the unlisted square-hero copy
BASE_TITLE = "UltraSculpt High-Waisted Tummy Control Leggings"
NEVER = {8020789329971, 7988997128243, 7999863226419, 8009188376627}

FIND = """query($q:String!){ products(first:2, query:$q){ nodes{
  id title handle status templateSuffix variantsCount{ count } mediaCount{ count } } } }"""
GET = """query($id:ID!){ product(id:$id){ id title handle status templateSuffix
  variantsCount{ count } mediaCount{ count } onlineStoreUrl
  metafields(first:60){ nodes{ namespace key } } } }"""
DUP = """mutation($id:ID!,$t:String!,$s:ProductStatus,$img:Boolean,$sync:Boolean){
  productDuplicate(productId:$id, newTitle:$t, newStatus:$s, includeImages:$img, synchronous:$sync){
    newProduct{ id } userErrors{ field message } } }"""
UPDATE = """mutation($p:ProductUpdateInput!){ productUpdate(product:$p){
  product{ id title handle status templateSuffix } userErrors{ field message } } }"""


def show(p, label):
    print("%s %s" % (label, p["id"].split("/")[-1]))
    print("   title=%s" % p["title"])
    print("   handle=%s  status=%s  template=%r" % (p["handle"], p["status"], p["templateSuffix"]))
    print("   variants=%s  media=%s" % (p["variantsCount"]["count"], p["mediaCount"]["count"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--version", default="2", choices=["2", "3"])
    a = ap.parse_args()
    global NEW_TITLE, SUFFIX
    NEW_TITLE = "%s V%s.0" % (BASE_TITLE, a.version)
    SUFFIX = "square-hero-v%s" % a.version
    assert SOURCE not in NEVER
    src = gql(GET, {"id": "gid://shopify/Product/%d" % SOURCE})["product"]
    show(src, "source:")

    dup = gql(FIND, {"q": 'title:"%s"' % NEW_TITLE})["products"]["nodes"]
    dup = [d for d in dup if d["title"] == NEW_TITLE]
    if dup:
        d = dup[0]
        show(d, "\nexists:")
        if d["templateSuffix"] == SUFFIX and d["status"] == "UNLISTED":
            print("\nnothing to do.")
            return
        print("\n-> template %r, status UNLISTED" % SUFFIX)
        if not a.write:
            print("DRY RUN. add --write"); return
        r = gql(UPDATE, {"p": {"id": d["id"], "templateSuffix": SUFFIX,
                               "status": "UNLISTED"}})["productUpdate"]
        if r["userErrors"]:
            raise SystemExit(r["userErrors"])
        show(gql(GET, {"id": d["id"]})["product"], "now:")
        return

    print("\n-> duplicate as DRAFT, title %r" % NEW_TITLE)
    if not a.write:
        print("DRY RUN. add --write"); return

    gql(DUP, {"id": src["id"], "t": NEW_TITLE, "s": "DRAFT", "img": True, "sync": False})
    gid = None
    for _ in range(40):
        time.sleep(4)
        found = [n for n in gql(FIND, {"q": 'title:"%s"' % NEW_TITLE})["products"]["nodes"]
                 if n["title"] == NEW_TITLE]
        if found:
            gid = found[0]["id"]
            break
    if not gid:
        raise SystemExit("the copy has not appeared yet; re-run to finish it")
    print("created %s" % gid.split("/")[-1])

    want_v, want_m = src["variantsCount"]["count"], src["mediaCount"]["count"]
    last = None
    for _ in range(90):
        p = gql(GET, {"id": gid})["product"]
        got = (p["variantsCount"]["count"], p["mediaCount"]["count"])
        if got != last:
            print("   variants %s/%s   media %s/%s" % (got[0], want_v, got[1], want_m))
            last = got
        if got[0] >= want_v and got[1] >= want_m:
            break
        time.sleep(5)

    r = gql(UPDATE, {"p": {"id": gid, "templateSuffix": SUFFIX,
                           "status": "UNLISTED"}})["productUpdate"]
    if r["userErrors"]:
        raise SystemExit(r["userErrors"])
    p = gql(GET, {"id": gid})["product"]
    print()
    show(p, "new product:")
    print("   metafields=%d  onlineStoreUrl=%s"
          % (len(p["metafields"]["nodes"]), bool(p["onlineStoreUrl"])))


if __name__ == "__main__":
    main()
