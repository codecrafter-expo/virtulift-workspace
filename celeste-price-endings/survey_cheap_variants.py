# -*- coding: utf-8 -*-
"""Read-only: what is actually priced at or below $19.95 on this store?

"Raise everything at or under $19.95 to $29.95" sounds like one rule, but the
set it selects is not all apparel. The same filter catches $0.00 free-gift
products, the $4.95 shipping-protection add-on and the $12.95 belt bag - and
repricing any of those to $29.95 would start charging for things that are not
meant to be sold at all. A $0 gift jumping to $29.95 is the worst case and it is
silent: it only shows up in a customer's cart.

So this lists and classifies first. Nothing is written.

Also checked here, because both bite later:
  * COMPARE-AT. The store's rule is sale prices end .95 and non-sale .99
    ([[celeste-price-endings-rule]]). $29.95 is a SALE ending, so a product with
    no compare-at would break the rule, and one whose compare-at is below $29.95
    would show a "sale" priced above its own was-price.
  * OFFER TIERS. The 2-for-$59/$69 discounts are fixed amounts tied to specific
    list prices, so a product moving INTO or OUT OF one of those price points
    changes what its offer charges.

Writes CHEAP-VARIANTS-SURVEY.md.
"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
THRESHOLD = 1995          # cents, inclusive
TARGET = 2995

# NOTE: `query:"price:<=19.95"` on productVariants is NOT honoured - it comes
# back with the whole catalogue, $49.95 variants included. Measured 2026-10-08:
# 18,868 "matches" out of ~23k variants. So pull everything and filter in Python,
# where the comparison is one we can actually see.
Q = """query($c:String){
  productVariants(first:250, after:$c){
    pageInfo{ hasNextPage endCursor }
    nodes{ id title price compareAtPrice sku
      product{ id handle title status productType vendor
        collections(first:25){ nodes{ handle } } } } } }"""


def cents(x):
    return None if x in (None, "") else int(round(float(x) * 100))


def main():
    allv, cur = [], None
    while True:
        d = gql(Q, {"c": cur})["productVariants"]
        allv += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    rows = [v for v in allv if cents(v["price"]) is not None
            and cents(v["price"]) <= THRESHOLD]
    print("variants in catalogue      : %d" % len(allv))
    print("variants at or below $19.95: %d" % len(rows))

    by_prod = defaultdict(list)
    for v in rows:
        by_prod[v["product"]["handle"]].append(v)

    # classify, so the obviously-not-apparel cases are visible before any write
    GIFTISH = ("free-item-code-eligible",)
    buckets = defaultdict(list)
    for h, vs in by_prod.items():
        p = vs[0]["product"]
        cols = {c["handle"] for c in p["collections"]["nodes"]}
        prices = sorted(cents(v["price"]) for v in vs)
        title = p["title"]
        low = title.lower()
        if prices[0] == 0:
            b = "ZERO"
        elif "protection" in low or "insurance" in low or "shipping" in low:
            b = "ADDON"
        elif "belt bag" in low or "fanny" in low:
            b = "ADDON"
        elif "sample" in low or "swatch" in low or "gift card" in low:
            b = "ADDON"
        elif p["status"] != "ACTIVE":
            b = "NOT_ACTIVE"
        else:
            b = "APPAREL"
        buckets[b].append((h, p, vs, prices, cols))

    order = ["ZERO", "ADDON", "NOT_ACTIVE", "APPAREL"]
    lines = []
    w = lines.append
    w("# Everything priced at or below $19.95\n")
    w("Read-only survey. **Nothing was changed.**\n")
    w("%d variants across %d products.\n" % (len(rows), len(by_prod)))

    for b in order:
        items = buckets.get(b, [])
        if not items:
            continue
        nv = sum(len(vs) for _, _, vs, _, _ in items)
        label = {
            "ZERO": "Priced $0.00 - DO NOT RAISE",
            "ADDON": "Add-ons / non-apparel - almost certainly DO NOT RAISE",
            "NOT_ACTIVE": "Not ACTIVE (draft / archived / unlisted)",
            "APPAREL": "Apparel - the real candidates",
        }[b]
        print("\n%-12s %3d products, %4d variants" % (b, len(items), nv))
        w("\n## %s\n" % label)
        w("%d products, %d variants\n" % (len(items), nv))
        w("| product | status | price range | compare-at | offer collection |")
        w("|---|---|---|---|---|")
        for h, p, vs, prices, cols in sorted(items, key=lambda x: x[1]["title"]):
            cmps = {cents(v["compareAtPrice"]) for v in vs}
            cmps.discard(None)
            cmp_s = ("$%.2f" % (min(cmps) / 100.0)) if cmps else "**none**"
            if len(cmps) > 1:
                cmp_s += "-$%.2f" % (max(cmps) / 100.0)
            pr = ("$%.2f" % (prices[0] / 100.0)) if prices[0] == prices[-1] else \
                 "$%.2f-$%.2f" % (prices[0] / 100.0, prices[-1] / 100.0)
            offer = next((c for c in cols if c.startswith("offer-")
                          or c == "buy-2-get-1-free"), "")
            w("| %s | %s | %s | %s | `%s` |"
              % (p["title"][:44], p["status"], pr, cmp_s, offer))
            if b != "APPAREL":
                print("    %-44s %-9s %s" % (p["title"][:44], p["status"], pr))

    # the two traps, measured on the apparel set only
    apparel = buckets.get("APPAREL", [])
    no_cmp, cmp_low = [], []
    for h, p, vs, prices, cols in apparel:
        cmps = {cents(v["compareAtPrice"]) for v in vs}
        cmps.discard(None)
        if not cmps:
            no_cmp.append(p["title"])
        elif min(cmps) <= TARGET:
            cmp_low.append((p["title"], min(cmps)))

    w("\n## Two things that break if this runs blind\n")
    w("**%d apparel products have NO compare-at price.** The store's rule is sale"
      % len(no_cmp))
    w("prices end `.95` and non-sale prices end `.99`. $29.95 is a sale ending, so")
    w("these would either need a compare-at added or should go to **$29.99** instead.\n")
    for t in sorted(no_cmp)[:30]:
        w("- %s" % t)
    if len(no_cmp) > 30:
        w("- _...and %d more_" % (len(no_cmp) - 30))

    w("\n**%d apparel products have a compare-at at or below $29.95.** Raising the"
      % len(cmp_low))
    w("price would put it above its own was-price, so the PDP would show a strike")
    w("that makes the product look cheaper than it is.\n")
    for t, c in sorted(cmp_low)[:30]:
        w("- %s - compare-at $%.2f" % (t, c / 100.0))

    print("\napparel with NO compare-at      : %d" % len(no_cmp))
    print("apparel with compare-at <= $29.95: %d" % len(cmp_low))

    out = os.path.join(HERE, "CHEAP-VARIANTS-SURVEY.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    print("\nwrote %s" % out)


if __name__ == "__main__":
    main()
