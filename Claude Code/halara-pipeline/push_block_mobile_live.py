"""Push the mobile-experience enhancements to the LIVE main theme's
blocks/ai_gen_block_cab90a9.liquid asset.

Safe-by-design (mirrors push_block_highlights_live.py): GET the CURRENT live
asset, assert the pre-edit @media(max-width:749px) block is present exactly once
(proves no drift -- aborts otherwise), back up the pristine live content, swap in
the enhanced mobile media query, PUT, and sync the repo mirror.

Mobile enhancements (inside @media max-width:749px), idempotent:
  - Highlight cards (tab 1): 1-col -> 2-up (smaller cards, far less scroll) +
    tighter overlay padding.
  - Benefit boxes (tab 2): 1-col -> 2-up compact, smaller icon (32->26)/padding.
  - Feature pills (tab 3): compact 2-up (tighter padding/gap).
  - Accordion header: 44px min tap target, 20px icon, title cleared from icon.

Usage:
    PYTHONUTF8=1 python push_block_mobile_live.py --dry-run
    PYTHONUTF8=1 python push_block_mobile_live.py
"""
import json
import sys
import urllib.error
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "blocks/ai_gen_block_cab90a9.liquid"
RUN_ROOT = hc.OUTPUT.parent
REPO_FILE = RUN_ROOT / "theme_live" / "blocks__ai_gen_block_cab90a9.liquid"
BACKUP_DIR = RUN_ROOT / "theme_live" / "_orig"
BACKUP_FILE = BACKUP_DIR / "blocks__ai_gen_block_cab90a9.PRE_MOBILE.liquid"

ID = "{{ ai_gen_id }}"
PATCH_MARKER = "min-height: 44px;"

OLD = (
    "  @media screen and (max-width: 749px) {\n"
    "    .ai-product-details-" + ID + " {\n"
    "      padding: {{ block.settings.section_padding_mobile }}px {{ block.settings.section_padding_horizontal_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-product-details-heading-" + ID + " {\n"
    "      font-size: {{ block.settings.heading_size_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-accordion-title-" + ID + " {\n"
    "      font-size: {{ block.settings.accordion_title_size_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-card-grid-" + ID + " {\n"
    "      grid-template-columns: 1fr;\n"
    "      gap: {{ block.settings.card_gap_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-benefit-grid-" + ID + " {\n"
    "      grid-template-columns: 1fr;\n"
    "    }\n"
    "\n"
    "    .ai-feature-grid-" + ID + " {\n"
    "      grid-template-columns: repeat(2, 1fr);\n"
    "    }\n"
    "\n"
    "    .ai-card-title-" + ID + " {\n"
    "      font-size: {{ block.settings.card_title_size_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-card-description-" + ID + " {\n"
    "      font-size: {{ block.settings.card_description_size_mobile }}px;\n"
    "    }\n"
    "  }\n"
)

NEW = (
    "  @media screen and (max-width: 749px) {\n"
    "    .ai-product-details-" + ID + " {\n"
    "      padding: {{ block.settings.section_padding_mobile }}px {{ block.settings.section_padding_horizontal_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-product-details-heading-" + ID + " {\n"
    "      font-size: {{ block.settings.heading_size_mobile }}px;\n"
    "    }\n"
    "\n"
    "    /* Comfortable tap target; keep the title clear of the +/- icon. */\n"
    "    .ai-accordion-header-" + ID + " {\n"
    "      padding: 18px 0;\n"
    "      min-height: 44px;\n"
    "    }\n"
    "\n"
    "    .ai-accordion-title-" + ID + " {\n"
    "      font-size: {{ block.settings.accordion_title_size_mobile }}px;\n"
    "      padding-right: 12px;\n"
    "    }\n"
    "\n"
    "    .ai-accordion-icon-" + ID + " {\n"
    "      width: 20px;\n"
    "      height: 20px;\n"
    "    }\n"
    "\n"
    "    /* Tab 1 -- highlight cards: 2-up so each card is smaller and the tab is\n"
    "       far less to scroll than full-width single-column cards. */\n"
    "    .ai-card-grid-" + ID + " {\n"
    "      grid-template-columns: repeat(2, 1fr);\n"
    "      gap: {{ block.settings.card_gap_mobile }}px;\n"
    "    }\n"
    "\n"
    "    .ai-card-overlay-" + ID + " {\n"
    "      padding: 12px;\n"
    "    }\n"
    "\n"
    "    .ai-card-title-" + ID + " {\n"
    "      font-size: {{ block.settings.card_title_size_mobile }}px;\n"
    "      margin-bottom: 4px;\n"
    "    }\n"
    "\n"
    "    .ai-card-description-" + ID + " {\n"
    "      font-size: {{ block.settings.card_description_size_mobile }}px;\n"
    "      line-height: 1.4;\n"
    "    }\n"
    "\n"
    "    /* Tab 2 -- benefits: 2-up compact boxes with a smaller icon/padding. */\n"
    "    .ai-benefit-grid-" + ID + " {\n"
    "      grid-template-columns: repeat(2, 1fr);\n"
    "      gap: 12px;\n"
    "    }\n"
    "\n"
    "    .ai-benefit-item-" + ID + " {\n"
    "      padding: 16px 12px;\n"
    "    }\n"
    "\n"
    "    .ai-benefit-icon-" + ID + " {\n"
    "      width: 26px;\n"
    "      height: 26px;\n"
    "      margin-bottom: 8px;\n"
    "    }\n"
    "\n"
    "    /* Tab 3 -- feature pills: compact 2-up. */\n"
    "    .ai-feature-grid-" + ID + " {\n"
    "      grid-template-columns: repeat(2, 1fr);\n"
    "      gap: 10px;\n"
    "    }\n"
    "\n"
    "    .ai-feature-pill-" + ID + " {\n"
    "      padding: 12px 10px;\n"
    "    }\n"
    "  }\n"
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
            raise SystemExit("Asset not found: %s (block missing in live theme)" % ASSET_KEY)
        raise
    print("fetched live asset: %s (%d bytes)" % (ASSET_KEY, len(live)))

    if PATCH_MARKER in live:
        raise SystemExit("ABORT: live asset already contains the mobile tap-target "
                         "rule (already patched).")

    n = live.count(OLD)
    if n != 1:
        raise SystemExit("EDIT FAILED: expected 1 match of the mobile @media block "
                         "in LIVE asset, got %d (live bytes drifted; aborting)." % n)

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % BACKUP_FILE)

    patched = live.replace(OLD, NEW)

    # sanity: braces still balance and the 2-up grids are in place
    assert patched.count("{") == patched.count("}"), "CSS/Liquid brace imbalance"
    assert patched.count("grid-template-columns: 1fr;") == 0, "a 1-col mobile grid remains"
    assert patched.count("min-height: 44px;") == 1, "tap-target rule missing"
    print("applied mobile edit; new size %d bytes (%+d)" % (len(patched), len(patched) - len(live)))

    if dry:
        i = patched.index("@media screen and (max-width: 749px)")
        print("\n--- patched mobile media query ---\n" + patched[i:i + 2200])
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
