# -*- coding: utf-8 -*-
"""What the volume tier would render for every product that has an offer.

Builds the picture from ACTIVE DISCOUNTS, not from collection names or the
`custom.offer_*` copy metafields. Those two disagree on this store - products
carry offer labels for collections with no discount behind them - and the whole
point of the volume tier is that the price on the card is the price in the cart.

Offer families, read off the live discounts 2026-10-07:

  b2g1f          collection buy-2-get-1-free     Function 1468850700339
                 3 charged as 2
  volume-break   collection offer-volume-break   10% at qty2, 20% at qty3
  tc-ladder      collection tc-ladder-leggings-core
                 fixed amounts off the SET: 14.95@2, 29.90@3, 44.85@4, 74.75@6
  2for59 / 2for69  collections offer-2for59-*/offer-2for69-*
                 fixed amount off EACH item at qty2
  pack6          collection ultrasculpt-high-rise-pocket-legging-packs
                 39.85 off the set at qty6

Writes OFFER-INVENTORY.md.
"""
import sys, os, json
from collections import defaultdict

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# collection handle -> (family, [(qty, kind, value)]) ; kind: pct | set | each
OFFERS = {
    "buy-2-get-1-free":                        ("b2g1f",        [(3, "bxgy", 1)]),
    "offer-volume-break":                      ("volume-break", [(2, "pct", 0.10), (3, "pct", 0.20)]),
    "tc-ladder-leggings-core":                 ("tc-ladder",    [(2, "set", 14.95), (3, "set", 29.90),
                                                                 (4, "set", 44.85), (6, "set", 74.75)]),
    "offer-2for59-3495":                       ("2for59",       [(2, "each", 5.45)]),
    "offer-2for59-3995":                       ("2for59",       [(2, "each", 10.45)]),
    "offer-2for69-3995":                       ("2for69",       [(2, "each", 5.45)]),
    "offer-2for69-4495":                       ("2for69",       [(2, "each", 10.45)]),
    "ultrasculpt-high-rise-pocket-legging-packs": ("pack6",     [(6, "set", 39.85)]),
}

COLL = """query($h:String!,$c:String){ collectionByHandle(handle:$h){ id title
  products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
    nodes{ id handle title status templateSuffix
      priceRangeV2{ minVariantPrice{amount} }
      compareAtPriceRange{ minVariantCompareAtPrice{amount} }
      metafield(namespace:"custom", key:"offer_primary_label"){ value } } } } }"""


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


def tier_total(unit_c, qty, kind, value):
    """Cents charged for `qty` units under one rule."""
    if kind == "bxgy":
        return unit_c * (qty - value)
    if kind == "pct":
        return round(unit_c * qty * (1 - value))
    if kind == "set":
        return unit_c * qty - round(value * 100)
    if kind == "each":
        return (unit_c - round(value * 100)) * qty
    raise ValueError(kind)


def main():
    prod_offers = defaultdict(list)   # handle -> [(family, coll)]
    info = {}
    for handle, (family, tiers) in OFFERS.items():
        ms = members(handle)
        print(f"{handle:<45} {len(ms):>4} products")
        for p in ms:
            prod_offers[p["handle"]].append((family, handle))
            info[p["handle"]] = p

    lines = []
    w = lines.append
    w("# What the volume tier would render, per offer\n")
    w("Built from ACTIVE discounts, not from collection names or `custom.offer_*` copy.\n")

    overlaps = {h: v for h, v in prod_offers.items() if len({f for f, _ in v}) > 1}

    for handle, (family, tiers) in OFFERS.items():
        ms = members(handle)
        if not ms:
            continue
        w(f"\n## {family} — collection `{handle}`  ({len(ms)} products)\n")
        rule = " · ".join(f"{q} for " + ({"bxgy": f"{q}-{v} units", "pct": f"-{int(v*100)}%",
                                          "set": f"-${v:.2f} off the set",
                                          "each": f"-${v:.2f} each"}[k]) for q, k, v in tiers)
        w(f"Rule: {rule}\n")
        w("| product | unit | " + " | ".join(f"{q}-pack" for q, _, _ in tiers) + " | per-unit at top tier |")
        w("|---|---|" + "---|" * (len(tiers) + 1))
        shown = 0
        for p in sorted(ms, key=lambda x: x["handle"]):
            if p["status"] != "ACTIVE":
                continue
            unit = round(float(p["priceRangeV2"]["minVariantPrice"]["amount"]) * 100)
            cells = []
            for q, k, v in tiers:
                t = tier_total(unit, q, k, v)
                cells.append(f"${t/100:,.2f}")
            q_top, k_top, v_top = tiers[-1]
            per = tier_total(unit, q_top, k_top, v_top) / q_top
            w(f"| {p['title'][:44]} | ${unit/100:.2f} | " + " | ".join(cells) + f" | ${per/100:.2f} |")
            shown += 1
            if shown >= 12:
                w(f"| _…{len([x for x in ms if x['status']=='ACTIVE']) - shown} more_ | | " +
                  " | " * len(tiers) + " |")
                break
        w("")

    w("\n## Products carrying more than one offer\n")
    if not overlaps:
        w("None.\n")
    else:
        w("These stack or compete — the tier would have to choose one.\n")
        w("| product | offers |")
        w("|---|---|")
        for h, v in sorted(overlaps.items())[:40]:
            w(f"| {info[h]['title'][:48]} | " + ", ".join(f"`{c}`" for _, c in v) + " |")
        w(f"\n{len(overlaps)} products affected.\n")

    out = os.path.join(HERE, "..", "OFFER-INVENTORY.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print(f"\nwrote {out}")
    print(f"products with any offer: {len(prod_offers)}   with >1 family: {len(overlaps)}")


if __name__ == "__main__":
    main()
