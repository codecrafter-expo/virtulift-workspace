"""Price row upgrade (L'Amour PDP + template-wide layout):

1. Discount %% in bright red to the right of the strikethrough compare-at
   (computed from the variant's real prices -> -56%% at 39.95/89.99).
2. The promo pill moves INLINE to the right of the %% (desktop + mobile),
   replacing its old standalone row; text stays metafield-driven
   (custom.pdp_promo_text -> "Buy 2, Get 3 Free" on this product).
3. Variant-change JS patched the same way (it rebuilds the price row html).

Anchored edits, backup, balance-check, PUT, mirror sync. Idempotent.
"""
import json
import sys
import urllib.parse
import urllib.request

import halara_common as hc
import upload_shopify_draft as U

KEY = "sections/shopdev-halara-legging-product-page-new.liquid"
MIRROR = "sections__shopdev-halara-legging-product-page-new.liquid"
RUN_ROOT = hc.OUTPUT.parent
MARKER = "pdp-discount-pct"

PILL = ('{% if mf_promo_text != blank %}<a href="{{ mf_promo_collection.url | default: \'#\' }}" '
        'class="pdp-promo-pill pdp-inline-promo-pill"><span class="pdp-promo-text">{{ mf_promo_text }}</span>'
        '<span class="pdp-promo-arrow" aria-hidden="true">&rsaquo;</span></a>{% endif %}')

PCT = ('{%- assign _dpct = current_variant.compare_at_price | minus: current_variant.price '
       '| times: 100.0 | divided_by: current_variant.compare_at_price | round -%}\n'
       '<span class="pdp-discount-pct">-{{ _dpct }}%</span>\n')

EDITS = [
    # E1: desktop product_price block -- % + pill after compare-at
    ('<span class="pdp-sale-price">{{ current_variant.price | money }}</span>\n'
     '{% if block.settings.show_compare_price %}\n'
     '<span class="pdp-compare-price">{{ current_variant.compare_at_price | money }}</span>\n'
     '{% endif %}',
     '<span class="pdp-sale-price">{{ current_variant.price | money }}</span>\n'
     '{% if block.settings.show_compare_price %}\n'
     '<span class="pdp-compare-price">{{ current_variant.compare_at_price | money }}</span>\n'
     + PCT + PILL + '\n{% endif %}'),
    # E2: mobile summary price -- same
    ('<span class="pdp-sale-price">{{ current_variant.price | money }}</span>\n'
     '<span class="pdp-compare-price">{{ current_variant.compare_at_price | money }}</span>',
     '<span class="pdp-sale-price">{{ current_variant.price | money }}</span>\n'
     '<span class="pdp-compare-price">{{ current_variant.compare_at_price | money }}</span>\n'
     + PCT + PILL),
    # E3a: JS -- inline promo html constant before the price-display loop
    ("sectionRoot.querySelectorAll('.pdp-price-display').forEach(function(priceDisplay) {",
     "var pdpInlinePromoHtml = {% capture _ipp %}" + PILL + "{% endcapture %}{{ _ipp | strip | json }};\n"
     "sectionRoot.querySelectorAll('.pdp-price-display').forEach(function(priceDisplay) {"),
    # E3b: JS -- append % + pill when rebuilding
    ("priceHtml += '<span class=\"pdp-compare-price\">' + formatMoney(variant.compare_at_price) + '</span>';",
     "priceHtml += '<span class=\"pdp-compare-price\">' + formatMoney(variant.compare_at_price) + '</span>';\n"
     "priceHtml += '<span class=\"pdp-discount-pct\">-' + Math.round((variant.compare_at_price - variant.price) * 100 / variant.compare_at_price) + '%</span>';\n"
     "priceHtml += pdpInlinePromoHtml;"),
    # E4: suppress the standalone desktop promo block (moved inline)
    ('{% if promo_text != blank %}\n'
     '<div class="main-product__block pdp-product-promo-block pdp-mobile-header-duplicate" {{ block.shopify_attributes }}>',
     '{% if false %}\n'
     '<div class="main-product__block pdp-product-promo-block pdp-mobile-header-duplicate" {{ block.shopify_attributes }}>'),
    # E5: suppress the standalone mobile promo pill (moved inline)
    ('{% if mobile_promo_text != blank %}\n{% if mobile_promo_url != blank %}\n'
     '<a href="{{ mobile_promo_url }}" class="pdp-promo-pill pdp-mobile-promo-pill">',
     '{% if false %}\n{% if mobile_promo_url != blank %}\n'
     '<a href="{{ mobile_promo_url }}" class="pdp-promo-pill pdp-mobile-promo-pill">'),
    # E6: CSS
    ('letter-spacing:normal;white-space:nowrap;pointer-events:none;z-index:9}',
     'letter-spacing:normal;white-space:nowrap;pointer-events:none;z-index:9}\n'
     '.pdp-discount-pct{color:#F01E1E;font-size:13px;font-weight:700;margin-left:2px;vertical-align:baseline;white-space:nowrap}\n'
     '.pdp-inline-promo-pill{margin-left:10px;vertical-align:middle;display:inline-flex;align-items:center}\n'
     '.pdp-price-display{display:flex;align-items:center;flex-wrap:wrap;column-gap:6px}'),
]


def _req(url, token, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = {"X-Shopify-Access-Token": token, "Content-Type": "application/json"}
    return json.loads(urllib.request.urlopen(
        urllib.request.Request(url, data=data, headers=h, method=method), timeout=120).read())


def main(argv):
    dry = "--dry-run" in argv
    shop, token = hc.require_env("SHOPIFY_SHOP", "SHOPIFY_ADMIN_TOKEN")
    base = "https://%s/admin/api/%s" % (shop, U.API_VERSION)
    theme = next(t for t in _req(base + "/themes.json", token)["themes"] if t["role"] == "main")
    print("main theme:", theme["name"], theme["id"])
    live = _req(base + "/themes/%s/assets.json?asset[key]=%s" % (theme["id"], urllib.parse.quote(KEY)),
                token)["asset"]["value"]
    print("fetched (%d bytes)" % len(live))
    if MARKER in live:
        raise SystemExit("ABORT: already patched.")
    backup = RUN_ROOT / "theme_live" / "_orig" / MIRROR.replace(".liquid", ".PRE_PRICEPCT.liquid")
    backup.write_text(live, encoding="utf-8")
    patched = live
    for i, (old, new) in enumerate(EDITS):
        n = patched.count(old)
        if n != 1:
            raise SystemExit("EDIT %d: %d matches for %.80r" % (i, n, old))
        patched = patched.replace(old, new)
    assert patched.count("{% if") + patched.count("{%- if") == \
        patched.count("{% endif") + patched.count("{%- endif"), "if/endif unbalanced"
    assert patched.count("{% capture") == patched.count("{% endcapture"), "capture unbalanced"
    print("applied %d edits (%+d bytes)" % (len(EDITS), len(patched) - len(live)))
    if dry:
        print("[dry-run]")
        return
    _req(base + "/themes/%s/assets.json" % theme["id"], token, "PUT",
         {"asset": {"key": KEY, "value": patched}})
    (RUN_ROOT / "theme_live" / MIRROR).write_text(patched, encoding="utf-8")
    print("PUT live OK + mirror synced. Revert ->", backup)

    sp = U.Shopify(shop, token, U.API_VERSION)
    gid = "gid://shopify/Product/7925808660531"
    out = sp.call(U.Q_METASET, {"mf": [{"ownerId": gid, "namespace": "custom",
                                        "key": "pdp_promo_text",
                                        "type": "single_line_text_field",
                                        "value": "Buy 2, Get 3 Free"}]})["metafieldsSet"]
    print("pdp_promo_text -> 'Buy 2, Get 3 Free':", out["userErrors"] or "OK")


if __name__ == "__main__":
    main(sys.argv[1:])
