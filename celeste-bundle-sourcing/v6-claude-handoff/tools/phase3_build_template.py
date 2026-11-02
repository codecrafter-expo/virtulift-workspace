"""Phase 3/4 - build the V6 product template and push the V6 theme files.

What changes, and only inside the V6 template / V6-named files:
  * a new custom_liquid block renders snippets/us-v6-offer.liquid at the real
    purchase-selector boundary, immediately after the PRESERVED colour selector;
  * the old competing purchase controls are disabled (quantity break, length and size
    selectors, Add to Bag, dynamic checkout wallet button) so there is exactly one
    add-to-cart flow;
  * the section's built-in paid/free pair chooser (sq_pair_show) is switched off for the
    same reason.

Preserved untouched: header/announcement, hero gallery, colour selector, star row,
brand line, heading, subtitle, intro copy, the four benefit rows, the fit cue, the
rolling delivery/trust bar, size guide, reviews, FAQ, footer.

No shared theme file is modified. The 334 KB clx-square-pdp section is NOT cloned - it
is over the 256 KB themeFilesUpsert limit, and nothing in it needs to change.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sapi  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
EV = BUILD / "evidence"

SRC_TEMPLATE = "templates/product.square-hero-v3.json"
DST_TEMPLATE = "templates/product.square-hero-v6.json"
MAIN_SECTION = "clx_square_pdp_main"
OFFER_BLOCK_ID = "usv6_offer"

# Candidate gift products. Both are existing Celeste products whose Black colourway and
# size ladder are real; the owner still has to confirm them as THE gift SKUs, and the
# supplier mapping behind them is unverified.
GIFT_SHORTS_HANDLE = "celeste-socinched-high-waisted-tummy-control-side-pocket-shaping-training-biker-shorts-7"
GIFT_FLARE_HANDLE = "celeste-high-waisted-back-pocket-flare-yoga-leggings"

# Blocks that would otherwise compete with the new module's single add-to-cart flow.
DISABLE_BLOCKS = [
    "length_selector_t7HknA",   # module owns length
    "size_selector_mCbmBX",     # module owns size
    "clx_qty_break",            # old B2G1F quantity-break purchase selector
    "add_to_bag_p4Lym4",        # old Add to Bag
    "clx_dynamic_checkout",     # wallet button would check out a single variant
]

BANNER = """/*
 * ------------------------------------------------------------
 * IMPORTANT: The contents of this file are auto-generated.
 *
 * This file may be updated by the Shopify admin theme editor
 * or related systems. Please exercise caution as any changes
 * made to this file may be overwritten.
 * ------------------------------------------------------------
 */
"""


def strip_banner(text):
    t = text.lstrip("﻿").lstrip()
    while t.startswith("/*"):
        end = t.find("*/")
        if end == -1:
            break
        t = t[end + 2:].lstrip()
    return t


def read_file(theme_id, filename):
    node = sapi.theme_files(theme_id, [filename]).get(filename)
    if not node:
        raise SystemExit(f"{filename} not found on theme {theme_id}")
    body = node.get("body") or {}
    text = body.get("content")
    if text is None:
        raise SystemExit(f"{filename} came back without text content")
    if len(text) < int(node["size"]) * 0.98:
        raise SystemExit(f"{filename} body looks truncated ({len(text)} < {node['size']})")
    return text


def build_template(src_text):
    tpl = json.loads(strip_banner(src_text))
    sec = tpl["sections"][MAIN_SECTION]

    sec["settings"]["sq_pair_show"] = False

    blocks = sec["blocks"]
    order = sec["block_order"]

    render_call = (
        "{% render 'us-v6-offer',"
        f" gift_shorts_handle: '{GIFT_SHORTS_HANDLE}',"
        f" gift_flare_handle: '{GIFT_FLARE_HANDLE}',"
        " gift_color: 'Black',"
        " pricing_live: false %}"
    )
    blocks[OFFER_BLOCK_ID] = {"type": "custom_liquid", "settings": {"custom_liquid": render_call}}

    for bid in DISABLE_BLOCKS:
        if bid not in blocks:
            raise SystemExit("expected block missing from source template: " + bid)
        blocks[bid]["disabled"] = True

    # Place the fit cue and then the module directly after the preserved colour selector.
    for bid in (OFFER_BLOCK_ID, "clx_fit_cue"):
        if bid in order:
            order.remove(bid)
    anchor = order.index("color_selector_6kcphi")
    order[anchor + 1:anchor + 1] = ["clx_fit_cue", OFFER_BLOCK_ID]

    return tpl


def main():
    theme = json.loads((EV / "v6-theme.json").read_text(encoding="utf-8"))
    tid = theme["theme_id"]
    live = sapi.assert_not_live(tid)          # refuses if this is ever MAIN
    print(f"target theme {tid} ({live['name']!r}) role={live['role']}")

    src = read_file(tid, SRC_TEMPLATE)
    tpl = build_template(src)
    rendered = BANNER + json.dumps(tpl, indent=2, ensure_ascii=False)
    (BUILD / "theme" / "templates").mkdir(parents=True, exist_ok=True)
    (BUILD / "theme" / "templates" / "product.square-hero-v6.json").write_text(rendered, encoding="utf-8")

    files = {
        "assets/us-v6-offer.css": (BUILD / "theme" / "assets" / "us-v6-offer.css").read_text(encoding="utf-8"),
        "assets/us-v6-offer.js": (BUILD / "theme" / "assets" / "us-v6-offer.js").read_text(encoding="utf-8"),
        "snippets/us-v6-offer.liquid": (BUILD / "theme" / "snippets" / "us-v6-offer.liquid").read_text(encoding="utf-8"),
        DST_TEMPLATE: rendered,
    }
    for name, body in files.items():
        if len(body.encode("utf-8")) > 256 * 1024:
            raise SystemExit(f"{name} exceeds the 256KB themeFilesUpsert limit")
        print(f"  {name:42} {len(body.encode('utf-8')):>7} bytes")

    res = sapi.gql(
        """mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!){
             themeFilesUpsert(themeId:$themeId, files:$files){
               upsertedThemeFiles{ filename }
               userErrors{ filename code message }
             }
           }""",
        {"themeId": f"gid://shopify/OnlineStoreTheme/{tid}",
         "files": [{"filename": n, "body": {"type": "TEXT", "value": b}} for n, b in files.items()]},
    )["themeFilesUpsert"]
    if res["userErrors"]:
        raise SystemExit("themeFilesUpsert userErrors: " + json.dumps(res["userErrors"]))
    print("upserted:", [f["filename"] for f in res["upsertedThemeFiles"]])

    (EV / "v6-theme-files.json").write_text(json.dumps({
        "theme_id": tid,
        "files": sorted(files),
        "disabled_blocks": DISABLE_BLOCKS,
        "offer_block_id": OFFER_BLOCK_ID,
        "gift_shorts_handle": GIFT_SHORTS_HANDLE,
        "gift_flare_handle": GIFT_FLARE_HANDLE,
        "sq_pair_show": False,
        "pricing_live": False,
    }, indent=2), encoding="utf-8")
    print("wrote", EV / "v6-theme-files.json")


if __name__ == "__main__":
    main()
