#!/usr/bin/env python3
"""rebrand_titles.py -- replace the word "Halara" in product TITLES with
"Celeste L'Amour". Title-only: descriptions/handles/metafields untouched.
Case-insensitive match on the literal token "Halara"; collapses any double
spaces left behind. Idempotent.

  python rebrand_titles.py --dry-run   # list what would change
  python rebrand_titles.py             # apply
  python rebrand_titles.py --all       # scan ALL products, not just celeste-*
"""
import re
import sys

import halara_common as hc
import upload_shopify_draft as U

LOG = hc.setup_logger("rebrand_titles")

BRAND = "Celeste L'Amour"
# match "Halara" as a whole word, case-insensitive (handles "Halara's" -> "Celeste L'Amour's")
PAT = re.compile(r"\bHalara\b", re.IGNORECASE)

Q = ("query($cur:String,$q:String){products(first:100,after:$cur,query:$q){"
     "pageInfo{hasNextPage endCursor} edges{node{id handle title}}}}")
M = ("mutation($input:ProductInput!){productUpdate(input:$input){"
     "product{id title} userErrors{field message}}}")


def rebrand(title):
    new = PAT.sub(BRAND, title)
    new = re.sub(r"\s{2,}", " ", new).strip()
    return new


def main(argv):
    dry = "--dry-run" in argv
    query = "" if "--all" in argv else "handle:celeste-*"
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    sp = U.Shopify(shop, token, U.API_VERSION)

    items, cur = [], None
    while True:
        d = sp.call(Q, {"cur": cur, "q": query})["products"]
        items += [e["node"] for e in d["edges"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    hits = [p for p in items if PAT.search(p["title"])]
    LOG.info("scanned %d products | %d titles contain 'Halara'", len(items), len(hits))

    changed = 0
    for p in hits:
        new_title = rebrand(p["title"])
        if new_title == p["title"]:
            continue
        print("  %-40s %r -> %r" % (p["handle"][:40], p["title"], new_title))
        if dry:
            continue
        out = sp.call(M, {"input": {"id": p["id"], "title": new_title}})
        ue = out["productUpdate"]["userErrors"]
        if ue:
            LOG.error("%s: %s", p["handle"], ue[:1])
        else:
            changed += 1

    print("\n===== REBRAND TITLES %s =====" % ("(DRY RUN)" if dry else ""))
    print("titles with 'Halara' : %d" % len(hits))
    print("%s : %d" % ("would update" if dry else "updated", len(hits) if dry else changed))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
