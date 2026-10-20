# -*- coding: utf-8 -*-
"""Build the square-hero PDP from the live Halara PDP, without touching the live files.

Inputs  : pull/146022301747/...   (read-only copies of MAIN)
Outputs : build/sections/clx-square-pdp.liquid
          build/snippets/clx-square-pdp-styles.liquid
          build/templates/product.square-hero.json
          build/layout/theme.liquid

Nothing here writes to Shopify. push.py does that, to an UNPUBLISHED theme only.
"""
import io, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "pull", "146022301747")
OUT = os.path.join(HERE, "build")
SUFFIX = "square-hero"
SECTION = "clx-square-pdp"
STYLES = "clx-square-pdp-styles"


def read(p):
    return io.open(p, encoding="utf-8").read()


def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="\n").write(text)
    print("  %8d  %s" % (len(text.encode("utf-8")), rel))


# ---------------------------------------------------------------- 1. the section
lines = read(os.path.join(SRC, "sections", "shopdev-halara-legging-product-page-new.liquid")).split("\n")

# cut the brand / title / price / rating strip that sits ABOVE the gallery
start = next(i for i, l in enumerate(lines) if l.startswith('<div class="pdp-mobile-summary"'))
shell = next(i for i, l in enumerate(lines)
             if l.startswith('<div class="px-[24px] {{ wrapper_class }} pdp-product-shell"'))
assert lines[shell - 1].strip() == "</div>", "unexpected line before the product shell: %r" % lines[shell - 1]
assert shell - start == 59, "mobile summary is %d lines, expected 59" % (shell - start)
lines = lines[:start] + lines[shell:]

# put the hero copy under the thumbnail rail: before the </div> that closes .pdp-media-panel
info = next(i for i, l in enumerate(lines)
            if l.startswith('<div class="{{ info_class }}') and "pdp-info-panel" in l)
assert lines[info - 1].strip() == "</div>", "unexpected line before the info panel: %r" % lines[info - 1]
hero = read(os.path.join(HERE, "src", "hero_copy.liquid")).rstrip("\n").split("\n")
lines = lines[:info - 1] + hero + lines[info - 1:]

# the announcement bar is the first thing in the section, above the breadcrumbs and the
# gallery, so it reads as a bar across the top of the page rather than a card in the flow
CRUMBS = '<div class="pdp-breadcrumbs-wrap pdp-desktop-breadcrumbs">'
assert lines.count(CRUMBS) == 1, "expected exactly one breadcrumb wrapper"
_c = lines.index(CRUMBS)
annc = read(os.path.join(HERE, "src", "promo_banner.liquid")).rstrip("\n").split("\n")
annc_js = read(os.path.join(HERE, "src", "promo_script.liquid")).rstrip("\n").split("\n")
lines = lines[:_c] + annc + annc_js + lines[_c:]

# the two colour pickers replace the theme's colour block, which is the first block in the
# info panel - so they land immediately above Length and Size without moving anything
COLOUR = "{%- when 'color_selector' -%}"
assert lines.count(COLOUR) == 1, "expected exactly one color_selector branch"
_s = lines.index(COLOUR)
pair = read(os.path.join(HERE, "src", "pair_picker.liquid")).rstrip("\n").split("\n")
pair_js = read(os.path.join(HERE, "src", "pair_script.liquid")).rstrip("\n").split("\n")
lines = lines[:_s + 1] + pair + pair_js + lines[_s + 1:]

body = "\n".join(lines)

# The add-to-bag button is a plain submit inside the theme's product form, and this page's
# whole add-to-bag is the browser posting that form - no theme JavaScript touches it, which
# is why nothing could be intercepted from outside and why the page left for /cart. On THIS
# template it becomes an ordinary button carrying a hook, so the picker script owns the add
# and the shopper stays on the page with the bag drawer open. If the script cannot resolve
# the variants it submits the form itself, so the button is never dead.
ATC_OLD = '<button type="submit"\nid="pdp-add-to-bag-{{ section.id }}"'
ATC_NEW = '<button type="button" data-clx-atc\nid="pdp-add-to-bag-{{ section.id }}"'
assert body.count(ATC_OLD) == 1, "the add-to-bag button markup moved"
body = body.replace(ATC_OLD, ATC_NEW)

# load the scoped stylesheet, last thing before the schema
assert body.count("{% schema %}") == 1
body = body.replace(
    "{% schema %}",
    "{%%- render '%s', focus: section.settings.sq_focus -%%}\n\n{%% schema %%}" % STYLES, 1)

# ---------------------------------------------------------------- 2. the schema
m = re.search(r"\{% schema %\}(.*?)\{% endschema %\}", body, re.S)
schema = json.loads(m.group(1))
assert schema["name"] == "halara-legging-product-pa"
schema["name"] = "square-hero-product-pa"          # <= 25 chars, Shopify's limit
# keep the original class: every shared rule and every querySelector in the theme keys on it.
schema["class"] = "shopdev shopdev-halara-legging-product-page-new clx-sqp"

SQ_SETTINGS = [
    {"type": "header", "content": "Square hero copy (under the thumbnails)"},
    {"type": "paragraph", "content": "Replaces the brand / title / price / rating strip that used to sit above the gallery. The price is deliberately left out - it reappears in the info panel beside the colour and size pickers."},
    {"type": "checkbox", "id": "sq_show", "label": "Show the hero copy block", "default": True},
    {"type": "checkbox", "id": "sq_desktop_show", "label": "Also show it on desktop", "default": False,
     "info": "Off by default: on desktop the info panel beside the gallery already carries the name, price and rating."},
    {"type": "text", "id": "sq_rating_prefix", "label": "Rating prefix", "default": "Rated"},
    {"type": "text", "id": "sq_rating_label", "label": "Rating word", "default": "Excellent"},
    {"type": "text", "id": "sq_reviews_word", "label": "Review-count suffix", "default": "+ reviews"},
    {"type": "color", "id": "sq_star_color", "label": "Star colour", "default": "#E8A33D"},
    {"type": "color", "id": "sq_accent_color", "label": "Accent colour", "default": "#244317"},
    {"type": "text", "id": "sq_eyebrow", "label": "Brand line", "info": "Blank = the product's brand metafield."},
    {"type": "text", "id": "sq_title_override", "label": "Headline",
     "info": "What the H1 says. Blank uses the product's own title. The product name itself, and the cart, are not affected."},
    {"type": "checkbox", "id": "sq_title_one_line", "label": "Keep the headline on one line",
     "default": True, "info": "Shrinks the headline to fit the width instead of letting it wrap."},
    {"type": "text", "id": "sq_title_accent", "label": "Accent words in the title",
     "info": "Those words are picked out in the accent colour. Ignored on a product whose title does not contain them, so the title is never wrong."},
    {"type": "text", "id": "sq_subhead", "label": "Sub-headline"},
    {"type": "textarea", "id": "sq_promise", "label": "Promise (bold lead sentence)"},
    {"type": "textarea", "id": "sq_body", "label": "Description", "info": "Blank = the product's short-description metafield."},
    {"type": "header", "content": "Offer banner"},
    {"type": "checkbox", "id": "sq_promo_show", "label": "Show the offer banner", "default": True},
    {"type": "text", "id": "sq_promo_flag", "label": "Urgency flag", "default": "Limited time"},
    {"type": "text", "id": "sq_promo_offer", "label": "Offer",
     "info": "Blank falls back to the product's own custom.pdp_promo_text, so the banner follows whatever offer the product is actually wired to."},
    {"type": "text", "id": "sq_promo_perk", "label": "Second line (the perk)", "default": "Free Shipping"},
    {"type": "text", "id": "sq_promo_sub", "label": "Small print under the offer"},
    {"type": "text", "id": "sq_promo_timer_label", "label": "Countdown label", "default": "Ends in"},
    {"type": "text", "id": "sq_promo_ends_at", "label": "Offer ends at",
     "info": "e.g. 2026-10-26T23:59:00-04:00 - include the offset. Blank means no countdown; the timer is never faked."},
    {"type": "url", "id": "sq_promo_link", "label": "Banner link (optional)"},
    {"type": "color", "id": "sq_promo_bg", "label": "Banner background", "default": "#244317"},
    {"type": "color", "id": "sq_promo_text_color", "label": "Banner text", "default": "#FFFFFF"},
    {"type": "color", "id": "sq_promo_flag_bg", "label": "Urgency flag colour", "default": "#B40A0A"},
    {"type": "text", "id": "sq_promo_offer_code", "label": "Offer code on the cart lines",
     "default": "b1g1f", "info": "Recorded as _sb_offer on both lines, the same way the live page does it."},
    {"type": "header", "content": "Colour pickers (paid pair + free pair)"},
    {"type": "checkbox", "id": "sq_pair_show", "label": "Show the two colour pickers", "default": True,
     "info": "Replaces the theme's colour swatches with photo cards, and adds the free pair as a second cart line."},
    {"type": "select", "id": "sq_pair_style", "label": "How colours are chosen", "default": "cards",
     "options": [{"value": "cards", "label": "Photo cards (one picture per colour)"},
                 {"value": "swatches", "label": "Colour dots (what a collection card uses)"}]},
    {"type": "text", "id": "sq_pair_paid_label", "label": "Step 1 label", "default": "Pick your colour"},
    {"type": "text", "id": "sq_pair_free_label", "label": "Step 2 label", "default": "Pick your free pair"},
    {"type": "text", "id": "sq_pair_free_badge", "label": "Free badge", "default": "FREE"},
    {"type": "text", "id": "sq_pair_free_hint", "label": "Hint under the free pair"},
    {"type": "range", "id": "sq_focus", "label": "Square crop focus", "min": 0, "max": 100, "step": 5,
     "default": 50, "unit": "%", "info": "0 = top of the photo, 100 = bottom. The portrait originals lose about a fifth of their height to a square crop."},
    {"type": "range", "id": "sq_body_words", "label": "Trim description to (words)", "min": 0, "max": 120,
     "step": 5, "default": 45, "unit": "w", "info": "0 = no trim."},
]
ids = {s.get("id") for s in schema["settings"] if s.get("id")}
for s in SQ_SETTINGS:
    assert s.get("id") is None or s["id"] not in ids, "setting id already exists: %s" % s.get("id")
schema["settings"] += SQ_SETTINGS

SQ_BLOCK = {
    "type": "sq_benefit",
    "name": "Square hero benefit",
    "settings": [
        {"type": "text", "id": "text", "label": "Benefit", "default": "Benefit"},
        {"type": "text", "id": "proof", "label": "Proof line (small, grey)"},
        {"type": "select", "id": "icon_name", "label": "Icon", "default": "check",
         "options": [{"value": "pocket", "label": "Phone in a pocket"},
                     {"value": "waist", "label": "Shaped waist"},
                     {"value": "squat", "label": "Stretch / squat-proof"},
                     {"value": "ruler", "label": "Tape measure (fit)"},
                     {"value": "truck", "label": "Delivery"},
                     {"value": "feather", "label": "Lightweight"},
                     {"value": "check", "label": "Check mark"}]},
        {"type": "image_picker", "id": "icon", "label": "Custom icon",
         "info": "Overrides the drawn icon above."},
    ],
}
assert all(b.get("type") != "sq_benefit" for b in schema.get("blocks", []))
schema.setdefault("blocks", []).append(SQ_BLOCK)

body = body[:m.start(1)] + json.dumps(schema, ensure_ascii=False, separators=(",", ":")) + body[m.end(1):]
write("sections/%s.liquid" % SECTION, body)
write("snippets/%s.liquid" % STYLES, read(os.path.join(HERE, "src", "styles.liquid")))
write("snippets/clx-sq-icon.liquid", read(os.path.join(HERE, "src", "icons.liquid")))

# ---------------------------------------------------------------- 3. the template
raw = read(os.path.join(SRC, "templates", "product.buy-2-get-1-free.json"))
tpl = json.loads(re.sub(r"/\*.*?\*/", "", raw, flags=re.S))
OLD_KEY = "shopdev_halara_legging_product_page_new_3GeCfY"
NEW_KEY = "clx_square_pdp_main"
assert tpl["sections"][OLD_KEY]["type"] == "shopdev-halara-legging-product-page-new"

sec = tpl["sections"].pop(OLD_KEY)
sec["type"] = SECTION

# copy grounded in the review pool this catalogue renders (tools/analyse_reviews.py)
sec["settings"].update({
    "sq_show": True,
    "sq_desktop_show": False,
    "sq_rating_prefix": "Rated",
    "sq_rating_label": "Excellent",
    "sq_reviews_word": "+ reviews",
    "sq_star_color": "#E8A33D",
    "sq_accent_color": "#244317",
    "sq_eyebrow": "",
    "sq_title_override": "High-Waisted Tummy Control Leggings",
    "sq_title_one_line": True,
    "sq_title_accent": "High-Waisted Tummy Control",
    "sq_subhead": "Real pockets. Shape that stays put.",
    "sq_promise": "Side pockets deep enough for your phone, a waistband that does not roll, and a fit 81% of reviewers call true to size.",
    "sq_body": "",
    "sq_body_words": 30,
    "sq_focus": 50,
    "sq_promo_show": True,
    "sq_promo_flag": "Limited time",
    "sq_promo_offer": "Buy 1, Get 1 Free",
    "sq_promo_perk": "Free Shipping",
    "sq_promo_sub": "Both pairs ship free. Ends soon — while stocks last.",
    "sq_promo_timer_label": "Ends in",
    "sq_promo_ends_at": "",
    "sq_promo_link": "",
    "sq_promo_bg": "#244317",
    "sq_promo_text_color": "#FFFFFF",
    "sq_promo_flag_bg": "#B40A0A",
    "sq_promo_offer_code": "b1g1f",
    "sq_pair_show": True,
    "sq_pair_paid_label": "Pick your colour",
    "sq_pair_free_label": "Pick your free pair",
    "sq_pair_free_badge": "FREE",
    "sq_pair_free_hint": "Pick any colour - the second pair is free.",
})
BENEFITS = [
    ("sq_benefit_pockets", "pocket", "Side pockets that actually hold your phone",
     "The single most mentioned thing - 49% of reviews"),
    ("sq_benefit_shape", "waist", "Smooths and sculpts through the waist",
     "48% of reviewers call them flattering"),
    ("sq_benefit_squat", "squat", "Squat-proof, and it does not roll down",
     "Named in 17% of reviews"),
    ("sq_benefit_fit", "ruler", "True to size - order your usual",
     "81% of reviewers say they fit true to size"),
]
for bid, icon, text, proof in BENEFITS:
    sec["blocks"][bid] = {"type": "sq_benefit",
                          "settings": {"text": text, "proof": proof, "icon_name": icon}}
sec["block_order"] = [b[0] for b in BENEFITS] + sec["block_order"]

tpl["sections"][NEW_KEY] = sec
tpl["order"] = [NEW_KEY if k == OLD_KEY else k for k in tpl["order"]]

# The bag from the live offer page, lifted straight out of templates/product.simple-bogo.json
# so both pages open the same drawer. It reads the `_sb_pair` / `_sb_free` line properties the
# picker writes, which is why it can label one of the two lines the free pair; the Halara bag
# cannot. sections/sb-cart.liquid and its asset are already on the theme.
sb = json.loads(re.sub(r"/\*.*?\*/", "",
                       read(os.path.join(SRC, "templates", "product.simple-bogo.json")), flags=re.S))
assert "sb_cart" in sb["sections"], "the offer page no longer carries sb_cart"
tpl["sections"]["sb_cart"] = sb["sections"]["sb_cart"]
tpl["order"] = tpl["order"] + ["sb_cart"]

# Two templates off one section, so the two ways of choosing a colour can be compared
# side by side on two products: photo cards, and the plain colour dots a collection card uses.
VARIANTS = [
    (SUFFIX, "cards"),
    (SUFFIX + "-v2", "swatches"),
]
for suffix, style in VARIANTS:
    out = json.loads(json.dumps(tpl))           # deep copy per template
    out["sections"][NEW_KEY]["settings"]["sq_pair_style"] = style
    write("templates/product.%s.json" % suffix,
          json.dumps(out, ensure_ascii=False, indent=2) + "\n")

# ---------------------------------------------------------------- 4. the layout opt-in
theme = read(os.path.join(SRC, "layout", "theme.liquid"))
OLD_LIST = "'buy-2-get-1-free,canvas-sidebar,hl-bestsellers,offer,halara,hl-checkout,review,address'"
assert theme.count(OLD_LIST) == 1
theme = theme.replace(OLD_LIST,
                      OLD_LIST[:-1] + "," + ",".join(s for s, _ in VARIANTS) + "'")
write("layout/theme.liquid", theme)
print("\nbuilt.")
