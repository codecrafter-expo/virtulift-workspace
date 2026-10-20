# -*- coding: utf-8 -*-
"""Give every Product Highlights card the `description` key the theme actually prints.

    python tools/fix_highlight_descriptions.py            # dry run
    python tools/fix_highlight_descriptions.py --write

The theme's accordion block (`blocks/ai_gen_block_cab90a9.liquid`) renders this product's
`custom.pdp_highlight_cards` metafield, and renders it well: four cards, titles, pictures
that load. The one thing it never shows is the copy, because it asks each card for
`card.description` while the metafield only carries `desc`. Liquid returns nil for a key
that is not there and prints nothing, so the gap is silent - four headings with no reason
under any of them, on every template that uses the block.

So this is fixed in the data, not the theme: `desc` stays exactly where it is, and a
`description` string is added beside it, joined from `desc` when that is a list. Both keys
then say the same thing, the block finds the one it looks for, and nothing that reads the
old key notices.

PREVIEW PRODUCTS ONLY. The live product 8020789329971 has the same gap and the same fix
would work, but filling it changes what the published storefront says - that is a content
change on a live surface and needs the owner's word first. The script refuses it by id.
"""
import argparse, json, sys

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\celeste-pdp-rebuild\tools")
from shopify_api import gql  # noqa: E402

PREVIEWS = ["8021324103731", "8021462777907", "8021469331507"]
LIVE = "8020789329971"           # never written by this script
NS, KEY = "custom", "pdp_highlight_cards"

READ = """query($id:ID!){ product(id:$id){ title
  metafield(namespace:"%s", key:"%s"){ id type value } } }""" % (NS, KEY)
WRITE = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
  metafields{ id key } userErrors{ field message } } }"""


def described(cards):
    """Each card keeps `desc` and gains `description` saying the same thing."""
    out, changed = [], 0
    for c in cards:
        c = dict(c)
        d = c.get("desc")
        text = " ".join(d) if isinstance(d, list) else (d or "")
        text = text.strip()
        if text and c.get("description", "").strip() != text:
            c["description"] = text
            changed += 1
        out.append(c)
    return out, changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()

    for pid in PREVIEWS:
        if pid == LIVE:
            raise SystemExit("REFUSED: %s is the live product" % pid)
        p = gql(READ, {"id": "gid://shopify/Product/%s" % pid})["product"]
        mf = p["metafield"]
        print("\n=== %s  %s" % (pid, p["title"]))
        if not mf:
            print("  no %s.%s on this product - skipped" % (NS, KEY))
            continue

        cards = json.loads(mf["value"])
        fixed, changed = described(cards)
        for c in fixed:
            print("  %-38s %s" % (c.get("title", "?")[:38],
                                  (c.get("description") or "(none)")[:52]))
        if not changed:
            print("  every card already carries its description.")
            continue
        print("  %d card(s) to fill" % changed)
        if not a.write:
            continue

        r = gql(WRITE, {"m": [{"ownerId": "gid://shopify/Product/%s" % pid,
                               "namespace": NS, "key": KEY, "type": mf["type"],
                               "value": json.dumps(fixed, ensure_ascii=False)}]})
        r = r["metafieldsSet"]
        if r["userErrors"]:
            raise SystemExit("metafieldsSet: %s" % r["userErrors"])
        print("  written.")

    if not a.write:
        print("\nDRY RUN. nothing changed. re-run with --write")


main()
