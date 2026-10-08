"""Push the Swatch-Hex-Map swatch fix to the LIVE main theme's
sections/pdp-cross-sell-tabs.liquid asset (the PDP cross-sell tabs section).

Mirrors push_section_live.py: GETs the CURRENT live asset, backs it up, applies
the surgical edit to THAT live content, PUTs it, and syncs the repo mirror.

Edit (idempotent -- aborts if already applied):
  After the built-in `case`/`contains` swatch fallback, prefer the merchant-managed
  per-product Swatch Hex Map metafield (custom.pdp_swatch_hex_map): look up by color
  label first, then by handleized key. This stops unmapped colors greying out (#D9D9D9).

Usage:
    PYTHONUTF8=1 python push_cross_sell_swatch_live.py --dry-run
    PYTHONUTF8=1 python push_cross_sell_swatch_live.py
"""
import json
import sys
import urllib.error
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/pdp-cross-sell-tabs.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "sections__pdp-cross-sell-tabs.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"
BACKUP_FILE = BACKUP_DIR / "sections__pdp-cross-sell-tabs.PRE-swatchmap.liquid"

# Anchor: the last line of the built-in `contains` overrides, immediately
# followed by a blank line and the swatch_variant_image assignment.
ANCHOR = (
    "{%- if swatch_key contains 'white' -%}{%- assign swatch_color = '#FFFFFF' -%}{%- endif -%}"
    "\n\n"
    "                                {%- assign swatch_variant_image = blank -%}"
)

INSERT = (
    "{%- if swatch_key contains 'white' -%}{%- assign swatch_color = '#FFFFFF' -%}{%- endif -%}"
    "\n\n"
    "                                {%- comment -%} Prefer the merchant-managed Swatch Hex Map metafield (custom.pdp_swatch_hex_map) so colors are not greyed out by the built-in fallback. Look up by color label first, then by handle. {%- endcomment -%}\n"
    "                                {%- assign cs_swatch_map = cross_product.metafields.custom.pdp_swatch_hex_map.value -%}\n"
    "                                {%- if cs_swatch_map != blank -%}\n"
    "                                  {%- assign cs_hex = cs_swatch_map[color_value] -%}\n"
    "                                  {%- if cs_hex == blank -%}\n"
    "                                    {%- assign cs_hex = cs_swatch_map[swatch_key] -%}\n"
    "                                  {%- endif -%}\n"
    "                                  {%- if cs_hex != blank -%}\n"
    "                                    {%- assign swatch_color = cs_hex -%}\n"
    "                                  {%- endif -%}\n"
    "                                {%- endif -%}\n"
    "\n"
    "                                {%- assign swatch_variant_image = blank -%}"
)


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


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
            raise SystemExit("Asset not found: %s (section missing in live theme)" % ASSET_KEY)
        raise
    print("fetched live asset: %s (%d bytes)" % (ASSET_KEY, len(live)))

    if "pdp_swatch_hex_map" in live:
        raise SystemExit("ABORT: live asset already references pdp_swatch_hex_map (already patched).")

    if live.count(ANCHOR) != 1:
        raise SystemExit("EDIT FAILED: expected exactly 1 anchor match, got %d" % live.count(ANCHOR))

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % BACKUP_FILE)

    patched = live.replace(ANCHOR, INSERT, 1)
    assert patched.count("cross_product.metafields.custom.pdp_swatch_hex_map.value") == 1
    assert patched.count("case swatch_key") == 1, "case block must remain intact as fallback"
    print("applied edit; new size %d bytes (+%d)" % (len(patched), len(patched) - len(live)))

    if dry:
        i = patched.find("Prefer the merchant-managed")
        print("\n--- patched region ---\n" + patched[i - 120:i + 760])
        print("\n[dry-run] not pushed. Re-run without --dry-run to PUT live.")
        return

    _req(base + "/themes/%s/assets.json" % main_theme["id"], token, method="PUT",
         body={"asset": {"key": ASSET_KEY, "value": patched}})
    print("PUT live OK -> %s" % ASSET_KEY)

    REPO_FILE.write_text(patched, encoding="utf-8")
    print("synced repo mirror -> %s" % REPO_FILE)
    print("\nDONE. Revert if needed by PUTting %s" % BACKUP_FILE)


if __name__ == "__main__":
    main(sys.argv[1:])
