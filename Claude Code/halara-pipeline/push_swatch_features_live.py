"""Swatch features for the main PDP section (safe anchored-edit deploy):

1. Sold-out look: colors whose variants are ALL unavailable render dimmed with
   a diagonal slash (driven by real variant availability -- no hardcoded colors).
2. Badge pills on swatches from custom.pdp_swatch_badges (json {label: text}),
   e.g. FAV / New. Only renders when the metafield exists.
3. Visible-limit + expander: custom.pdp_swatch_visible_limit (int) caps the
   grid; a "+ N more colors" button (auto-computed N) expands/collapses.

All three are metafield/availability driven -> zero change on products without
them. Backup: _orig/...PRE_SWATCHFEAT.liquid. Idempotent (marker-guarded).
"""
import json
import sys
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

ASSET_KEY = "sections/shopdev-halara-legging-product-page-new.liquid"
MIRROR = "sections__shopdev-halara-legging-product-page-new.liquid"
RUN_ROOT = hc.OUTPUT.parent
MARKER = "pdp_swatch_badges"

E1_OLD = ('<div class="pdp-color-swatch-grid" role="list" aria-label="{{ option.name | escape }}">\n'
          '{% for value in option.values %}')
E1_NEW = ('{%- assign _sw_badges = selected_product.metafields.custom.pdp_swatch_badges.value -%}\n'
          '{%- assign _sw_limit = selected_product.metafields.custom.pdp_swatch_visible_limit.value | default: 0 | plus: 0 -%}\n'
          '{%- assign _sw_total = option.values | size -%}\n'
          '<div class="pdp-color-swatch-grid" role="list" aria-label="{{ option.name | escape }}">\n'
          '{% for value in option.values %}')

E2_OLD = "{%- assign swatch_key = value | handleize -%}"
E2_NEW = ("{%- assign swatch_key = value | handleize -%}\n"
          "{%- assign color_available = false -%}\n"
          "{%- for _av in selected_product.variants -%}\n"
          "{%- if _av.options[color_option_index] == value and _av.available -%}"
          "{%- assign color_available = true -%}{%- break -%}{%- endif -%}\n"
          "{%- endfor -%}\n"
          "{%- assign _bdg = '' -%}\n"
          "{%- if _sw_badges -%}{%- assign _bdg = _sw_badges[value] | default: '' -%}{%- endif -%}")

E3_OLD = ('class="pdp-color-swatch pdp-option-selector {% if is_current %}active is-selected{% endif %} '
          'pdp-color-swatch--{{ swatch_mode }}"')
E3_NEW = ('class="pdp-color-swatch pdp-option-selector {% if is_current %}active is-selected{% endif %}'
          '{% unless color_available %} is-soldout{% endunless %}'
          '{% if _sw_limit > 0 and forloop.index > _sw_limit %} pdp-swatch-overflow{% endif %} '
          'pdp-color-swatch--{{ swatch_mode }}"')

E4_OLD = 'aria-label="Select {{ value }}"'
E4_NEW = 'aria-label="Select {{ value }}{% unless color_available %} (sold out){% endunless %}"'

E5_OLD = ("></span>\n"
          "</button>\n"
          "{% endfor %}\n"
          "</div>")
E5_NEW = ("></span>\n"
          "{% if _bdg != blank %}<span class=\"pdp-swatch-badge\">{{ _bdg }}</span>{% endif %}\n"
          "</button>\n"
          "{% endfor %}\n"
          "</div>\n"
          "{% if _sw_limit > 0 and _sw_total > _sw_limit %}\n"
          "{%- assign _sw_hidden = _sw_total | minus: _sw_limit -%}\n"
          "<button type=\"button\" class=\"pdp-swatch-more\" data-swatch-more>+ {{ _sw_hidden }} more colors</button>\n"
          "{% endif %}\n"
          "<style>\n"
          ".pdp-color-swatch{position:relative;overflow:visible}\n"
          ".pdp-color-swatch.is-soldout .pdp-swatch-inner{opacity:.45}\n"
          ".pdp-color-swatch.is-soldout::after{content:\"\";position:absolute;left:10%;top:50%;width:80%;height:0;"
          "border-top:1.5px solid #8f8f8f;transform:rotate(-45deg);pointer-events:none}\n"
          ".pdp-swatch-badge{position:absolute;top:-7px;right:-10px;background:#244317;color:#fff;font-size:8px;"
          "font-weight:700;line-height:1;padding:3px 5px;border-radius:8px;letter-spacing:.03em;pointer-events:none;z-index:2}\n"
          ".pdp-color-swatch-grid:not(.pdp-show-all) .pdp-swatch-overflow{display:none}\n"
          ".pdp-swatch-more{background:none;border:0;padding:8px 0 0;font-size:13px;text-decoration:underline;"
          "cursor:pointer;color:#244317;display:block}\n"
          "</style>\n"
          "<script>\n"
          "(function(){\n"
          "  document.querySelectorAll('[data-swatch-more]').forEach(function(btn){\n"
          "    if(btn.dataset.wired)return; btn.dataset.wired='1';\n"
          "    btn.setAttribute('data-more-text',btn.textContent);\n"
          "    btn.addEventListener('click',function(){\n"
          "      var grid=btn.parentElement.querySelector('.pdp-color-swatch-grid');\n"
          "      if(!grid)return;\n"
          "      var open=grid.classList.toggle('pdp-show-all');\n"
          "      btn.textContent=open?'Show fewer colors':btn.getAttribute('data-more-text');\n"
          "    });\n"
          "  });\n"
          "})();\n"
          "</script>")

EDITS = [(E1_OLD, E1_NEW), (E2_OLD, E2_NEW), (E3_OLD, E3_NEW), (E4_OLD, E4_NEW), (E5_OLD, E5_NEW)]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=120).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    mt = next(t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main")
    print("main theme:", mt["name"], mt["id"])
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (mt["id"], ASSET_KEY),
                token)["asset"]["value"]
    print("fetched %s (%d bytes)" % (ASSET_KEY, len(live)))
    if MARKER in live:
        raise SystemExit("ABORT: already patched.")
    backup = RUN_ROOT / "theme_live" / "_orig" / MIRROR.replace(".liquid", ".PRE_SWATCHFEAT.liquid")
    backup.parent.mkdir(parents=True, exist_ok=True)
    backup.write_text(live, encoding="utf-8")
    patched = live
    for i, (old, new) in enumerate(EDITS):
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT %d: expected 1 match, got %d for %.70r" % (i, n, old))
        patched = patched.replace(old, new)
    assert patched.count("{% if") + patched.count("{%- if") == \
        patched.count("{% endif") + patched.count("{%- endif"), "if/endif unbalanced"
    assert patched.count("{% unless") + patched.count("{%- unless") == \
        patched.count("{% endunless") + patched.count("{%- endunless"), "unless unbalanced"
    print("applied %d edits (%+d bytes)" % (len(EDITS), len(patched) - len(live)))
    if dry:
        print("[dry-run] not pushed")
        return
    _req(base + "/themes/%s/assets.json" % mt["id"], token, "PUT",
         {"asset": {"key": ASSET_KEY, "value": patched}})
    (RUN_ROOT / "theme_live" / MIRROR).write_text(patched, encoding="utf-8")
    print("PUT live OK + mirror synced. Revert ->", backup)


if __name__ == "__main__":
    main(sys.argv[1:])
