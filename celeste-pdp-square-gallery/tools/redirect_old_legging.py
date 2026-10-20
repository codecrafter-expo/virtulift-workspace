# -*- coding: utf-8 -*-
"""Send the old legging URL to the V3 landing page.

    python tools/redirect_old_legging.py            # shows the plan, writes nothing
    python tools/redirect_old_legging.py --write
    python tools/redirect_old_legging.py --remove   # put it back

Live ads point at /products/ultrasculpt-everyday-legging-b2g1f-49-95 and the owner wants
them to land on the V3 page without editing the ads, which would reset their learning.
Asked for 2026-10-20.

WHAT TO WATCH. The old product is ACTIVE, is in five collections including the
best-sellers, and is published to the Online Store, Microsoft Copilot and Meta AI. Shopify
normally only serves a URL redirect when the path would otherwise 404, so a redirect over
a live product may do nothing at all - which is why this script does not trust the write
and fetches the URL afterwards to see what the storefront actually does.

If it DOES take effect it is not only the ads that move: collection tiles, organic search
and every other link to that product follow it to V3 as well. That is what "redirect any
traffic" means, and it is worth being sure of, because the product being redirected away
from is the store's best seller.

--remove deletes the redirect and nothing else.
"""
import argparse, sys, urllib.request

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

OLD = "/products/ultrasculpt-everyday-legging-b2g1f-49-95"
NEW = "/products/ultrasculpt-high-waisted-tummy-control-leggings-v3-0"
UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1 "
      "(compatible; CelesteQAbot/1.0; +https://celestelamour.com/robots.txt)")

FIND = """query($q:String!){ urlRedirects(first:10, query:$q){
  nodes{ id path target } } }"""
CREATE = """mutation($r:UrlRedirectInput!){ urlRedirectCreate(urlRedirect:$r){
  urlRedirect{ id path target } userErrors{ field message } } }"""
DELETE = """mutation($id:ID!){ urlRedirectDelete(id:$id){
  deletedUrlRedirectId userErrors{ field message } } }"""


def existing():
    q = "path:%s" % OLD
    for n in gql(FIND, {"q": q})["urlRedirects"]["nodes"]:
        if n["path"] == OLD:
            return n
    return None


def lands_on(url):
    """Follow the storefront and report the path we end up on."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.geturl()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--remove", action="store_true")
    a = ap.parse_args()

    have = existing()
    print("redirect %s -> %s" % (OLD, NEW))
    print("  already there: %s" % (have["target"] if have else "no"))

    if a.remove:
        if not have:
            print("  nothing to remove.")
            return
        r = gql(DELETE, {"id": have["id"]})["urlRedirectDelete"]
        if r["userErrors"]:
            raise SystemExit("urlRedirectDelete: %s" % r["userErrors"])
        print("  removed.")
        return

    if have and have["target"] == NEW:
        print("  nothing to do.")
    elif not a.write:
        print("\nDRY RUN. nothing created. re-run with --write")
        return
    else:
        if have:
            gql(DELETE, {"id": have["id"]})
        r = gql(CREATE, {"r": {"path": OLD, "target": NEW}})["urlRedirectCreate"]
        if r["userErrors"]:
            raise SystemExit("urlRedirectCreate: %s" % r["userErrors"])
        print("  created: %s -> %s" % (r["urlRedirect"]["path"], r["urlRedirect"]["target"]))

    # the only answer that counts: what does the storefront actually serve?
    print("\n  what the storefront does with it:")
    for suffix in ("", "?utm_source=fb&utm_medium=test"):
        url = "https://celestelamour.com" + OLD + suffix
        status, final = lands_on(url)
        where = "V3" if NEW in final else ("OLD - redirect NOT applied"
                                           if OLD in final else final)
        print("     %-34s %s  ->  %s" % (suffix or "(no query string)", status, where))
        if suffix:
            print("        final url: %s" % final)


if __name__ == "__main__":
    main()
