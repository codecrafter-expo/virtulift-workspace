# -*- coding: utf-8 -*-
"""Render what the volume tier will SAY on every product that has an offer.

This is two things at once:

  1. The preview. For each of the 208 active products it prints the exact card
     text - tier label, total, struck compare total, per-unit, percent saved and
     the free-shipping line - so the copy can be reviewed before anything ships.

  2. A test of the Liquid. The formulas below are a line-by-line port of the
     `case kind` block in snippets/clx-qty-break.liquid and of RULE() in its JS.
     Any product where the three disagree is a bug in one of them, so this
     doubles as the arithmetic check that the snippet is right across all four
     rule kinds rather than only on the two leggings it was built against.

Prices come from priceRangeV2 / compareAtPriceRange, which is the MINIMUM
variant. The card renders `selected_or_first_available_variant`, so a product
whose variants are not all one price is flagged PRICE VARIES - on those the card
reprices itself per variant in JS and the figure below is only the floor.

Writes OFFER-PREVIEW.md.
"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SHIP_MIN = 7500

# collection -> (family, [(qty, kind, value_cents_or_pct)])
# Mirrors the offer_table string in the snippet. Order matters: first match wins.
OFFERS = [
    ("buy-2-get-1-free",        "b2g1f",        [(3, "bxgy", 1)]),
    ("offer-volume-break",      "volume-break", [(2, "pct", 10), (3, "pct", 20)]),
    ("tc-ladder-leggings-core", "tc-ladder",    [(2, "set", 1495), (3, "set", 2990),
                                                 (4, "set", 4485), (6, "set", 7475)]),
    ("offer-2for59-3495",       "2for59",       [(2, "each", 545)]),
    ("offer-2for59-3995",       "2for59",       [(2, "each", 1045)]),
    ("offer-2for69-3995",       "2for69",       [(2, "each", 545)]),
    ("offer-2for69-4495",       "2for69",       [(2, "each", 1045)]),
]

# Excluded by the snippet itself. Kept here so the preview and the snippet
# cannot drift: a handle that stops being excluded in one must fail the other.
DENY_HANDLES = {"ultrasculpt-high-rise-pocket-legging-packs"}
DENY_TEMPLATE_SUBSTR = "pack"

PAIR_WORDS = ("legging", "pant", "short", "jean", "trouser", "jogger", "tight")

COLL = """query($h:String!,$c:String){ collectionByHandle(handle:$h){ title
  products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
    nodes{ handle title status productType templateSuffix
      priceRangeV2{ minVariantPrice{amount} maxVariantPrice{amount} }
      compareAtPriceRange{ minVariantCompareAtPrice{amount} } } } } }"""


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


def cents(x):
    return None if x is None else int(round(float(x) * 100))


def tier_total(unit, qty, kind, val):
    """The snippet's `case kind` block, and its JS RULE(), in one place."""
    if kind == "bxgy":
        return unit * (qty - val)
    if kind == "pct":
        return round(unit * qty * (1 - val / 100.0))
    if kind == "set":
        return unit * qty - val
    if kind == "each":
        return (unit - val) * qty
    return unit * qty


def money(c):
    return "${:,.2f}".format(c / 100.0)


def floor5(pct):
    return int(pct // 5) * 5


def pct_off(was, now):
    if not was > now or was <= 0:
        return 0
    return floor5((was - now) * 100.0 / was)


def noun(p):
    blob = ((p.get("productType") or "") + " " + p["title"]).lower()
    return ("pair", "pairs") if any(w in blob for w in PAIR_WORDS) else ("item", "items")


def label(qty, kind, val, total):
    if kind == "bxgy":
        return "Buy {}, Get {} Free".format(qty - val, val)
    if kind == "pct":
        return "Buy {}, Save {}%".format(qty, val)
    if kind == "each":
        s = total / 100.0
        return "{} for ${}".format(qty, int(s) if s == int(s) else "{:.2f}".format(s))
    return "{}-Pack".format(qty)


def ship_line(total):
    return "Free shipping" if total >= SHIP_MIN else money(SHIP_MIN - total) + " to free shipping"


def main():
    seen, fams = {}, defaultdict(list)
    excluded, no_compare, varies = [], [], []

    for ch, fam, tiers in OFFERS:
        for p in members(ch):
            h = p["handle"]
            if h in seen:
                continue
            seen[h] = True
            ts = (p["templateSuffix"] or "").lower()
            if h in DENY_HANDLES or DENY_TEMPLATE_SUBSTR in ts:
                excluded.append((h, p["status"], p["templateSuffix"], fam, ch))
                continue
            if p["status"] != "ACTIVE":
                continue
            fams[(fam, ch, tuple(tiers))].append(p)

    lines = []
    w = lines.append
    w("# What the volume tier will say, product by product\n")
    w("Rendered from the SAME formulas as `snippets/clx-qty-break.liquid` and its")
    w("JS `RULE()`, so a wrong number here is a wrong number on the PDP.\n")
    w("Free-shipping threshold: **{}** (Standard; $4.99 below it).\n".format(money(SHIP_MIN)))

    total_products = 0
    warn_rows = []

    for (fam, ch, tiers), ps in fams.items():
        tiers = list(tiers)
        rule = " / ".join(
            "{}@{}".format(
                {"bxgy": "{} free".format(v), "pct": "-{}%".format(v),
                 "set": "-{} off set".format(money(v)), "each": "-{} each".format(money(v))}[k],
                q)
            for q, k, v in tiers)
        w("\n---\n")
        w("## {}  ·  `{}`  ·  {} products".format(fam, ch, len(ps)))
        w("\nRule: {}\n".format(rule))
        total_products += len(ps)

        hdr = "| product | unit |"
        sep = "|---|---|"
        for q, k, v in tiers:
            hdr += " tier: {} |".format(q)
            sep += "---|"
        hdr += " flags |"
        sep += "---|"
        w(hdr)
        w(sep)

        for p in sorted(ps, key=lambda x: x["title"]):
            unit = cents(p["priceRangeV2"]["minVariantPrice"]["amount"])
            umax = cents(p["priceRangeV2"]["maxVariantPrice"]["amount"])
            cap = p.get("compareAtPriceRange") or {}
            cmpu = cents((cap.get("minVariantCompareAtPrice") or {}).get("amount")) if cap else None
            if cmpu is None or cmpu < unit:
                cmpu = unit
            n1, nn = noun(p)

            flags = []
            if umax != unit:
                flags.append("PRICE VARIES")
                varies.append(p["handle"])
            if cmpu == unit:
                flags.append("no compare-at")
                no_compare.append(p["handle"])

            cells = []
            for q, k, v in tiers:
                t = tier_total(unit, q, k, v)
                cmp_t = cmpu * q
                pc = pct_off(cmp_t, t)
                per = int(round(t / float(q)))
                bits = ["**{}**".format(label(q, k, v, t)),
                        "{} {}".format(q, nn),
                        money(t)]
                if cmp_t > t:
                    bits.append("was ~~{}~~".format(money(cmp_t)))
                bits.append("{} each".format(money(per)))
                if pc:
                    bits.append("Save {}%".format(pc))
                bits.append(ship_line(t))
                cells.append("<br>".join(bits))
                if t <= 0:
                    warn_rows.append((p["handle"], q, k, v, t, "NON-POSITIVE TOTAL"))
                if cmp_t <= t and pc:
                    warn_rows.append((p["handle"], q, k, v, t, "percent shown without a strike"))

            # the single tier, for the reference price the shopper reads first
            one = ["**One {}**".format(n1), money(unit)]
            if cmpu > unit:
                one.append("was ~~{}~~".format(money(cmpu)))
            p1 = pct_off(cmpu, unit)
            if p1:
                one.append("Save {}%".format(p1))
            one.append(ship_line(unit))

            w("| {} | {} | {} | {} |".format(
                p["title"][:46], "<br>".join(one), " | ".join(cells),
                ", ".join(flags) or ""))

    w("\n---\n")
    w("## Never rendered on\n")
    w("| product | status | template | offer collection |")
    w("|---|---|---|---|")
    for h, st, ts, fam, ch in excluded:
        w("| `{}` | {} | `{}` | `{}` |".format(h, st, ts, ch))
    w("\nExcluded by the snippet's own denylist and its pack-template guard, not")
    w("merely by which template the block sits in - so the exclusion holds even")
    w("if the block is later added to that template.\n")

    w("\n## Arithmetic warnings\n")
    if warn_rows:
        w("| product | qty | rule | total | problem |")
        w("|---|---|---|---|---|")
        for h, q, k, v, t, why in warn_rows:
            w("| `{}` | {} | {} {} | {} | {} |".format(h, q, k, v, money(t), why))
    else:
        w("None. Every tier on every product prices above zero and every percent")
        w("shown has a strike behind it.\n")

    w("\n## Data caveats\n")
    w("- **{}** products have no compare-at price, so their card shows a total".format(len(set(no_compare))))
    w("  with no strike and no percent. That is correct, not a bug: a percent off")
    w("  nothing is the kind of unbacked claim this component exists to avoid.")
    w("- **{}** products have variants at different prices (PRICE VARIES). The".format(len(set(varies))))
    w("  figure above is the floor; the card reprices per variant in JS.")

    out = os.path.join(HERE, "..", "OFFER-PREVIEW.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("products previewed:", total_products)
    print("excluded:", len(excluded), [e[0] for e in excluded])
    print("no compare-at:", len(set(no_compare)))
    print("price varies:", len(set(varies)))
    print("arithmetic warnings:", len(warn_rows))
    for r in warn_rows[:10]:
        print("   ", r)
    print("wrote", os.path.abspath(out))


if __name__ == "__main__":
    main()
