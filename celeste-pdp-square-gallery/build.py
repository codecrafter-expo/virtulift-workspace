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

# THE SAME HERO BLOCK AGAIN, at the top of the right column - 2026-10-22, at the owner's
# word: a desktop should read the way their phone does. Mobile and tablet have always
# shown the name, rating, promise and benefits under the gallery while the theme's own
# brand, title, price and rating row stay hidden; a desktop did the opposite. This prints
# the captured block (src/hero_copy.liquid) as the first thing inside
# .m-product-info--wrapper, and the stylesheet hides the theme's four blocks from 1024px
# up, so the two widths finally show the same thing in the same order.
#
# Inside the wrapper rather than above it, because the wrapper is the flex column that
# gives every block its rhythm - a sibling of it would have sat outside that spacing.
WRAP = '<div class="m-product-info--wrapper">'
assert lines.count(WRAP) == 1, "expected exactly one product-info wrapper"
_w = lines.index(WRAP)
lines = (lines[:_w + 1]
         + ['<div class="clx-hero-at clx-hero-at--info">{{ sq_hero_html }}</div>']
         + lines[_w + 1:])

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
# The picker is CAPTURED up here in the media panel, before either place that prints it -
# a capture defined further down the document would still be empty at the hero print.
pair = read(os.path.join(HERE, "src", "pair_picker.liquid")).rstrip("\n").split("\n")
pair_js = read(os.path.join(HERE, "src", "pair_script.liquid")).rstrip("\n").split("\n")
HERO_MARK = "<div class=\"clx-sq-hero{% if section.settings.sq_desktop_show %} clx-sq-hero--desktop{% endif %}\""
_h = next(i for i, l in enumerate(lines) if l.startswith(HERO_MARK))
browse = read(os.path.join(HERE, "src", "colour_browser.liquid")).rstrip("\n").split("\n")
lines = (lines[:_h] + pair + browse
         + ["{%- if section.settings.sq_pair_place == 'hero' -%}{{ sq_pair_html }}{%- endif -%}"]
         + lines[_h:])

# and printed in the info panel instead, for the templates that keep it with size and length
COLOUR = "{%- when 'color_selector' -%}"
assert lines.count(COLOUR) == 1, "expected exactly one color_selector branch"
_s = lines.index(COLOUR)
lines = (lines[:_s + 1]
         + ["{%- if section.settings.sq_pair_place != 'hero' -%}{{ sq_pair_html }}{%- endif -%}"]
         + pair_js + lines[_s + 1:])

# delivery choice, trust rows and the delivery date, immediately above the add-to-bag block
ATC_WHEN = "{%- when 'add_to_bag' -%}"
assert lines.count(ATC_WHEN) == 1, "expected exactly one add_to_bag branch"
_a = lines.index(ATC_WHEN)
ship = read(os.path.join(HERE, "src", "ship_block.liquid")).rstrip("\n").split("\n")
ship_js = read(os.path.join(HERE, "src", "ship_script.liquid")).rstrip("\n").split("\n")
lines = lines[:_a + 1] + ship + ship_js + lines[_a + 1:]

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

# ---- the size chart, rebuilt to match the one on the live legging ----
# The live PDP's chart (sections/sb-size-chart.liquid) carries ONE length control in the
# header strip and a "Compare lengths" link beside Product Measurements. This section's
# chart repeats the length pills above BOTH tables instead, which is noise: waist and hip
# are identical for both lengths in the source data, so the pair above the body table
# never changes a number. The owner asked for the live chart's layout, keeping this one's
# How To Measure block, which the live chart drops.

# 1. one length control, in the header strip next to the unit pills
CTL_ANCHOR = """{% endif %}
</div>
<button type="button" class="pdp-size-chart-close" data-size-chart-close aria-label="Close size chart">"""
CTL_NEW = """{% endif %}
{% if size_chart_enable_length_toggle %}
<div class="pdp-size-chart-pill-toggle pdp-size-chart-length-toggle" role="group" aria-label="Length" data-size-chart-length-controls></div>
{% endif %}
</div>
<button type="button" class="pdp-size-chart-close" data-size-chart-close aria-label="Close size chart">"""
assert body.count(CTL_ANCHOR) == 1, "the size chart header controls moved"
body = body.replace(CTL_ANCHOR, CTL_NEW, 1)

# 2. drop the two per-section pills. The script fills every
#    [data-size-chart-length-controls] it finds, so the one above still drives the table.
SEC_TOGGLE = """{% if size_chart_enable_length_toggle %}
<div class="pdp-size-chart-length-toggle" role="group" aria-label="Length" data-size-chart-length-controls></div>
{% endif %}
"""
assert body.count(SEC_TOGGLE) == 2, "expected a length toggle above each table"
body = body.replace(SEC_TOGGLE, "")

# 3. "Compare lengths" where the product table's pills used to be
CMP_IN_CHART = """<h3 class="pdp-size-chart-section-title" data-size-chart-product-title>Product Measurements</h3>"""
assert body.count(CMP_IN_CHART) == 1, "the Product Measurements heading moved"
body = body.replace(CMP_IN_CHART, CMP_IN_CHART + """
<button type="button" class="clx-cmplink" data-clx-cmp-open>
<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z" /><path d="m14.5 12.5 2-2" /><path d="m11.5 9.5 2-2" /><path d="m8.5 6.5 2-2" /><path d="m17.5 15.5 2-2" /></svg>
<span>{{ section.settings.sq_cmp_label | default: 'Compare lengths' }}</span>
</button>""", 1)

# 4. the same link beside the Length choice on the page, the way Size Chart sits beside
#    Select Size - the owner asked for it in both places
LEN_HEAD = """<div class="pdp-option-heading-row">
<span class="pdp-option-heading">{{ bsc_axis_label }}</span>
{% if block.settings.show_selected_label %}
<span class="pdp-option-selected-label" id="pdp-length-label-{{ section.id }}">{{ current_variant.options[forloop.index0] }}</span>
{% endif %}
</div>"""
assert body.count(LEN_HEAD) == 1, "the length heading row moved"
body = body.replace(LEN_HEAD, """<div class="pdp-option-heading-row clx-lenhead">
<span class="pdp-option-heading">{{ bsc_axis_label }}</span>
{% if block.settings.show_selected_label %}
<span class="pdp-option-selected-label" id="pdp-length-label-{{ section.id }}">{{ current_variant.options[forloop.index0] }}</span>
{% endif %}
<button type="button" class="pdp-size-chart-link clx-cmplink clx-cmplink--page" data-clx-cmp-open>
<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z" /><path d="m14.5 12.5 2-2" /><path d="m11.5 9.5 2-2" /><path d="m8.5 6.5 2-2" /><path d="m17.5 15.5 2-2" /></svg>
<span>{{ section.settings.sq_cmp_page_label | default: 'Compare Length' }}</span>
</button>
</div>""", 1)

compare = read(os.path.join(HERE, "src", "compare_length.liquid")).rstrip("\n")

# No Product Highlights block here on purpose. The theme's own `ai_gen_block_cab90a9`
# already prints this product's `custom.pdp_highlight_cards` - same four cards, same
# pictures - so a second one is a duplicate that can only drift. What it does NOT print is
# the copy, because it reads `card.description` and the metafield stores `desc`. That is a
# gap in the DATA, and tools/fix_highlight_descriptions.py closes it there.

# load the scoped stylesheet, last thing before the schema.
#
# assets/sb-cart.css rides along with it. The bag drawer is rendered on these
# templates now (see the sb-cart section below), but layout/theme.liquid only loads
# its stylesheet behind `sb_page`, which is keyed to the simple-bogo template - which
# is why a previous attempt put an unstyled list at the foot of the product page.
# Emitting it from the section keeps the fix inside files this project owns: no shared
# layout edit, and a template without this section is untouched.
BAG_CSS = "{{ 'sb-cart.css' | asset_url | stylesheet_tag }}"

# The colour strip's "there is more to see" hint - a one-time peek and a standing right
# arrow - is its OWN snippet rather than part of the section. Inlined, it put the
# section's Liquid 2KB over Shopify's 256KB per-file limit and themeFilesUpsert refuses
# that write. Out here it costs the section one render line, and the whole experiment can
# be dropped by deleting that line.
HINT = "clx-strip-hint"
write("snippets/%s.liquid" % HINT,
      read(os.path.join(HERE, "src", "strip_hint.liquid")))
HINT_TAG = "{%%- render '%s' -%%}" % HINT

assert body.count("{% schema %}") == 1
body = body.replace(
    "{% schema %}",
    "\n".join(["%s", "%s", "", "{%%- render '%s', focus: section.settings.sq_focus -%%}",
               "%s", "", "{%% schema %%}"])
    % (compare, BAG_CSS, STYLES, HINT_TAG), 1)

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
    {"type": "range", "id": "sq_gallery_max", "label": "Photographs per colour", "min": 6,
     "max": 20, "step": 1, "default": 8,
     "info": "The theme shows six and offers no way to ask for more. This is the number the gallery and its thumbnail rail show for the colour chosen."},
    {"type": "select", "id": "sq_ben_cols", "label": "Benefit rows across", "default": "1",
     "options": [{"value": "1", "label": "One per line, with the proof underneath"},
                 {"value": "2", "label": "Two across, label only"}]},
    {"type": "text", "id": "sq_subhead", "label": "Sub-headline"},
    {"type": "textarea", "id": "sq_promise", "label": "Promise (bold lead sentence)"},
    {"type": "textarea", "id": "sq_body", "label": "Description", "info": "Blank = the product's short-description metafield."},
    {"type": "header", "content": "Offer banner"},
    {"type": "checkbox", "id": "sq_promo_show", "label": "Show the offer banner", "default": True},
    {"type": "text", "id": "sq_promo_flag", "label": "Urgency flag", "default": "Limited time"},
    {"type": "text", "id": "sq_promo_offer", "label": "Offer",
     "info": "Blank falls back to the product's own custom.pdp_promo_text, so the banner follows whatever offer the product is actually wired to."},
    {"type": "text", "id": "sq_promo_perk", "label": "Second line (the perk)", "default": "Free Shipping"},
    {"type": "text", "id": "sq_promo_tail", "label": "Tail (after the offer)", "default": "Ends soon!"},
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
                 {"value": "swatches", "label": "Colour dots with a preview"},
                 {"value": "alo", "label": "Collection card: swipeable photos + swatches"}]},
    {"type": "checkbox", "id": "sq_browse_show", "label": "Colour row under the thumbnails",
     "default": True, "info": "The lululemon row: the colour name and a line of swatches, right below the gallery. It sets the pair being paid for, and the free pair follows it until step 2 is used."},
    {"type": "text", "id": "sq_browse_label", "label": "Colour row label", "default": "Colour"},
    {"type": "select", "id": "sq_pair_place", "label": "Where the colour choice sits", "default": "info",
     "options": [{"value": "info", "label": "With the size and length choices"},
                 {"value": "hero", "label": "Above the product name, under the thumbnails"}]},
    {"type": "text", "id": "sq_pair_offer", "label": "Offer above the two choices",
     "info": "The offer, stated where it is used. Blank takes the offer banner's wording, which itself falls back to the product's custom.pdp_promo_text - so the offer is written once and this follows it. Blank everywhere hides the strip."},
    {"type": "text", "id": "sq_pair_prompt", "label": "Instruction above the two choices",
     "info": "Says out loud that a colour has to be chosen for each pair. Leave blank to hide."},
    {"type": "text", "id": "sq_pair_paid_label", "label": "Step 1 label", "default": "Colour"},
    {"type": "text", "id": "sq_pair_free_label", "label": "Step 2 label", "default": "Free pair"},
    {"type": "text", "id": "sq_pair_free_badge", "label": "Free badge", "default": "FREE"},
    {"type": "text", "id": "sq_pair_free_hint", "label": "Hint under the free pair"},
    {"type": "header", "content": "Compare the two lengths"},
    {"type": "paragraph", "content": "Opens assets/sb-length-compare.jpg - the same picture the live legging's size chart uses, so the two pages cannot drift."},
    {"type": "text", "id": "sq_cmp_label", "label": "Link inside the size chart", "default": "Compare lengths"},
    {"type": "text", "id": "sq_cmp_page_label", "label": "Link beside the Length choice", "default": "Compare Length"},
    {"type": "text", "id": "sq_cmp_close", "label": "Close", "default": "Close"},
    {"type": "textarea", "id": "sq_cmp_alt", "label": "Picture description",
     "default": "7/8 Length next to Full Length: a 25 inch inseam against one 2 inches longer."},
    {"type": "header", "content": "Delivery choice"},
    {"type": "paragraph", "content": "Records the shopper's choice on the cart and the order. It does NOT price the shipping - the shop's shipping rates do that at checkout, so a two-day rate has to exist there before this can be charged."},
    {"type": "checkbox", "id": "sq_ship_show", "label": "Show the delivery choice", "default": False},
    {"type": "text", "id": "sq_ship_heading", "label": "Heading", "default": "Delivery"},
    {"type": "text", "id": "sq_ship_free_name", "label": "Option 1 name", "default": "Free shipping"},
    {"type": "text", "id": "sq_ship_free_price", "label": "Option 1 price", "default": "FREE"},
    {"type": "range", "id": "sq_ship_free_days", "label": "Option 1 business days", "min": 1,
     "max": 14, "step": 1, "default": 4, "unit": "d"},
    {"type": "text", "id": "sq_ship_express_name", "label": "Option 2 name", "default": "Express shipping"},
    {"type": "text", "id": "sq_ship_express_price", "label": "Option 2 price", "default": "$9.99"},
    {"type": "range", "id": "sq_ship_express_days", "label": "Option 2 business days", "min": 1,
     "max": 14, "step": 1, "default": 2, "unit": "d"},
    {"type": "range", "id": "sq_ship_cutoff_hour", "label": "Same-day cut-off", "min": 0, "max": 23,
     "step": 1, "default": 14, "unit": "h",
     "info": "Orders after this hour start counting from the next working day."},
    {"type": "text", "id": "sq_ship_express_note", "label": "Note when Express is chosen",
     "info": "Express is a carrier rate the shopper picks at the shipping step, so it is not in the cart total. Say where it lands."},
    {"type": "text", "id": "sq_ship_eta_prefix", "label": "Delivery line",
     "default": "Order now for delivery by"},
    {"type": "text", "id": "sq_ship_trust_1", "label": "Trust line 1",
     "default": "Free Complimentary Shipping & Returns"},
    {"type": "text", "id": "sq_ship_trust_2", "label": "Trust line 2",
     "default": "Free 30 Day Money Back Guarantee"},
    {"type": "textarea", "id": "sq_installments", "label": "Instalment line (under the button)",
     "info": "Plain text or simple HTML. Blank hides it."},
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
        {"type": "textarea", "id": "detail", "label": "How it does it",
         "info": "The mechanism - the waistband, the gusset, the stretch. Comes from the product's own description, not from a copywriter's imagination."},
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


def strip_comments(text):
    """Drop {% comment %} blocks from the Liquid ABOVE the schema.

    Shopify refuses a section whose Liquid runs past 256 KB, and the theme's own product
    section is most of that before a line of ours is added - so the budget is a few KB,
    not a rewrite away. The comments explaining this build belong in src/, which is where
    they are read; carrying them to the server costs ~18 KB and buys nothing, since the
    built file is generated and nobody edits it in the theme editor.

    Only the body: the schema is JSON by this point and has no Liquid comments, and the
    CELESTE:*:START/END markers have already done their work as insertion anchors.
    """
    i = text.rfind("{% schema %}")
    if i < 0:
        i = text.rfind("{%- schema -%}")
    assert i > 0, "no schema tag found in the built section"
    head = re.sub(r"\{%-?\s*comment\s*-?%\}.*?\{%-?\s*endcomment\s*-?%\}", "",
                  text[:i], flags=re.S)
    return head + text[i:]


body = strip_comments(body)
LIQUID_LIMIT = 256 * 1024
_liquid = len(body[:body.rfind("{% schema %}") or len(body)].encode("utf-8"))
assert _liquid < LIQUID_LIMIT, "section Liquid is %d B, over Shopify's %d B limit" % (
    _liquid, LIQUID_LIMIT)
print("  section Liquid %d B of %d" % (_liquid, LIQUID_LIMIT))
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
    "sq_gallery_max": 8,
    "sq_ben_cols": "1",
    "sq_subhead": "Real pockets. Shape that stays put.",
    # Simply Revival's formula, followed line for line.
    #
    #   their headline   Less Shedding, Healthier Growth
    #   their first      "SEE less shedding in 14 days."
    #   their second     "NOTICEABLY fuller, thicker hair in 60 days
    #                     - backed by our 365-day money-back guarantee."
    #
    # Each sentence takes ONE HALF of the headline and proves it: a sensory verb, the
    # outcome itself, and a timeframe. The second escalates - bigger result, longer
    # horizon - and then spends an em-dash on the guarantee, which is the move that
    # turns a claim into an offer.
    #
    # Ours reads "A smoother silhouette. Comfort you can live in." So:
    #   one   SEE + the smoother silhouette + the shortest timeframe there is
    #   two   NOTICEABLY + the SHAPE, which is what she came for, held all day
    #
    # Sentence two claims the result, not the fabric. "Softer, lighter" described the
    # cloth; "flatter, firmer midsection" is the outcome she is shopping for, and it is
    # the product's own claim - its gallery frames are captioned "Flat Tummy Effect",
    # "A Slimming Look" and "Shape & Support", and its highlight card sells a tummy
    # control waistband. It describes how she looks WEARING them, which is what
    # shapewear claims are, not a change to her body.
    #
    # "backed by our 30-day money-back guarantee" is their wording with our number, and
    # it is the guarantee already stated in the delivery block. If that policy changes,
    # this line changes with it.
    "sq_promise": ("See a smoother silhouette the moment you pull them on. "
                   "A noticeably flatter, firmer midsection all day "
                   "— backed by our 30-day money-back guarantee."),
    # The mechanism, in the order the promise raised it: how it smooths, how it moves,
    # and the one practical detail that makes a shopper picture wearing them. No
    # truncation - a sentence written this deliberately cannot end in an ellipsis.
    "sq_body": ("A triple-layer sandwich waistband holds you in without the squeeze, "
                "buttery-soft four-way stretch moves with you, and two side pockets "
                "sit deep enough for your phone."),
    "sq_body_words": 0,
    "sq_focus": 50,
    "sq_promo_show": True,
    "sq_promo_flag": "",
    # 2026-10-26: the campaign name leads the bar. The offer string itself is still
    # "Buy 1, Get 1 Free" wherever the MECHANIC is being stated - sq_pair_offer below
    # pins the colour-picker strip to it, so naming the sale here does not rename the
    # offer on the rest of the page. The tail is gone: "ENDS SOON!" was the third
    # clause and the bar has to hold one line on a 390px phone.
    "sq_promo_offer": "Early Black Friday Sale - Buy 1, Get 1 Free",
    "sq_promo_perk": "Free Shipping",
    "sq_promo_sub": "",
    "sq_promo_tail": "",
    "sq_promo_timer_label": "Ends in",
    "sq_promo_ends_at": "",
    "sq_promo_link": "",
    "sq_promo_bg": "#244317",
    "sq_promo_text_color": "#FFFFFF",
    "sq_promo_flag_bg": "#B40A0A",
    "sq_promo_offer_code": "b1g1f",
    "sq_pair_show": True,
    "sq_browse_show": True,
    "sq_browse_label": "Colour",
    "sq_pair_paid_label": "Colour",
    "sq_pair_free_label": "Free pair",
    "sq_pair_free_badge": "FREE",
    "sq_pair_free_hint": "Pick any colour - the second pair is free.",
    # Pinned, not inherited. It used to fall through to sq_promo_offer, which now
    # carries the campaign name - and "EARLY BLACK FRIDAY SALE - BUY 1, GET 1 FREE"
    # over two lines is not what that strip is for. It states the mechanic.
    "sq_pair_offer": "Buy 1, Get 1 Free",
    "sq_pair_prompt": "Choose a colour for each pair below.",
    "sq_cmp_label": "Compare lengths",
    "sq_cmp_page_label": "Compare Length",
    "sq_cmp_close": "Close",
    "sq_cmp_alt": "7/8 Length next to Full Length: a 25 inch inseam against one 2 inches longer.",
})
# NOTHING UNDER 52%. A review statistic goes on the page only if it is 52% or above -
# the owner's rule, 2026-10-20, no exceptions. It is a floor on what gets published, not
# a licence to round a number up: every figure here is real and comes from
# tools/analyse_reviews.py over reviews/*.csv.
#
# It is also why these lines changed shape. The old ones quoted how OFTEN a theme is
# mentioned, and no theme clears the floor - pockets 38.3%, shaping 15.2%, the feel
# 12.2%, coverage 6.4%. What does clear it is how the people who raise a theme rate the
# product, so that is what these say, with the base named in the line so it cannot be
# read as a share of all customers.
#
# Carry this caveat wherever these numbers go: the scrape holds 4,000 reviews and every
# one of them is 4 or 5 star, so even these are shares among already-positive reviewers.
# Three parts per row: WHAT it is, HOW it does it, and who says so.
#
# The middle part is the one that matters. "Smooths through the waist" is a claim every
# legging makes; "a triple-layer sandwich waistband, perfected over 50 fit tests" is a
# mechanism, and a shopper who has been let down by leggings before is reading for the
# mechanism. Every one of these comes from the product's own description and metafields -
# custom.pdp_highlight_cards, pdp_feature_tags and the description_html - so none of it
# is invented and all of it can be checked against the product.
BENEFITS = [
    # Ordered by what the shopper wants most, not by what the product does best.
    #
    #   1  the desire she came for - this is a tummy-control legging, so shaping leads
    #   2  the fear that stops the sale - going sheer, rolling down
    #   3  the delight nobody else gives her - pockets that hold a real phone
    #   4  the last thing between wanting it and ordering - which size
    #
    # Desire, objection, delight, decision. The old order opened on pockets, which is a
    # lovely detail and not the reason anyone searches for tummy control.
    #
    # The bullet and nothing under it; `detail` and `proof` stay as settings so either
    # can be filled from the theme editor. If a percentage ever goes back under one, the
    # owner's floor is 52% and tools/analyse_reviews.py has the real figures.
    ("sq_benefit_shape",   "waist",  "Smooths and sculpts through the waist", "", ""),
    ("sq_benefit_squat",   "squat",  "Squat-proof, and it does not roll down", "", ""),
    ("sq_benefit_pockets", "pocket", "Side pockets that actually hold your phone", "", ""),
    ("sq_benefit_fit",     "ruler",  "True to size — order your usual", "", ""),
]
for bid, icon, text, detail, proof in BENEFITS:
    sec["blocks"][bid] = {"type": "sq_benefit",
                          "settings": {"text": text, "detail": detail,
                                       "proof": proof, "icon_name": icon}}
sec["block_order"] = [b[0] for b in BENEFITS] + sec["block_order"]

tpl["sections"][NEW_KEY] = sec
tpl["order"] = [NEW_KEY if k == OLD_KEY else k for k in tpl["order"]]

# THE BAG DRAWER, back on these templates - 2026-10-21, at the owner's word: desktop and
# tablet open a drawer instead of leaving for the bag page. Mobile is untouched and still
# goes to /cart.
#
# It was removed once because of two things, and both are now dealt with rather than
# worked around:
#
#   1. assets/hl-drawer.js patches window.fetch store-wide and sends EVERY successful
#      /cart/add.js to goToBag(), which navigates - so no drawer could ever show. The
#      picker now performs the add on a fetch taken from a blank same-origin iframe, which
#      that patch never wrapped, so nothing navigates and the page opens the drawer itself.
#      Below 768px it deliberately uses the ordinary patched fetch, so the phone keeps the
#      behaviour it has today. See src/pair_script.liquid.
#   2. layout/theme.liquid only loads assets/sb-cart.css behind `sb_page`, so the drawer
#      rendered raw. The section emits that stylesheet itself now (BAG_CSS above).
#
# Rendered here rather than from the layout, it is a DRAWER: sections/sb-cart.liquid only
# takes its page form when template.name == 'cart'. No settings are given, so it gets the
# schema defaults - the same ones the static render on /cart runs with, which is what
# resolves the upsell by handle.
BAG_KEY = "clx_bag_drawer"
tpl["sections"][BAG_KEY] = {"type": "sb-cart", "settings": {}}
tpl["order"] = tpl["order"] + [BAG_KEY]

# Two templates off one section, so the two ways of choosing a colour can be compared
# side by side on two products: photo cards, and the plain colour dots a collection card uses.
#   v1  photo cards, with the size and length choices
#   v2  colour dots, same place
#   v3  colour dots above the product name, plus the delivery choice and the wallet row
VARIANTS = [
    (SUFFIX, {"sq_pair_style": "cards", "sq_pair_place": "info", "sq_ship_show": False}),
    (SUFFIX + "-v2", {"sq_pair_style": "swatches", "sq_pair_place": "info", "sq_ship_show": False}),
    (SUFFIX + "-v3", {
        # V3's hero is V1's again, at the owner's word 2026-10-20. One line changes - the
        # one under the product name - and the paragraph gains the buttery-soft, stretchy
        # fabric. "smoother" and "Comfort" are the words asked to carry it, so they are
        # the ones marked.
        "sq_subhead": "A **smoother** silhouette. **Comfort** you can live in.",
        "sq_pair_style": "alo",
        "sq_pair_place": "info",
        "sq_pair_prompt": "Choose a colour for each pair - your second pair is free.",
        "sq_pair_free_hint": "",
        "sq_ship_show": True,
        "sq_ship_heading": "Delivery",
        "sq_ship_free_name": "Free shipping",
        "sq_ship_free_price": "FREE",
        "sq_ship_free_days": 4,
        "sq_ship_express_name": "Express shipping",
        "sq_ship_express_price": "$9.99",
        "sq_ship_express_days": 2,
        "sq_ship_cutoff_hour": 14,
        "sq_ship_eta_prefix": "Order now for delivery by",
        "sq_ship_express_note": "Express shipping ($9.99) is added at checkout.",
        "sq_ship_trust_1": "Free Complimentary Shipping & Returns",
        "sq_ship_trust_2": "Free 30 Day Money Back Guarantee",
        "sq_installments": "or 4 interest-free payments of <b>$12.49</b> with Shop Pay",
    }),
]
for suffix, over in VARIANTS:
    out = json.loads(json.dumps(tpl))           # deep copy per template
    # the add-to-bag bar follows the shopper down the page, like the announcement
    # bar follows the header
    out["sections"][NEW_KEY]["settings"]["use_sticky_atc_on_mobile"] = True
    out["sections"][NEW_KEY]["settings"]["use_sticky_atc"] = True
    bens = over.pop("__benefits", None)
    out["sections"][NEW_KEY]["settings"].update(over)
    if bens:
        # same block ids, so block_order needs no touching and the order is the one above
        for bid, icon, text, detail, proof in bens:
            out["sections"][NEW_KEY]["blocks"][bid]["settings"] = {
                "text": text, "detail": detail, "proof": proof, "icon_name": icon}
        out["sections"][NEW_KEY]["block_order"] = (
            [b[0] for b in bens]
            + [k for k in out["sections"][NEW_KEY]["block_order"]
               if k not in {b[0] for b in bens}])
    if over.get("sq_ship_show"):
        # The wallet button has to exist for the row to put Apple Pay beside the ATC. The
        # block carries "disabled": true on the source template, which is why setting
        # show_dynamic_checkout alone rendered nothing at all.
        dyn = out["sections"][NEW_KEY]["blocks"]["clx_dynamic_checkout"]
        dyn.pop("disabled", None)
        dyn["settings"]["show_dynamic_checkout"] = True
    write("templates/product.%s.json" % suffix,
          json.dumps(out, ensure_ascii=False, indent=2) + "\n")

# ---------------------------------------------------------------- 4. the layout opt-in
#
# BOTH EDITS BELOW ARE IDEMPOTENT, and that is the point. This file is SHARED: other work
# lands in it between our builds. On 2026-10-22 someone added `_sb_addon` to the
# `sb_bag_cart` test - without it, adding the bag's own tank upsell and then removing the
# pair dropped the shopper into the Halara bag mid-journey. Our pull was a stale snapshot
# from before that, so the next build would have reverted it; tools/push_live_pdp.py
# refused the push, which is the only reason it was caught.
#
# So the pull is refreshed from the live theme and these two additions are applied only
# when they are missing. A refresh then costs nothing and carries everyone else's work
# forward instead of overwriting it.
theme = read(os.path.join(SRC, "layout", "theme.liquid"))

SUFFIXES = [s for s, _ in VARIANTS]
m = re.search(r"assign hl_templates = '([^']*)'", theme)
assert m, "the hl_templates assign is not where it was"
have = [t for t in m.group(1).split(",") if t]
missing = [s for s in SUFFIXES if s not in have]
if missing:
    theme = theme.replace(m.group(0),
                          "assign hl_templates = '%s'" % ",".join(have + missing), 1)
    print("  layout: added %s to hl_templates" % ", ".join(missing))
else:
    print("  layout: hl_templates already lists our templates")

# The ad redirect goes immediately after <meta charset> - before any stylesheet, script
# or markup - so the hop happens as early as the browser allows. See src/ad_redirect.liquid
# for why a client-side redirect is the only mechanism left here.
CHARSET = '    <meta charset="utf-8">'
assert theme.count(CHARSET) == 1, "the charset meta moved"
redirect = read(os.path.join(HERE, "src", "ad_redirect.liquid")).rstrip("\n")
# The snippet carries START and END markers and they are what the swap is anchored on.
# Anchoring on the `assign` instead left the block's own leading comment behind and put a
# second copy of it after - the layout came out 1.6KB heavier with the END marker twice.
# The variable is also READ several times inside the block, so only its assign counts.
OPEN, SHUT = "CELESTE:AD-REDIRECT:START", "CELESTE:AD-REDIRECT:END"
assert redirect.count(OPEN) == 1 and redirect.count(SHUT) == 1, "the snippet lost a marker"
if OPEN in theme:
    # already there from an earlier build: swap the whole block, markers included, so the
    # redirect stays exactly one block however many times this runs
    start = theme.rindex("{%- comment -%}", 0, theme.index(OPEN))
    end = theme.index("{%- endcomment -%}", theme.index(SHUT)) + len("{%- endcomment -%}")
    theme = theme[:start] + redirect.strip() + theme[end:]
    print("  layout: ad redirect refreshed in place")
else:
    theme = theme.replace(CHARSET, CHARSET + "\n" + redirect, 1)
    print("  layout: ad redirect inserted after the charset meta")
for mark, label in ((OPEN, "START"), (SHUT, "END"), ("assign clx_rd_from", "assign")):
    assert theme.count(mark) == 1, ("the ad redirect's %s appears %d times in the layout"
                                    % (label, theme.count(mark)))
write("layout/theme.liquid", theme)
print("\nbuilt.")
