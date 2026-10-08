#!/usr/bin/env python3
"""set_product_templates.py -- force product pages onto a template suffix.

Default suffix = buy-2-get-1-free (templates/product.buy-2-get-1-free.json must exist).
SCOPE DEFAULT = celeste-* (the products this pipeline creates) so we never clobber
the store's existing shapewear catalog. Use --all for every product, or --query.

Idempotent. Re-run after imports to catch new products.

  python set_product_templates.py                 # celeste-*  -> buy-2-get-1-free
  python set_product_templates.py --all           # EVERY product (careful)
  python set_product_templates.py --query "handle:celeste-*" --suffix buy-2-get-1-free
  python set_product_templates.py --dry-run
"""
import sys
import json
import urllib.request
import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("set_product_templates")

M = ("mutation($input:ProductInput!){productUpdate(input:$input){"
     "product{id templateSuffix} userErrors{field message}}}")


def _query(argv):
    if "--all" in argv:
        return ""
    if "--query" in argv:
        return argv[argv.index("--query") + 1]
    return "handle:celeste-*"


def main(argv):
    suffix = argv[argv.index("--suffix") + 1] if "--suffix" in argv else "buy-2-get-1-free"
    dry = "--dry-run" in argv
    q = _query(argv)
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    # safety: confirm the product template exists in the live theme
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    themes = json.loads(urllib.request.urlopen(urllib.request.Request(
        base + "/themes.json", headers={"X-Shopify-Access-Token": token}), timeout=60).read())["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    akeys = json.loads(urllib.request.urlopen(urllib.request.Request(
        base + "/themes/%s/assets.json" % main_theme["id"],
        headers={"X-Shopify-Access-Token": token}), timeout=60).read())["assets"]
    tpl = "templates/product.%s.json" % suffix
    if not any(a["key"] == tpl for a in akeys):
        print("ABORT: %s not found in theme '%s'. Create it first." % (tpl, main_theme["name"]))
        return 2

    # paginate products
    prods, cur = [], None
    GQ = ('query($cur:String){products(first:100,after:$cur%s){pageInfo{hasNextPage endCursor}'
          'edges{node{id handle templateSuffix}}}}' % ((',query:"%s"' % q) if q else ""))
    while True:
        d = sp.call(GQ, {"cur": cur})["products"]
        prods += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    todo = [p for p in prods if (p["templateSuffix"] or "") != suffix]
    print("scope=%s | products: %d | already '%s': %d | to set: %d"
          % (q or "ALL", len(prods), suffix, len(prods) - len(todo), len(todo)))
    if dry:
        for p in todo[:50]:
            print("   would set %-46s (%s -> %s)" % (p["handle"][:46], p["templateSuffix"], suffix))
        return 0
    changed = 0
    for p in todo:
        out = sp.call(M, {"input": {"id": p["id"], "templateSuffix": suffix}})
        ue = out["productUpdate"]["userErrors"]
        if ue:
            LOG.error("%s: %s", p["handle"], ue)
        else:
            changed += 1
        if changed and changed % 25 == 0:
            LOG.info("updated %d", changed)
    print("DONE: set %d products to '%s' (template %s)." % (changed, suffix, tpl))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
