#!/usr/bin/env python3
"""delete_products.py -- delete products matching a query. IRREVERSIBLE.

Safe by default: prints what WOULD be deleted (dry-run). Deletes only with --confirm.
Default scope = status:draft (i.e. "unlisted" products). Narrow further with --query.

  python delete_products.py                          # dry-run: list draft (unlisted) products
  python delete_products.py --query "status:draft handle:celeste-*"
  python delete_products.py --confirm                # ACTUALLY delete the matches
"""
import sys
import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("delete_products")
DEL = ("mutation($input:ProductDeleteInput!){productDelete(input:$input){"
       "deletedProductId userErrors{field message}}}")


def main(argv):
    q = argv[argv.index("--query") + 1] if "--query" in argv else "status:draft"
    confirm = "--confirm" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    prods, cur = [], None
    while True:
        d = sp.call('query($c:String){products(first:200,after:$c,query:"%s"){'
                    'pageInfo{hasNextPage endCursor} edges{node{id handle status}}}}' % q,
                    {"c": cur})["products"]
        prods += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    print("query: %s  ->  %d products matched" % (q, len(prods)))
    for p in prods:
        print("   %-7s %s" % (p["status"], p["handle"]))
    # safety: never silently delete a large/active set
    actives = [p for p in prods if p["status"] == "ACTIVE"]
    if not confirm:
        print("\nDRY RUN — nothing deleted. Re-run with --confirm to delete the %d above." % len(prods))
        if actives:
            print("WARNING: %d of these are ACTIVE (listed) products." % len(actives))
        return 0
    if actives:
        print("\nREFUSING: %d ACTIVE products in scope. Narrow the --query to exclude active "
              "products, or this script won't delete listed items." % len(actives))
        return 2
    deleted = 0
    for p in prods:
        out = sp.call(DEL, {"input": {"id": p["id"]}})
        if out["productDelete"]["deletedProductId"]:
            deleted += 1
            print("   deleted %s" % p["handle"])
        else:
            LOG.error("%s: %s", p["handle"], out["productDelete"]["userErrors"])
    print("\nDONE: deleted %d products." % deleted)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
