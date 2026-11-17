"""Turn a Shopify V10 order into its cheapest supplier basket.

Input is an order as Shopify sends it to an `orders/create` webhook (REST shape).
Output is a decision per bundle: the exact supplier items to buy, the saving, and
whether a human should look at it first.

Nothing here touches Shopify. It reads an order and returns a decision; writing the
metafield and tags is the caller's job (see METHODOLOGY.md).

    python -I order_to_basket.py sample-order.json

Design notes that matter:
  * A bundle is identified by the `_clx_v10_bundle` line property, NOT by the order.
    One order can hold several bundles, or a bundle plus unrelated products.
  * Lines priced at $0.00 are the FREE pairs. They are real garments and must be
    bought. All 2/4/6 are counted.
  * Variants are identified by `variant_id`, never by SKU - V10 SKUs collide across
    16 products in this store.
"""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog as C
import resolve_basket as R

BASE_VARIANT_ID, STEP = 45292178112563, 32768
COLOURS = ["Black", "Hot Fudge", "Volcanic Ash", "Carbon", "Evening Red", "Grass Grey Green"]
LENGTHS = ["7/8 Length", "Full Length"]
SIZES_A = ["XS", "S", "M", "L", "XL", "2XL"]
SIZES_B = [("7/8 Length", "3XL"), ("7/8 Length", "4XL"),
           ("Full Length", "3XL"), ("Full Length", "4XL")]


def variant_map():
    """variant_id -> (colour, length, size), in Shopify's own ordering for this product."""
    combos = []
    for c in COLOURS:
        for ln in LENGTHS:
            for sz in SIZES_A:
                combos.append((c, ln, sz))
    for c in COLOURS:
        for ln, sz in SIZES_B:
            combos.append((c, ln, sz))
    return {BASE_VARIANT_ID + STEP * i: combo for i, combo in enumerate(combos)}


VARIANTS = variant_map()


def _props(line):
    """Webhook sends properties as a list of {name, value}; the Ajax cart as a dict."""
    p = line.get("properties") or []
    if isinstance(p, dict):
        return {str(k): str(v) for k, v in p.items()}
    return {str(e.get("name")): str(e.get("value")) for e in p if isinstance(e, dict)}


def bundles_in(order):
    """Group a order's line items into V10 bundles by _clx_v10_bundle."""
    groups = collections.OrderedDict()
    skipped = []
    for line in order.get("line_items", []):
        pr = _props(line)
        bid = pr.get("_clx_v10_bundle")
        vid = int(line.get("variant_id") or 0)
        if not bid:
            skipped.append({"variant_id": vid, "title": line.get("title"),
                            "reason": "no _clx_v10_bundle property"})
            continue
        if vid not in VARIANTS:
            skipped.append({"variant_id": vid, "title": line.get("title"),
                            "reason": "variant is not part of V10 product 8057659490355"})
            continue
        groups.setdefault(bid, []).append((line, pr, VARIANTS[vid]))
    return groups, skipped


def decide(order):
    groups, skipped = bundles_in(order)
    out = []
    for bid, rows in groups.items():
        colours = [v[0] for _, _, v in rows]
        sizes = sorted(set(v[2] for _, _, v in rows))
        tiers = sorted(set(p.get("_clx_v10_tier") for _, p, _ in rows))
        problems = []
        if len(sizes) != 1:
            problems.append("pairs do not share one size: %s" % ", ".join(sizes))
        if len(tiers) != 1:
            problems.append("pairs do not share one tier: %s" % ", ".join(map(str, tiers)))
        size = sizes[0]
        expected = {"1": 2, "2": 4, "3": 6}.get(tiers[0] if len(tiers) == 1 else "", None)
        if expected and len(rows) != expected:
            problems.append("tier %s expects %d pairs, order has %d" % (tiers[0], expected, len(rows)))
        if problems:
            out.append({"bundleId": bid, "ok": False, "problems": problems,
                        "colours": colours, "size": size})
            continue

        r = R.describe(colours, size)
        ctr = collections.Counter(colours)
        review = []
        if r["fabricMix"]:
            review.append("two fabric blends in one parcel: " + " + ".join(r["fabrics"]))
        if r["onHold"]:
            review.append("AutoDS is holding " + ", ".join(r["onHold"]))
        if r["substituted"]:
            review.append("%d garment(s) ship a band small: %s"
                          % (r["substituted"], "; ".join(r["sizeSubstituted"])))
        out.append({
            "bundleId": bid, "ok": True,
            "tier": "B%sG%sF" % (tiers[0], tiers[0]), "pairs": len(rows), "size": size,
            "colourSet": " + ".join("%dx %s" % (ctr[c], c) for c in COLOURS if ctr[c]),
            "buy": [{"qty": b["qty"], "asin": b["asin"], "item": b["item"],
                     "brand": b["brand"], "supplierSize": b["supplierSize"],
                     "unitUSD": b["unit"], "substituted": b["substituted"]} for b in r["basket"]],
            "costUSD": r["cost"], "singlesOnlyUSD": r["singlesOnly"], "savingUSD": r["saving"],
            "lineItems": r["lines"], "brands": r["brands"], "fabrics": r["fabrics"],
            "needsReview": bool(review), "review": review,
        })
    return {"orderId": order.get("id"), "orderName": order.get("name"),
            "bundles": out, "unmatchedLines": skipped}


def tags_for(decision):
    t = ["v10-bundle"]
    if any(not b["ok"] for b in decision["bundles"]):
        t.append("basket-error")
    elif any(b.get("needsReview") for b in decision["bundles"]):
        t.append("basket-review")
    else:
        t.append("basket-ok")
    if decision["unmatchedLines"]:
        t.append("basket-partial")
    return t


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    order = json.load(open(sys.argv[1], encoding="utf-8"))
    d = decide(order)
    print("order %s (%s)" % (d.get("orderName"), d.get("orderId")))
    print("tags: " + ", ".join(tags_for(d)))
    for b in d["bundles"]:
        print("")
        if not b["ok"]:
            print("  bundle %s  COULD NOT RESOLVE" % b["bundleId"])
            for p in b["problems"]:
                print("     - " + p)
            continue
        print("  bundle %s  %s  size %s" % (b["bundleId"], b["tier"], b["size"]))
        print("  %s" % b["colourSet"])
        for i in b["buy"]:
            print("     %dx  %-24s %-12s %-11s %-14s $%5.2f%s"
                  % (i["qty"], i["item"], i["asin"], i["brand"], i["supplierSize"],
                     i["unitUSD"], "  (size substituted)" if i["substituted"] else ""))
        print("     cost $%.2f   singles would be $%.2f   saving $%.2f"
              % (b["costUSD"], b["singlesOnlyUSD"], b["savingUSD"]))
        for w in b["review"]:
            print("     REVIEW: " + w)
    if d["unmatchedLines"]:
        print("")
        print("  lines not part of a V10 bundle (fulfil normally):")
        for s in d["unmatchedLines"]:
            print("     %s - %s" % (s.get("title"), s["reason"]))
    print("")
    print("metafield celeste.fulfilment_basket:")
    print(json.dumps(d, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
