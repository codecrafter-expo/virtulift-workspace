"""Push the Product-Highlights dynamic-fallback fix to the LIVE main theme's
blocks/ai_gen_block_cab90a9.liquid asset.

Safe-by-design (mirrors push_section_live.py): GET the CURRENT live asset, assert
the two pre-edit fragments are present exactly once (proves the live bytes match
our base -- aborts on drift), back up the pristine live content, apply the same
two surgical edits to THAT live content, PUT, and sync the repo mirror.

Edits (idempotent -- aborts if already applied):
  A. Highlight-card overlay renders only when the card has title/description text
     -> image-only fallback cards (own gallery) show no empty gradient box.
  B. When pdp_highlight_cards is absent, fall back to the product's OWN media
     (image-only) instead of the static block.settings leggings cards.

Usage:
    PYTHONUTF8=1 python push_block_highlights_live.py --dry-run
    PYTHONUTF8=1 python push_block_highlights_live.py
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
BACKUP_FILE = BACKUP_DIR / "blocks__ai_gen_block_cab90a9.PRE_HIGHLIGHTS.liquid"

PATCH_MARKER = "{%- if card.title != blank or card.description != blank -%}"

OLD_A = (
    "                    {%- endif -%}\n"
    "                    <div class=\"ai-card-overlay-{{ ai_gen_id }}\">\n"
    "                      <h4 class=\"ai-card-title-{{ ai_gen_id }}\">{{ card.title }}</h4>\n"
    "                      <p class=\"ai-card-description-{{ ai_gen_id }}\">{{ card.description }}</p>\n"
    "                    </div>\n"
    "                  </div>\n"
    "                {%- endfor -%}"
)
NEW_A = (
    "                    {%- endif -%}\n"
    "                    {%- if card.title != blank or card.description != blank -%}\n"
    "                    <div class=\"ai-card-overlay-{{ ai_gen_id }}\">\n"
    "                      {%- if card.title != blank -%}<h4 class=\"ai-card-title-{{ ai_gen_id }}\">{{ card.title }}</h4>{%- endif -%}\n"
    "                      {%- if card.description != blank -%}<p class=\"ai-card-description-{{ ai_gen_id }}\">{{ card.description }}</p>{%- endif -%}\n"
    "                    </div>\n"
    "                    {%- endif -%}\n"
    "                  </div>\n"
    "                {%- endfor -%}"
)

OLD_B = (
    "              {%- else -%}\n"
    "              <div class=\"ai-image-card-{{ ai_gen_id }}\">\n"
    "                {% if block.settings.card1_image %}\n"
    "                  <img src=\"{{ block.settings.card1_image | image_url: width: 600 }}\" alt=\"{{ block.settings.card1_title }}\" loading=\"lazy\" width=\"600\" height=\"800\">\n"
    "                {% else %}\n"
    "                  <div class=\"ai-image-card-placeholder-{{ ai_gen_id }}\">\n"
    "                    {{ 'image' | placeholder_svg_tag }}\n"
    "                  </div>\n"
    "                {% endif %}\n"
    "                <div class=\"ai-card-overlay-{{ ai_gen_id }}\">\n"
    "                  <h4 class=\"ai-card-title-{{ ai_gen_id }}\">{{ block.settings.card1_title }}</h4>\n"
    "                  <p class=\"ai-card-description-{{ ai_gen_id }}\">{{ block.settings.card1_description }}</p>\n"
    "                </div>\n"
    "              </div>\n"
    "\n"
    "              <div class=\"ai-image-card-{{ ai_gen_id }}\">\n"
    "                {% if block.settings.card2_image %}\n"
    "                  <img src=\"{{ block.settings.card2_image | image_url: width: 600 }}\" alt=\"{{ block.settings.card2_title }}\" loading=\"lazy\" width=\"600\" height=\"800\">\n"
    "                {% else %}\n"
    "                  <div class=\"ai-image-card-placeholder-{{ ai_gen_id }}\">\n"
    "                    {{ 'image' | placeholder_svg_tag }}\n"
    "                  </div>\n"
    "                {% endif %}\n"
    "                <div class=\"ai-card-overlay-{{ ai_gen_id }}\">\n"
    "                  <h4 class=\"ai-card-title-{{ ai_gen_id }}\">{{ block.settings.card2_title }}</h4>\n"
    "                  <p class=\"ai-card-description-{{ ai_gen_id }}\">{{ block.settings.card2_description }}</p>\n"
    "                </div>\n"
    "              </div>\n"
    "\n"
    "              <div class=\"ai-image-card-{{ ai_gen_id }}\">\n"
    "                {% if block.settings.card3_image %}\n"
    "                  <img src=\"{{ block.settings.card3_image | image_url: width: 600 }}\" alt=\"{{ block.settings.card3_title }}\" loading=\"lazy\" width=\"600\" height=\"800\">\n"
    "                {% else %}\n"
    "                  <div class=\"ai-image-card-placeholder-{{ ai_gen_id }}\">\n"
    "                    {{ 'image' | placeholder_svg_tag }}\n"
    "                  </div>\n"
    "                {% endif %}\n"
    "                <div class=\"ai-card-overlay-{{ ai_gen_id }}\">\n"
    "                  <h4 class=\"ai-card-title-{{ ai_gen_id }}\">{{ block.settings.card3_title }}</h4>\n"
    "                  <p class=\"ai-card-description-{{ ai_gen_id }}\">{{ block.settings.card3_description }}</p>\n"
    "                </div>\n"
    "              </div>\n"
    "\n"
    "              <div class=\"ai-image-card-{{ ai_gen_id }}\">\n"
    "                {% if block.settings.card4_image %}\n"
    "                  <img src=\"{{ block.settings.card4_image | image_url: width: 600 }}\" alt=\"{{ block.settings.card4_title }}\" loading=\"lazy\" width=\"600\" height=\"800\">\n"
    "                {% else %}\n"
    "                  <div class=\"ai-image-card-placeholder-{{ ai_gen_id }}\">\n"
    "                    {{ 'image' | placeholder_svg_tag }}\n"
    "                  </div>\n"
    "                {% endif %}\n"
    "                <div class=\"ai-card-overlay-{{ ai_gen_id }}\">\n"
    "                  <h4 class=\"ai-card-title-{{ ai_gen_id }}\">{{ block.settings.card4_title }}</h4>\n"
    "                  <p class=\"ai-card-description-{{ ai_gen_id }}\">{{ block.settings.card4_description }}</p>\n"
    "                </div>\n"
    "              </div>\n"
    "              {%- endif -%}"
)
NEW_B = (
    "              {%- else -%}\n"
    "                {%- comment -%}\n"
    "                  No pdp_highlight_cards metafield for this product. Fail safe to\n"
    "                  the product's OWN media (image-only, no overlay) rather than the\n"
    "                  static block.settings leggings copy, which is wrong on any other\n"
    "                  product. block.settings.card* remain theme-editor defaults only.\n"
    "                {%- endcomment -%}\n"
    "                {%- for image in _pdp.images limit: 4 -%}\n"
    "                  <div class=\"ai-image-card-{{ ai_gen_id }}\">\n"
    "                    <img src=\"{{ image | image_url: width: 600 }}\" alt=\"{{ image.alt | default: _pdp.title }}\" loading=\"lazy\" width=\"600\" height=\"800\">\n"
    "                  </div>\n"
    "                {%- endfor -%}\n"
    "              {%- endif -%}"
)


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def _replace_once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit("EDIT FAILED (%s): expected 1 match in LIVE asset, got %d "
                         "(live bytes drifted from base; aborting)" % (label, n))
    return src.replace(old, new)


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
        raise SystemExit("ABORT: live asset already contains the highlight-overlay "
                         "conditional (already patched).")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_FILE.write_text(live, encoding="utf-8")
    print("backed up pristine live -> %s" % BACKUP_FILE)

    patched = _replace_once(live, OLD_A, NEW_A, "A: overlay conditional")
    patched = _replace_once(patched, OLD_B, NEW_B, "B: own-media fallback")

    # sanity: liquid control-flow stays balanced and the static cards are gone
    assert patched.count("{%- if") + patched.count("{% if") == \
        patched.count("{%- endif") + patched.count("{% endif"), "if/endif unbalanced"
    assert patched.count("{%- for") + patched.count("{% for") == \
        patched.count("{%- endfor") + patched.count("{% endfor"), "for/endfor unbalanced"
    assert "block.settings.card1_title" not in patched, "static card1 still present"
    assert patched.count("_pdp.images limit: 4") == 1, "fallback loop missing"
    print("applied 2 edits; new size %d bytes (%+d)" % (len(patched), len(patched) - len(live)))

    if dry:
        i = patched.index("ai-card-grid")
        print("\n--- patched card-grid region ---\n" + patched[i:i + 1700])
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
