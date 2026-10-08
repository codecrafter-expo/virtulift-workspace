# -*- coding: utf-8 -*-
"""Audit custom.offer_family against the offer each product is REALLY in.

`custom.offer_family` is what the PDP cross-sell cards, the tab headings and the
Shop the Look cards label a product with:

    b2g1f   -> "Buy 2, Get 1 Free"
    volume  -> "Buy 2, 10% Off | Buy 3, 20% Off"

The discount itself is granted by COLLECTION MEMBERSHIP, so when the two
disagree the card promises something checkout will not honour.

Found 2026-10-07 on Sculpt Twist Crop Tank (`ultrasculpt-twist-tank`), which the
owner reported: offer_family = `volume`, but it is in `buy-2-get-1-free` and in
no volume collection. Cart proof at qty 1/2/3/4 - $19.95 / $39.90 / $39.90 /
$59.85, with Shopify naming "Buy 2, Get 1 Free -$19.95" at 3 and 4, and applying
NOTHING at qty 2. So the card's "Buy 2, 10% Off" is a promise of a discount that
does not exist.

Writes OFFER-FAMILY-AUDIT.md and prints the fix list. Read-only.
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# collection -> the offer_family value a product in it should carry.
# Order matters only for products wrongly placed in two; none are today.
COLL_TO_FAMILY = [
    ("buy-2-get-1-free", "b2g1f"),
    ("offer-volume-break", "volume"),
    ("offer-2for59-3495", "2for59"),
    ("offer-2for59-3995", "2for59"),
    ("offer-2for69-3995", "2for69"),
    ("offer-2for69-4495", "2for69"),
    ("tc-ladder-leggings-core", "tc-ladder"),
]
OFFER_COLLS = [c for c, _ in COLL_TO_FAMILY]

COLL = """query($h:String!,$c:String){ collectionByHandle(handle:$h){
  products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
    nodes{ id handle title status templateSuffix
      metafield(namespace:"custom", key:"offer_family"){ value }
      collections(first:60){ nodes{ handle } } } } } }"""


def members(handle):
    out, cur = [], None
    while True:
        c = gql(COLL, {"h": handle, "c": cur})["collectionByHandle"]
        if not c:
            return []
        p = c["products"]
        out += p["nodes"]
        if not p["pageInfo"]["hasNextPage"]:
            break
        cur = p["pageInfo"]["endCursor"]
    return out


def main():
    seen = {}
    for ch in OFFER_COLLS:
        for p in members(ch):
            seen.setdefault(p["handle"], p)

    want_of = dict(COLL_TO_FAMILY)
    rows, dist, mism = [], Counter(), []
    multi = []

    for h, p in seen.items():
        if p["status"] != "ACTIVE":
            continue
        cols = {c["handle"] for c in p["collections"]["nodes"]}
        in_offers = [c for c in OFFER_COLLS if c in cols]
        if len(in_offers) > 1:
            multi.append((h, in_offers))
        should = want_of[in_offers[0]] if in_offers else None
        have = (p["metafield"] or {}).get("value") if p.get("metafield") else None
        dist[have] += 1
        rows.append((p["title"], h, in_offers, have, should))
        if should and have != should:
            mism.append((p["title"], h, in_offers[0], have, should))

    print("ACTIVE products in an offer collection: %d" % len(rows))
    print("\ncustom.offer_family values present:")
    for v, n in dist.most_common():
        print("   %-12s %4d" % (repr(v), n))

    print("\nMISMATCHED (card promises something else): %d" % len(mism))
    by = defaultdict(list)
    for t, h, coll, have, should in mism:
        by[(have, should)].append((t, h))
    for (have, should), items in sorted(by.items(), key=lambda kv: -len(kv[1])):
        print("\n  offer_family=%r but should be %r  -> %d product(s)"
              % (have, should, len(items)))
        for t, h in items[:20]:
            print("      %-46s %s" % (t[:46], h))
        if len(items) > 20:
            print("      ... and %d more" % (len(items) - 20))

    if multi:
        print("\nIn MORE THAN ONE offer collection: %d" % len(multi))
        for h, cs in multi:
            print("   %-50s %s" % (h, cs))

    lines = []
    w = lines.append
    w("# `custom.offer_family` vs the offer each product is really in\n")
    w("`custom.offer_family` is what the PDP cross-sell cards, their tab headings and")
    w("the Shop the Look cards label a product with. The DISCOUNT comes from collection")
    w("membership. Where the two disagree, the card promises a discount checkout will")
    w("not honour.\n")
    w("| product | handle | offer collection | offer_family says | should be |")
    w("|---|---|---|---|---|")
    for t, h, coll, have, should in sorted(mism):
        w("| %s | `%s` | `%s` | **%s** | `%s` |" % (t[:44], h, coll, have, should))
    w("\n%d mismatched of %d active products with an offer.\n" % (len(mism), len(rows)))
    w("## Proof that the collection is the truth, not the metafield\n")
    w("`ultrasculpt-twist-tank`, added to cart on the live storefront:\n")
    w("| qty | charged | Shopify's discount |")
    w("|---|---|---|")
    w("| 1 | $19.95 | none |")
    w("| 2 | $39.90 | **none** - the card's \"Buy 2, 10% Off\" pays nothing |")
    w("| 3 | $39.90 | `Buy 2, Get 1 Free -$19.95` |")
    w("| 4 | $59.85 | `Buy 2, Get 1 Free -$19.95` |")
    out = os.path.join(HERE, "..", "OFFER-FAMILY-AUDIT.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("\nwrote %s" % os.path.abspath(out))


if __name__ == "__main__":
    main()
