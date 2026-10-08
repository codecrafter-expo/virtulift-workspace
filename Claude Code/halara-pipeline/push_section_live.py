"""Push the Swatch-Hex-Map swatch fix to the LIVE main theme's
sections/halara-style-collection-grid.liquid asset.

Safe-by-design: it GETs the CURRENT live asset, backs it up, then applies the
two surgical swatch edits to THAT live content (not a local reproduction, which
could diverge), PUTs the result, and syncs the repo mirror to match live.

Edits (idempotent — aborts if already applied):
  1. Filter-sidebar swatch  -> active_collection.metafields.custom.pdp_swatch_hex_map
  2. Product-card swatch     -> product.metafields.custom.pdp_swatch_hex_map
Each wraps the existing `case swatch_color ... endcase` in `if swatch_hex == blank`
and looks up the metafield map first (exact label, then handleized).

Usage:
    PYTHONUTF8=1 python push_section_live.py --dry-run
    PYTHONUTF8=1 python push_section_live.py
"""
import json
import re
import sys
import urllib.error
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/halara-style-collection-grid.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "sections__halara-style-collection-grid.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"

FILTER_LOOKUP = (
    "assign swatch_hex = blank\n"
    "# Prefer the merchant-managed Swatch Hex Map metafield (custom.pdp_swatch_hex_map).\n"
    "assign cl_swatch_map = active_collection.metafields.custom.pdp_swatch_hex_map.value\n"
    "if cl_swatch_map != blank\n"
    "  assign cl_hex = cl_swatch_map[value.label]\n"
    "  if cl_hex == blank\n"
    "    assign cl_hex = cl_swatch_map[value_handle]\n"
    "  endif\n"
    "  if cl_hex != blank\n"
    "    assign swatch_hex = cl_hex\n"
    "  endif\n"
    "endif\n"
)
CARD_LOOKUP = (
    "assign swatch_hex = blank\n"
    "# Prefer the merchant-managed Swatch Hex Map metafield (custom.pdp_swatch_hex_map).\n"
    "assign cl_swatch_map = product.metafields.custom.pdp_swatch_hex_map.value\n"
    "if cl_swatch_map != blank\n"
    "  assign cl_hex = cl_swatch_map[variant_color]\n"
    "  if cl_hex == blank\n"
    "    assign cl_hex = cl_swatch_map[color_handle]\n"
    "  endif\n"
    "  if cl_hex != blank\n"
    "    assign swatch_hex = cl_hex\n"
    "  endif\n"
    "endif\n"
)


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def apply_edit(src, anchor_assign, lookup, label):
    """Wrap the `case swatch_color ... endcase` that follows `anchor_assign`."""
    pat = re.compile(
        r"(" + re.escape(anchor_assign) + r")(\s*?\n\s*)case swatch_color(.*?)endcase",
        re.S,
    )
    new, n = pat.subn(
        lambda m: m.group(1) + "\n" + lookup
        + "if swatch_hex == blank\ncase swatch_color" + m.group(3) + "endcase\nendif",
        src,
        count=1,
    )
    if n != 1:
        raise SystemExit("EDIT FAILED (%s): expected 1 match, got %d" % (label, n))
    return new


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)

    themes = _req(base + "/themes.json", token)["themes"]
    main_theme = next((t for t in themes if t["role"] == "main"), themes[0])
    print("main theme: %s (id %s)" % (main_theme["name"], main_theme["id"]))

    asset_url = base + "/themes/%s/assets.json?asset[key]=%s" % (main_theme["id"], ASSET_KEY)
    try:
        live = _req(asset_url, token)["asset"]["value"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit("Asset not found: %s (section file missing in live theme)" % ASSET_KEY)
        raise
    print("fetched live asset: %s (%d bytes)" % (ASSET_KEY, len(live)))

    if "pdp_swatch_hex_map" in live:
        raise SystemExit("ABORT: live asset already references pdp_swatch_hex_map (already patched).")

    # back up the pristine live version
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backup = BACKUP_DIR / "sections__halara-style-collection-grid.liquid"
    backup.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % backup)

    patched = apply_edit(live, "assign swatch_color = value.label | downcase | strip",
                         FILTER_LOOKUP, "filter swatch")
    patched = apply_edit(patched, "assign swatch_color = variant_color | downcase | strip",
                        CARD_LOOKUP, "card swatch")

    # sanity: 2 lookups now present, case still balanced
    assert patched.count("pdp_swatch_hex_map.value") == 2, "expected 2 metafield lookups"
    assert patched.count("case swatch_color") == 2, "case swatch_color count changed"
    print("applied 2 edits; new size %d bytes (+%d)" % (len(patched), len(patched) - len(live)))

    if dry:
        # show the changed regions
        for m in re.finditer(r"assign swatch_hex = blank.*?endif\nendif", patched, re.S):
            print("\n--- patched region ---\n" + m.group(0)[:600])
        print("\n[dry-run] not pushed. Re-run without --dry-run to PUT live.")
        return

    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": patched}})
    print("PUT live OK -> %s" % ASSET_KEY)

    REPO_FILE.write_text(patched, encoding="utf-8")
    print("synced repo mirror -> %s" % REPO_FILE)
    print("\nDONE. Revert if needed by PUTting %s" % backup)


if __name__ == "__main__":
    main(sys.argv[1:])
