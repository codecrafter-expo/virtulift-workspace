"""Write the gate and the offer wiring onto the two V5 products from data/.

    python sync_metafields.py            # dry run
    python sync_metafields.py --write

data/allowed-colour-sets.json is the single source of truth: the swatch hexes, the
palette and both offers' packs live there and are pushed from here, so the page, the
tests and Shopify cannot disagree about which colours are sellable. Edit the file, re-run
this, and the pages follow.

Touches only the two staged V5 products. It will not write to anything else, and it does
not publish either of them.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "allowed-colour-sets.json")

# product gid -> (offer key, template suffix, promo copy, offer label choice, qty)
PRODUCTS = {
    "gid://shopify/Product/8034505982003": {
        "name": "V5.0 (Buy 2 Get 2 Free)",
        "offer": "b2g2f", "suffix": "square-hero-v5",
        "copy": "Buy 2, Get 2 Free", "label": "Buy 2 Get 2 free", "qty": 4,
    },
    "gid://shopify/Product/8034695249971": {
        "name": "V5.0 BOGO (Buy 1 Get 1 Free)",
        "offer": "b1g1f", "suffix": "square-hero-v5-b1g1f",
        "copy": "Buy 1, Get 1 Free", "label": "Buy 1 Get 1 free", "qty": 2,
    },
}

Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product {
  id title handle status templateSuffix
  metafields(first:50, namespace:"custom"){ nodes{ key value } } } } }"""

M_MF = """mutation($mf:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$mf){ metafields{ key } userErrors{ field message } } }"""

M_TPL = """mutation($p:ProductUpdateInput!){
  productUpdate(product:$p){ product{ id templateSuffix }
    userErrors{ field message } } }"""


def main():
    write = "--write" in sys.argv
    data = json.load(open(DATA, encoding="utf-8"))
    palette = data["palette"]
    hexes = data["hex"]

    missing = [c for c in palette if c not in hexes]
    if missing:
        raise SystemExit("palette colours with no hex: " + ", ".join(missing))
    for key, off in data["offers"].items():
        stray = sorted({c for s in off["sets"] for c in s["colours"]} - set(palette))
        if stray:
            raise SystemExit("offer %s uses colours outside the palette: %s"
                             % (key, ", ".join(stray)))

    live = {n["id"]: n for n in gql(Q, {"ids": list(PRODUCTS)})["nodes"] if n}

    for gid, spec in PRODUCTS.items():
        p = live.get(gid)
        if not p:
            raise SystemExit("product not found: " + gid)
        off = data["offers"][spec["offer"]]
        sellable = [c for c in palette
                    if any(c in s["colours"] for s in off["sets"])]
        print("\n%s  (%s, %s)" % (spec["name"], p["handle"], p["status"]))
        print("  offer %s: %d packs, %d of %d colours sellable: %s"
              % (spec["offer"], len(off["sets"]), len(sellable), len(palette),
                 ", ".join(sellable)))
        if p["templateSuffix"] != spec["suffix"]:
            print("  template %r -> %r" % (p["templateSuffix"], spec["suffix"]))

        mf = [
            ("pdp_allowed_colour_sets", "json", json.dumps(data, separators=(",", ":"))),
            ("pdp_swatch_hex_map", "json", json.dumps(hexes, separators=(",", ":"))),
            ("pdp_available_colors", "json", json.dumps(sellable, separators=(",", ":"))),
            ("offer_family", "single_line_text_field", spec["offer"]),
            ("pdp_promo_text", "single_line_text_field", spec["copy"]),
            ("offer_primary_label", "list.single_line_text_field",
             json.dumps([spec["label"]])),
            ("offer_quantity_primary", "number_integer", str(spec["qty"])),
        ]
        have = {n["key"]: n["value"] for n in p["metafields"]["nodes"]}
        for k, _t, v in mf:
            print("    %-26s %s" % (k, "current" if have.get(k) == v else "WRITE"))

        if not write:
            continue
        r = gql(M_MF, {"mf": [{"ownerId": gid, "namespace": "custom", "key": k,
                               "type": t, "value": v} for k, t, v in mf]})["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("metafield errors: " + json.dumps(r["userErrors"]))
        print("    wrote %d metafields" % len(r["metafields"]))
        if p["templateSuffix"] != spec["suffix"]:
            r2 = gql(M_TPL, {"p": {"id": gid,
                                   "templateSuffix": spec["suffix"]}})["productUpdate"]
            if r2["userErrors"]:
                raise SystemExit("product errors: " + json.dumps(r2["userErrors"]))
            print("    template now %r" % r2["product"]["templateSuffix"])

    if not write:
        print("\nDRY RUN - re-run with --write")


if __name__ == "__main__":
    main()
