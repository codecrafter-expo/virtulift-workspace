"""Turn a Shopify V10 order into its cheapest supplier basket.

Input is an order as Shopify sends it to an `orders/create` webhook (REST shape).
Output is a purchase decision that is always actionable - there is no review gate
and no error state. Every V10 garment in the order gets a basket.

    python -I order_to_basket.py sample-order.json

How it cannot fail (owner decision, 2026-11-17):

  * **Any garment count.** Baskets are built from the garments actually present, not
    from the tier the customer clicked. Five pairs, or seven, resolve the same way as
    six. Pack sizes are offered only up to the count available, so a 2-pair group is
    never sent a 6-pack.
  * **Mixed sizes split.** If one bundle somehow holds two sizes, it becomes one
    group per size, each independently optimal. No bundle is ever rejected.
  * **Unbundled V10 lines still ship.** A V10 line with no bundle property is grouped
    by its own size and bought like any other.
  * **Walifrey singles are the floor** for all six colours at every band, so a basket
    always exists.
  * **Unavailable sizes are substituted, not flagged.** Sizes the supplier cannot
    deliver - including the three ASINs AutoDS is holding - are skipped by the size
    cascade in `catalog.UNAVAILABLE`, so 3XL and 4XL orders resolve automatically.

Facts worth knowing about an order (a substituted size, two fabric blends in one
parcel) are recorded on the decision as `notes`. They do not gate fulfilment.

Design notes that matter:
  * A bundle is identified by the `_clx_v10_bundle` line property, NOT by the order.
    One order can hold several bundles, or a bundle plus unrelated products.
  * Lines priced at $0.00 are the FREE pairs. They are real garments and must be
    bought. All of them are counted.
  * `quantity` is honoured, so a merged line of 2 counts as two garments.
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


def groups_in(order):
    """Every V10 garment in the order, grouped by (bundle, size). Never rejects."""
    groups = collections.OrderedDict()
    other = []
    for line in order.get("line_items", []):
        vid = int(line.get("variant_id") or 0)
        if vid not in VARIANTS:
            other.append({"variant_id": vid, "title": line.get("title"),
                          "quantity": int(line.get("quantity") or 1),
                          "reason": "not a V10 variant - fulfil normally"})
            continue
        colour, _length, size = VARIANTS[vid]
        pr = _props(line)
        bid = pr.get("_clx_v10_bundle") or "unbundled"
        tier = pr.get("_clx_v10_tier") or ""
        key = (bid, size)
        g = groups.setdefault(key, {"bundleId": bid, "size": size, "tiers": set(), "colours": []})
        if tier:
            g["tiers"].add(tier)
        g["colours"].extend([colour] * max(1, int(line.get("quantity") or 1)))
    return groups, other


def decide(order):
    groups, other = groups_in(order)
    out = []
    for (_bid, _size), g in groups.items():
        colours, size = g["colours"], g["size"]
        r = R.describe(colours, size)
        ctr = collections.Counter(colours)
        notes = []
        if r["substituted"]:
            notes.append("%d garment(s) ship a band small: %s"
                         % (r["substituted"], "; ".join(r["sizeSubstituted"])))
        if r["fabricMix"]:
            notes.append("two fabric blends in one parcel: " + " + ".join(r["fabrics"]))
        tier = sorted(g["tiers"])
        out.append({
            "bundleId": g["bundleId"],
            "tier": ("B%sG%sF" % (tier[0], tier[0])) if len(tier) == 1 else "n/a",
            "garments": len(colours), "size": size,
            "colourSet": " + ".join("%dx %s" % (ctr[c], c) for c in COLOURS if ctr[c]),
            "buy": [{"qty": b["qty"], "asin": b["asin"], "item": b["item"],
                     "brand": b["brand"], "supplierSize": b["supplierSize"],
                     "unitUSD": b["unit"], "substituted": b["substituted"]} for b in r["basket"]],
            "costUSD": r["cost"], "singlesOnlyUSD": r["singlesOnly"], "savingUSD": r["saving"],
            "lineItems": r["lines"], "brands": r["brands"], "fabrics": r["fabrics"],
            "substitutedGarments": r["substituted"], "fabricMix": r["fabricMix"],
            "notes": notes,
        })
    return {"orderId": order.get("id"), "orderName": order.get("name"),
            "groups": out, "nonV10Lines": other,
            "totalCostUSD": round(sum(g["costUSD"] for g in out), 2),
            "totalSavingUSD": round(sum(g["savingUSD"] for g in out), 2)}


def tags_for(decision):
    """Always actionable. The extra tags are descriptive, not gates."""
    if not decision["groups"]:
        return []
    t = ["v10-bundle", "basket-ok"]
    if any(g["substitutedGarments"] for g in decision["groups"]):
        t.append("basket-substituted")
    if any(g["fabricMix"] for g in decision["groups"]):
        t.append("basket-fabric-mix")
    if decision["nonV10Lines"]:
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
    for g in d["groups"]:
        print("")
        print("  %s  %s  size %s  (%d garments)"
              % (g["bundleId"], g["tier"], g["size"], g["garments"]))
        print("  %s" % g["colourSet"])
        for i in g["buy"]:
            print("     %dx  %-24s %-12s %-11s %-14s $%5.2f%s"
                  % (i["qty"], i["item"], i["asin"], i["brand"], i["supplierSize"],
                     i["unitUSD"], "  (size substituted)" if i["substituted"] else ""))
        print("     cost $%.2f   singles would be $%.2f   saving $%.2f"
              % (g["costUSD"], g["singlesOnlyUSD"], g["savingUSD"]))
        for n in g["notes"]:
            print("     note: " + n)
    if d["nonV10Lines"]:
        print("")
        print("  non-V10 lines (fulfil normally):")
        for s in d["nonV10Lines"]:
            print("     %dx %s" % (s["quantity"], s.get("title")))
    print("")
    print("  order total to buy: $%.2f   saving vs singles: $%.2f"
          % (d["totalCostUSD"], d["totalSavingUSD"]))
    print("")
    print("metafield celeste.fulfilment_basket:")
    print(json.dumps(d, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
