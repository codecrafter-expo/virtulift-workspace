"""Build the isolated V4 draft from the captured V3 template; no network writes."""
from pathlib import Path
import json, re, hashlib

ROOT = Path(__file__).resolve().parent
BEFORE, AFTER = ROOT / "before", ROOT / "after"
PLAN = ROOT.parents[1] / "leggings-ad-library/scripts/landing-copy-snapshot/copy-plan.json"

def save(name, text):
    p = AFTER / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")

def once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new, 1)

source = (BEFORE / "sections/clx-square-pdp.liquid").read_text(encoding="utf-8")
# Use the original media renderer, styling and native gallery controls.
# The new chooser has no cart mutation path and intentionally cannot take orders.
source = once(source, "{{ 'pdp-size-chart-v2.css' | asset_url | stylesheet_tag }}",
              "")
source = once(source, "{{ 'pdp-size-chart-v2.js' | asset_url | script_tag }}", "")
source = once(source, "{% render 'celeste-pdp-new-styles', section: section %}",
              "{% render 'celeste-pdp-new-styles', section: section %}\n"
              "<aside class=\"v4-review-note\" role=\"note\"><b>V4 · Draft for review</b>"
              "<span>Approved copy and two-pair layout. V3 sample imagery, colors, sizes and existing review displays are retained for this preview; supplier matching and checkout remain pending. Ordering is disabled.</span></aside>")
# No old manufacturer's model measurements or unsupported graphic claims.
source = source.replace("{%- render 'bsc-model-note', product: selected_product -%}", "")
source = source.replace("{% for media in selected_product.media %}",
    "{% for media in selected_product.media %}\n{% if media.alt contains 'No roll' or media.alt contains 'no slip' %}{% continue %}{% endif %}")
# Move the one hero into the purchase column, following the gallery on mobile.
start = source.index('<div class="clx-sq-hero')
endmark = "\n{%- endif -%}\n\n</div>\n<div class=\"{{ info_class }}"
end = source.index(endmark, start)
hero = source[start:end]
source = source[:start] + source[end:]
source = once(source, '<div class="m-product-info--wrapper">',
              '<div class="m-product-info--wrapper">\n' + hero)
# Remove old shared-size pair logic, all native checkout markup is removed from block_order.
start = source.index("{%- if section.settings.sq_pair_place != 'hero' -%}{{ sq_pair_html }}{%- endif -%}")
end = source.index("</script>", source.index("<script data-clx-pair-js>", start)) + len("</script>")
source = source[:start] + "{% render 'clx-v4-chooser', section: section, selected_product: selected_product %}" + source[end:]
# Keep native color controls as a gallery bridge, hidden from shoppers and tab order.
source = source.replace('class="main-product__block pdp-option-block pdp-color-option-block ',
    'hidden aria-hidden="true" class="main-product__block pdp-option-block pdp-color-option-block ')
source = once(source, "{%- render 'clx-square-pdp-styles', focus: section.settings.sq_focus -%}",
    "{%- render 'clx-square-pdp-v4-styles', focus: section.settings.sq_focus -%}\n"
    "{{ 'clx-v4-shell.css' | asset_url | stylesheet_tag }}")
# Draft display availability is not inventory. There are no purchase forms in this V4 template.
source = once(source, "var variants = JSON.parse(variantJsonEl.textContent);",
              "var variants = JSON.parse(variantJsonEl.textContent);\n"
              "// Preview only: existence drives gallery choices, not sale availability.\n"
              "variants.forEach(function(v){ v.available = true; });")
# Avoid falling back to the inherited supplier description when a copy field is empty.
source = once(source,
    "{%- if sq_body == blank -%}\n{%- assign sq_body = selected_product.metafields.descriptors.short_description.value | default: selected_product.metafields.custom.pdp_ai_summary.value -%}\n{%- endif -%}", "")
schema_match = re.search(r"{% schema %}([\s\S]*?){% endschema %}", source)
schema = json.loads(schema_match.group(1))
schema["name"] = "V4 approved copy hero"
schema["class"] += " clx-v4"
schema["presets"] = [{"name": "V4 approved copy hero"}]
source = source[:schema_match.start(1)] + json.dumps(schema, ensure_ascii=False) + source[schema_match.end(1):]
save("sections/clx-square-pdp-v4.liquid", source)

template = json.loads(re.sub(r"/\*[\s\S]*?\*/", "", (BEFORE / "templates/product.square-hero-v3.json").read_text(encoding="utf-8")))
main = template["sections"]["clx_square_pdp_main"]
main["type"] = "clx-square-pdp-v4"
main["name"] = "V4 · Approved copy & chooser"
s = main["settings"]
s.update({
    "product_selector": "ultrasculpt-high-waisted-tummy-control-leggings-v4-0",
    "product_title": "UltraSculpt Tummy-Control Leggings",
    "sq_eyebrow": "Celeste L'Amour · UltraSculpt Tummy-Control Leggings",
    "sq_title_override": "A smoother silhouette. Comfort you can live in.",
    "sq_title_accent": "A smoother silhouette.",
    "sq_title_one_line": False,
    "sq_subhead": "",
    "sq_promise": "",
    "sq_body": "Strong tummy shaping, a soft, stretchy feel, and side pockets for everyday essentials. Your flattering fit for walks, errands, and whatever comes next.",
    "sq_body_words": 0, "sq_desktop_show": True,
    "sq_promo_offer": "Buy 1, get 1 free · Two pairs for $49.95",
    "sq_promo_perk": "", "sq_promo_tail": "", "sq_promo_ends_at": "",
    "sq_pair_show": False, "sq_browse_show": False,
    "sq_ship_show": False, "sq_installments": "",
    "use_sticky_atc": False, "use_sticky_atc_on_mobile": False,
    "enable_dynamic_checkout": False, "enable_size_chart_modal": False,
    "shop_look_enable": False, "enable_history_state": False,
    "max_product_images": 6,
})
benefits = [
    ("sq_benefit_shape", "Tummy shaping", "waist"),
    ("sq_benefit_fit", "Soft stretch", "feather"),
    ("sq_benefit_squat", "Opaque coverage", "check"),
    ("sq_benefit_pockets", "Two side pockets", "pocket"),
]
keep = []
for key, wording, icon in benefits:
    main["blocks"][key]["settings"].update(text=wording, proof="", icon_name=icon)
    keep.append(key)
keep += ["color_selector_6kcphi"]
main["blocks"] = {key: main["blocks"][key] for key in keep}
main["block_order"] = keep
reviews = template["sections"]["celeste_product_reviews_KJRLBg"]
# Preserve the existing count/settings as requested; remove fit-percent assertion only.
reviews["settings"]["show_fit_bars"] = False
template = {
    "layout": "theme-v4",
    "sections": {
        "clx_square_pdp_main": main,
        "v4_story": {"type": "clx-v4-story", "settings": {}},
        "celeste_product_reviews_KJRLBg": reviews,
    },
    "order": ["clx_square_pdp_main", "v4_story", "celeste_product_reviews_KJRLBg"]
}
save("templates/product.square-hero-v4.json", json.dumps(template, ensure_ascii=False, indent=2) + "\n")

# Dedicated layout keeps every shared original file unchanged.
layout = (BEFORE / "layout/theme.liquid").read_text(encoding="utf-8")
layout = once(layout, "square-hero-v2,square-hero-v3'", "square-hero-v2,square-hero-v3,square-hero-v4'")
# V4 uses the same store header without the separate general promo ticker.
layout = once(layout, "{%- assign hl_layout_header = false -%}", "{%- assign hl_layout_header = true -%}")
layout = once(layout, "{%- render 'hl-header', announcement: true -%}", "{%- render 'hl-header', announcement: false -%}")
layout = once(layout, "<meta charset=\"utf-8\">", '<meta charset="utf-8">\n    <meta name="robots" content="noindex,nofollow">')
# The review-only layout must not adjust a real shopper's cart or open acquisition overlays.
gift = re.search(r"<script>\s*\(function \(\) \{\s*// NOT a theme setting:[\s\S]*?</script>", layout)
assert gift and "GIFT_MIN" in gift.group()
layout = layout[:gift.start()] + "<!-- V4 review: inherited cart sweep omitted. -->" + layout[gift.end():]
for snippet in ("celeste-capture", "justuno-embed", "hl-bag-router"):
    layout = layout.replace("{%- render '" + snippet + "' -%}", "")
layout = layout.replace("{%- section 'hl-drawer' -%}", "")
save("layout/theme-v4.liquid", layout)
styles = (BEFORE / "snippets/clx-square-pdp-styles.liquid").read_text(encoding="utf-8")
square_start = styles.index("body.hl-pdp-page #MainContent .shopdev.clx-sqp .pdp-image-grid")
square_end = styles.index("/* square thumbnails", square_start)
styles = styles[:square_start] + "@media(max-width:1023px){\n" + styles[square_start:square_end] + "}\n" + styles[square_end:]
save("snippets/clx-square-pdp-v4-styles.liquid", styles)

save("assets/clx-v4-shell.css", """
.v4-review-note{padding:11px 24px;background:#f4f1e9;border-bottom:1px solid #ddd6c7;color:#5c523c;font:12px/1.5 Arial,sans-serif;display:flex;gap:14px;align-items:baseline}
.v4-review-note b{white-space:nowrap}.v4-review-note span{max-width:1050px}
.clx-v4 .pdp-color-option-block[hidden]{display:none!important}
.clx-v4 .clx-sq-hero{display:block!important;padding:0 0 20px!important;margin:0!important}
.clx-v4 .clx-sq-title{font-size:clamp(28px,2.5vw,42px)!important;line-height:1.12!important;font-weight:600!important;white-space:normal!important;letter-spacing:-.025em!important}
.clx-v4 .clx-sq-title .clx-sq-t2{display:block;font:inherit!important;color:#244317!important}
.clx-v4 .clx-sq-eyebrow{font:600 12px/1.5 Arial,sans-serif!important;letter-spacing:.04em!important;text-transform:none!important;margin:12px 0!important}
.clx-v4 .clx-sq-copy{font:400 15px/1.6 Arial,sans-serif!important;margin:14px 0!important}
.clx-v4 .clx-sq-benefits{display:grid!important;grid-template-columns:1fr 1fr;gap:10px!important;margin-top:18px!important}
.clx-v4 .clx-sq-benefit{font:500 13px/1.4 Arial,sans-serif!important}
.clx-v4 .pdp-info-panel{padding-top:24px!important}
.clx-v4 .pdp-model-note,.clx-v4 .bsc-model-note{display:none!important}
.template-product:has(.clx-v4) .cr-fit-card{display:none!important}
.clx-v4 .clx-sq-stars-row{margin-bottom:16px!important}
.clx-v4 .clx-annc__msg{font-size:13px}
@media(max-width:1023px){.v4-review-note{padding:10px 16px;display:block;font-size:11px}.v4-review-note b{display:block;margin-bottom:3px}.clx-v4 .pdp-info-panel{padding:22px 20px 12px!important}.clx-v4 .clx-sq-title{font-size:30px!important}.clx-v4 .clx-sq-copy{font-size:14px!important}.clx-v4 .clx-annc__msg{font-size:12px}}
""".strip() + "\n")
manifest = {str(p.relative_to(AFTER)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in AFTER.rglob("*") if p.is_file()}
(ROOT / "build-manifest.json").write_text(json.dumps({"template": "square-hero-v4", "themeId": "146535022643", "productId": "8021658697779", "files": manifest}, indent=2), encoding="utf-8")
print(json.dumps({"built": len(manifest), "files": list(manifest)}))
