"""Rename one colourway on one V5 product, media alt text included.

    python swap_colour.py <product_id> "Evening Red" "Teal"
    python swap_colour.py <product_id> "Evening Red" "Teal" --write

Renaming the option value rather than adding one keeps all 96 variants, their inventory
and their supplier mappings; adding a seventh colour would have made 16 new variants and
left the old ones behind. The media alt text has to move with it, because the gallery
filters a colourway by `"<Colour> - "` at the start of the alt - rename the option alone
and the new colour shows an empty gallery.

The photographs themselves still show the OLD colour afterwards. That is expected: this
is the data half of a colourway swap, and docs/GPT-IMAGE-PROMPT.md is the other half.

Refuses to touch a product that is not one of the two staged V5 ones.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop",
                                "celeste-pdp-rebuild", "tools"))
from shopify_api import gql  # noqa: E402

ALLOWED = {
    "8034505982003": "V5.0 (Buy 2 Get 2 Free)",
    "8034695249971": "V5.0 BOGO (Buy 1 Get 1 Free)",
}

Q = """query($id:ID!){ product(id:$id){ id title handle status
  options{ id name optionValues{ id name } }
  media(first:100){ nodes{ ... on MediaImage { id alt } } } } }"""

M_OPT = """mutation($p:ID!,$o:OptionUpdateInput!,$v:[OptionValueUpdateInput!]){
  productOptionUpdate(productId:$p, option:$o, optionValuesToUpdate:$v,
                      variantStrategy:LEAVE_AS_IS){
    product{ id } userErrors{ field message code } } }"""

M_ALT = """mutation($files:[FileUpdateInput!]!){
  fileUpdate(files:$files){ files{ id } userErrors{ field message code } } }"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 3:
        raise SystemExit(__doc__)
    pid, old, new = args
    write = "--write" in sys.argv
    if pid not in ALLOWED:
        raise SystemExit("not a staged V5 product: %s\nallowed: %s"
                         % (pid, ", ".join("%s (%s)" % kv for kv in ALLOWED.items())))

    gid = "gid://shopify/Product/%s" % pid
    p = gql(Q, {"id": gid})["product"]
    print("%s  %s  (%s)" % (ALLOWED[pid], p["handle"], p["status"]))

    colour_opt = None
    target = None
    for o in p["options"]:
        if "colo" not in o["name"].lower():
            continue
        colour_opt = o
        for v in o["optionValues"]:
            if v["name"] == old:
                target = v
    if not colour_opt:
        raise SystemExit("no colour option on that product")
    if not target:
        raise SystemExit("colour %r is not on that product; it has: %s"
                         % (old, ", ".join(v["name"] for v in colour_opt["optionValues"])))
    if any(v["name"] == new for v in colour_opt["optionValues"]):
        raise SystemExit("%r is already a colour on that product" % new)

    # the gallery matches "<Colour> - ..." at the START of the alt, nothing looser
    pat = re.compile(r"^" + re.escape(old) + r" - ")
    media = [m for m in p["media"]["nodes"] if m and m.get("alt") and pat.match(m["alt"])]

    print("  option value  %r -> %r" % (old, new))
    print("  media alts    %d frame(s)" % len(media))
    for m in media[:3]:
        print("      %s -> %s" % (m["alt"], pat.sub(new + " - ", m["alt"])))
    if len(media) > 3:
        print("      ... and %d more" % (len(media) - 3))
    if not media:
        print("  WARNING: no media carries that colour's alt text - the new colour will")
        print("           show an empty gallery until frames are added.")

    if not write:
        print("\nDRY RUN - re-run with --write")
        return

    r = gql(M_OPT, {"p": gid, "o": {"id": colour_opt["id"]},
                    "v": [{"id": target["id"], "name": new}]})["productOptionUpdate"]
    if r["userErrors"]:
        raise SystemExit("option errors: %s" % r["userErrors"])
    print("  renamed the option value")

    if media:
        files = [{"id": m["id"], "alt": pat.sub(new + " - ", m["alt"])} for m in media]
        r2 = gql(M_ALT, {"files": files})["fileUpdate"]
        if r2["userErrors"]:
            raise SystemExit("alt errors: %s" % r2["userErrors"])
        print("  re-alted %d frame(s)" % len(r2["files"]))

    print("\nThe photographs still show %s. Run the recolour pass next -" % old)
    print("see docs/GPT-IMAGE-PROMPT.md")


if __name__ == "__main__":
    main()
