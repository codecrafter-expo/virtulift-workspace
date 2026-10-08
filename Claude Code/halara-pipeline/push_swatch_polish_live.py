"""Swatch polish round 2 (per user's Halara reference):

A. Badges: replace the olive pill (rendered as a clipped arc) with the Halara
   look -- small WHITE rotated label with dark text overlapping the swatch's
   top-right edge ("New"/"FAV" notch effect).
B. Sold-out: full-colour swatch with a clean slash through it (no more 45%%
   dim that read as 'excluded'). Slash clipped inside the circle.
C. Remove my duplicate clamp/expander from the main section entirely --
   the celeste-swatch-expander section owns collapsing.
D. celeste-swatch-expander: per-product max via custom.pdp_swatch_visible_limit
   metafield (fallback: section setting 8) + template reverted 15 -> 8.
   -> 15 applies ONLY to the L'Amour product (via its metafield).
"""
import json
import sys
import urllib.parse
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

RUN_ROOT = hc.OUTPUT.parent
THEME_ID = None  # resolved to role=main at runtime

MAIN_KEY = "sections/shopdev-halara-legging-product-page-new.liquid"
MAIN_MIRROR = "sections__shopdev-halara-legging-product-page-new.liquid"
EXP_KEY = "sections/celeste-swatch-expander.liquid"
EXP_MIRROR = "sections__celeste-swatch-expander.liquid"
TPL_KEY = "templates/product.buy-2-get-1-free.json"

MAIN_MARKER = "rotate(-31deg)"
MAIN_EDITS = [
    # C1: drop my overflow clamp class
    ('{% unless color_available %} is-soldout{% endunless %}'
     '{% if _sw_limit > 0 and forloop.index > _sw_limit %} pdp-swatch-overflow{% endif %} '
     'pdp-color-swatch--{{ swatch_mode }}"',
     '{% unless color_available %} is-soldout{% endunless %} '
     'pdp-color-swatch--{{ swatch_mode }}"'),
    # C2: drop my "+ N more colors" button block
    ("{% if _sw_limit > 0 and _sw_total > _sw_limit %}\n"
     "{%- assign _sw_hidden = _sw_total | minus: _sw_limit -%}\n"
     "<button type=\"button\" class=\"pdp-swatch-more\" data-swatch-more>+ {{ _sw_hidden }} more colors</button>\n"
     "{% endif %}\n",
     ""),
    # A+B: restyle badge + sold-out slash
    (".pdp-color-swatch{position:relative;overflow:visible}\n"
     ".pdp-color-swatch.is-soldout .pdp-swatch-inner{opacity:.45}\n"
     ".pdp-color-swatch.is-soldout::after{content:\"\";position:absolute;left:10%;top:50%;width:80%;height:0;"
     "border-top:1.5px solid #8f8f8f;transform:rotate(-45deg);pointer-events:none}\n"
     ".pdp-swatch-badge{position:absolute;top:-7px;right:-10px;background:#244317;color:#fff;font-size:8px;"
     "font-weight:700;line-height:1;padding:3px 5px;border-radius:8px;letter-spacing:.03em;pointer-events:none;z-index:2}\n"
     ".pdp-color-swatch-grid:not(.pdp-show-all) .pdp-swatch-overflow{display:none}\n"
     ".pdp-swatch-more{background:none;border:0;padding:8px 0 0;font-size:13px;text-decoration:underline;"
     "cursor:pointer;color:#244317;display:block}",
     ".pdp-color-swatch{position:relative;overflow:visible}\n"
     ".pdp-swatch-inner{position:relative;overflow:hidden;display:block}\n"
     "/* sold-out: keep the colour, slash through it (clipped inside the circle) */\n"
     ".pdp-color-swatch.is-soldout .pdp-swatch-inner::after{content:\"\";position:absolute;left:-15%;top:50%;"
     "width:130%;height:0;border-top:1.6px solid rgba(255,255,255,.95);"
     "box-shadow:0 0 0 .6px rgba(90,90,90,.65);transform:rotate(-45deg);pointer-events:none}\n"
     "/* Halara-style corner label: white rotated tag overlapping the top-right edge */\n"
     ".pdp-swatch-badge{position:absolute;top:-3px;right:-7px;transform:rotate(-31deg);background:#fff;"
     "color:#141414;font-size:8px;font-weight:600;line-height:1;padding:2px 4px;letter-spacing:.02em;"
     "pointer-events:none;z-index:2}"),
]

EXP_MARKER = "pdp_swatch_visible_limit"
EXP_EDITS = [
    ('<div class="clx-swatch-expander-config" data-max-visible="{{ section.settings.max_visible | default: 8 }}" hidden></div>',
     '<div class="clx-swatch-expander-config" data-max-visible="'
     '{{ product.metafields.custom.pdp_swatch_visible_limit.value | default: section.settings.max_visible | default: 8 }}" hidden></div>'),
]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=120).read())


def patch_asset(base, token, theme_id, key, mirror, edits, marker, backup_tag, dry):
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme_id, urllib.parse.quote(key)),
                token)["asset"]["value"]
    print("\n== %s (%d bytes)" % (key, len(live)))
    if marker in live:
        print("   already patched -- skip")
        return
    bpath = RUN_ROOT / "theme_live" / "_orig" / mirror.replace(".liquid", ".%s.liquid" % backup_tag)
    bpath.parent.mkdir(parents=True, exist_ok=True)
    bpath.write_text(live, encoding="utf-8")
    patched = live
    for i, (old, new) in enumerate(edits):
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT %d in %s: %d matches for %.70r" % (i, key, n, old))
        patched = patched.replace(old, new)
    assert patched.count("{% if") + patched.count("{%- if") == \
        patched.count("{% endif") + patched.count("{%- endif"), "if balance " + key
    print("   %d edits (%+d bytes)" % (len(edits), len(patched) - len(live)))
    if dry:
        return
    _req(base + "/themes/%s/assets.json" % theme_id, token, "PUT",
         {"asset": {"key": key, "value": patched}})
    (RUN_ROOT / "theme_live" / mirror).write_text(patched, encoding="utf-8")
    print("   PUT live OK")


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    theme = next(t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main")
    print("main theme:", theme["name"], theme["id"])

    patch_asset(base, token, theme["id"], MAIN_KEY, MAIN_MIRROR, MAIN_EDITS, MAIN_MARKER, "PRE_SWATCHPOLISH", dry)
    patch_asset(base, token, theme["id"], EXP_KEY, EXP_MIRROR, EXP_EDITS, EXP_MARKER, "PRE_PERPRODUCT", dry)

    # template: revert global max 15 -> 8
    tpl = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme["id"], urllib.parse.quote(TPL_KEY)),
               token)["asset"]["value"]
    old = '"max_visible": 15'
    if old in tpl:
        assert tpl.count(old) == 1
        if not dry:
            _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
                 {"asset": {"key": TPL_KEY, "value": tpl.replace(old, '"max_visible": 8')}})
        print("template max_visible 15 -> 8 %s" % ("(dry)" if dry else "OK"))
    else:
        print("template already at 8")

    if not dry:
        sp = U.Shopify(shop, token, U.API_VERSION)
        gid = "gid://shopify/Product/7925808660531"
        out = sp.call(U.Q_METASET, {"mf": [{"ownerId": gid, "namespace": "custom",
                                            "key": "pdp_swatch_visible_limit",
                                            "type": "number_integer", "value": "15"}]})["metafieldsSet"]
        print("per-product limit=15 metafield:", out["userErrors"] or "OK")
    print("\nDONE%s" % (" (dry-run)" if dry else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
