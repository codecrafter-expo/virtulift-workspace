"""Plan a V3-landing-page order in the shape the V3 cart actually produces.

    python -I v3_test.py

Why a separate test from coverage_test.py
-----------------------------------------
coverage_test builds synthetic orders with V10 variant ids and `_clx_v10_*`
properties. The V3 landing page produces neither. Its cart writes `_sb_set`,
`_sb_offer=b1g1f`, `_sb_pair` and `_sb_free`, and its variant ids belong to a
different Shopify product - including 24 3XL/4XL ids that do NOT follow the
arithmetic the planner used to rely on. A test that does not use the real ids
and the real property names proves nothing about V3.

The line shape here is copied from live orders #1241-#1246: two lines, one
charged $49.95 and one charged $0.00, the free pair marked `_sb_free=1`. The
free pair is a real garment and must be bought; it is identified by what Shopify
charged, never by the flag.

Asserts, for every B1G1F row in the book:
  1. the order plans at all, as exactly one B1G1F bundle
  2. the added lines reconcile to the $49.95 actually paid, to the cent
  3. every added SKU ends in the size ordered
  4. nothing resolves to a V10 variant id by accident
"""
import collections, csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import order_to_basket as O
import order_rewrite as OR

PAID = "49.95"            # what a V3 B1G1F order charges, from the live orders

# (colour, size) -> V3 variant id. V3 only, so a mistake cannot silently fall
# through to the V10 product that shares every SKU.
V3 = {}
_doc = json.load(open(os.path.join(HERE, "CUSTOMER-VARIANTS.json"), encoding="utf-8"))
for vid, v in _doc["variants"].items():
    if v["label"] == "V3" and v["length"] == "Full Length":
        V3[(v["colour"], v["size"])] = int(vid)
V3_IDS = {int(v) for v, d in _doc["variants"].items() if d["label"] == "V3"}


def colours_of(row):
    out = []
    for part in row["ColourSet"].split("+"):
        part = part.strip()
        n, _, name = part.partition("x ")
        out += [name.strip()] * int(n)
    return out


def synth(row, set_id="mvvr9pks"):
    """One V3 B1G1F order: two lines, the second one free."""
    items = []
    for i, c in enumerate(colours_of(row)):
        vid = V3.get((c, row["Size"]))
        if not vid:
            return None
        props = [{"name": "_sb_set", "value": set_id},
                 {"name": "_sb_offer", "value": "b1g1f"},
                 {"name": "_sb_pair", "value": str(i + 1)},
                 {"name": "_sb_name", "value": "UltraSculpt High-Waisted Tummy Control"}]
        if i:                       # the second pair is the free one
            props.insert(2, {"name": "_sb_free", "value": "1"})
        items.append({"id": 900 + i, "variant_id": vid, "quantity": 1,
                      "price": PAID if i == 0 else "0.00",
                      "discount_allocations": [{"amount": "0.00"}],
                      "properties": props})
    return {"id": 99, "name": "#V3SYNTH", "line_items": items}


def main():
    rows = [r for r in csv.DictReader(
        open(os.path.join(HERE, "BASKET-BOOK.csv"), encoding="utf-8"))
        if r["Tier"] == "B1G1F"]

    ok, fail, examples = 0, collections.Counter(), []
    for r in rows:
        o = synth(r)
        if o is None:
            fail["no V3 variant for that colour/size"] += 1
            continue
        for ln in o["line_items"]:
            if ln["variant_id"] not in V3_IDS:
                fail["test built a non-V3 line"] += 1
        p = OR.plan(o)
        if not p.get("ok"):
            fail[(p.get("why") or "?")[:56]] += 1
            if len(examples) < 5:
                examples.append((r["Size"], r["ColourSet"][:30], (p.get("why") or "")[:40]))
            continue
        if p.get("bundleCount") != 1 or p["tier"] != "B1G1F":
            fail["did not read as one B1G1F bundle"] += 1
            continue
        charged = round(sum(a["chargeUSD"] for a in p["adds"]), 2)
        if abs(charged - float(PAID)) >= 0.005:
            fail["added lines do not reconcile to $%s" % PAID] += 1
            continue
        if any(not a["sku"].endswith("-" + r["Size"]) for a in p["adds"]):
            fail["added SKU is not in the size ordered"] += 1
            continue
        ok += 1

    print("V3 B1G1F book rows : %d" % len(rows))
    print("planned correctly  : %d  (%.1f%%)" % (ok, 100.0 * ok / max(1, len(rows))))
    for w, n in fail.most_common():
        print("   %-58s %d" % (w, n))
    for e in examples:
        print("   e.g. %-4s %-30s %s" % e)

    # Show one worked example, including a 3XL - the sizes the old arithmetic
    # variant map would have failed to recognise at all.
    print("")
    for want in ("M", "3XL"):
        row = next((r for r in rows if r["Size"] == want), None)
        if not row:
            continue
        p = OR.plan(synth(row))
        print("   %-4s %-28s -> %s" % (want, row["ColourSet"][:28],
                                       "REFUSED: " + p.get("why", "") if not p.get("ok")
                                       else ""))
        if p.get("ok"):
            for a in p["adds"]:
                print("        %dx %-22s %-24s %-12s $%.2f"
                      % (a["quantity"], a["item"][:22], a["sku"], a["asin"], a["chargeUSD"]))

    print("")
    print("RESULT: %s" % ("every V3 B1G1F order shape plans correctly" if ok == len(rows)
                          else "FAILURES ABOVE - do not ship"))
    return 0 if ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
