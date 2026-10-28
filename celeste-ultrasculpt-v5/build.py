#!/usr/bin/env python
"""Build the UltraSculpt V5.0 "Buy 2, Get 2 Free" PDP from the live V3 files.

The V3 page is a TWO-pick page: one paid pair, one free pair, each rail hard-coded in
sections/clx-square-pdp.liquid. V5 needs FOUR picks (two paid, two free) and it has to
refuse colour mixes the supplier cannot ship in one box.

Rather than fork a 258KB section by hand, this rewrites the one block that is hard-coded
to two rails into a loop over however many picks the template asks for, and swaps the
pair script for the quad script. Everything else in the section - gallery, size chart,
shipping, reviews, offerings - is carried over untouched, so V3 and V5 cannot drift on
anything except the picker.

Inputs under src/live/ are verbatim copies pulled from the MAIN theme (146022301747).
Re-pull them before rebuilding if the live page has moved on.

Run:  python build.py
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.join(HERE, "src", "live")
SRC = os.path.join(HERE, "src")
DIST = os.path.join(HERE, "dist")

SECTION_IN = os.path.join(LIVE, "clx-square-pdp.liquid")
TEMPLATE_IN = os.path.join(LIVE, "product.square-hero-v3.json")
QUAD_IN = os.path.join(SRC, "clx-pdp-quad-script.liquid")

SECTION_OUT = os.path.join(DIST, "sections", "clx-square-pdp-v5.liquid")
SNIPPET_OUT = os.path.join(DIST, "snippets", "clx-pdp-quad-script.liquid")
TEMPLATE_DIR = os.path.join(DIST, "templates")

# One section, one picker, two offers. Each offer is a template plus a product of its own,
# because a product carries one templateSuffix and the owner wants to be able to look at
# both pages at once rather than flipping a suffix back and forth.
OFFERS = [
    {
        "suffix": "square-hero-v5",
        "offer": "b2g2f",
        "picks": 4,
        "free": 2,
        "copy": "Buy 2, Get 2 Free",
        "prompt": "Choose a colour for each of your four pairs - two of them are free.",
        "handle": "ultrasculpt-high-waisted-tummy-control-leggings-v5-0",
    },
    {
        "suffix": "square-hero-v5-b1g1f",
        "offer": "b1g1f",
        "picks": 2,
        "free": 1,
        "copy": "Buy 1, Get 1 Free",
        "prompt": "Choose a colour for each pair - your second pair is free.",
        "handle": "ultrasculpt-high-waisted-tummy-control-leggings-v5-0-bogo",
    },
]

UNIT_PRICE = 49.95

# The one block in the live section that assumes exactly two picks. Everything between
# these two markers is replaced; the markers themselves must each appear exactly once.
STEP_START = '  <div class="clx-pair__step">'
# The free rail is the last thing in the block, and its optional hint is the last thing
# in it. `</div></div>{%- endcapture -%}` on its own is not unique in the file.
STEP_END = ('<p class="clx-pair__hint">{{ section.settings.sq_pair_free_hint }}</p>\n'
            '    {%- endif -%}\n  </div>')


def fail(msg):
    sys.stderr.write("build.py: " + msg + "\n")
    raise SystemExit(1)


def expect_one(haystack, needle, what):
    n = haystack.count(needle)
    if n != 1:
        fail("expected exactly one %s, found %d - the live section has moved on, "
             "re-read it before rebuilding" % (what, n))


# --------------------------------------------------------------------- the N-rail block
# `sq_pair_cards` is captured once by the live section and stamped per rail with
# SQROLE replaced, which is why one card markup can serve any number of rails.
STEPS_LOOP = r"""
  {%- assign sq_pick_total = section.settings.sq_pick_count | default: 2 | plus: 0 -%}
  {%- if sq_pick_total < 2 -%}{%- assign sq_pick_total = 2 -%}{%- endif -%}
  {%- assign sq_pick_freeN = section.settings.sq_pick_free_count | default: 1 | plus: 0 -%}
  {%- if sq_pick_freeN < 1 -%}{%- assign sq_pick_freeN = 1 -%}{%- endif -%}
  {%- if sq_pick_freeN >= sq_pick_total -%}{%- assign sq_pick_freeN = sq_pick_total | minus: 1 -%}{%- endif -%}
  {%- assign sq_pick_paidN = sq_pick_total | minus: sq_pick_freeN -%}

  {%- comment -%}
    The whole gate document goes to the browser, not just this offer's slice: the picker
    needs the size map too, and it keys into `offers` by the offer code itself, so a
    mis-keyed template degrades to no gate rather than to the wrong supplier's packs.
  {%- endcomment -%}
  {%- if sq_combo_all -%}
  <script type="application/json" data-clx-combos>{{ sq_combo_all | json }}</script>
  {%- endif -%}

  {%- for sq_i in (1..sq_pick_total) -%}
    {%- assign sq_role = 'pick' | append: sq_i -%}
    {%- if forloop.first -%}{%- assign sq_role = 'paid' -%}{%- endif -%}
    {%- assign sq_isfree = false -%}
    {%- if sq_i > sq_pick_paidN -%}{%- assign sq_isfree = true -%}{%- endif -%}
    {%- if sq_isfree -%}
      {%- assign sq_steplab = section.settings.sq_pair_free_label | default: 'Pick your free pair' -%}
    {%- else -%}
      {%- assign sq_steplab = section.settings.sq_pair_paid_label | default: 'Pick your colour' -%}
    {%- endif -%}
  <div class="clx-pair__step{% if sq_isfree %} clx-pair__step--free{% endif %}"
       data-clx-step="{{ sq_i }}" data-clx-role="{{ sq_role }}"{% if sq_isfree %} data-clx-isfree="1"{% endif %}>
    <p class="clx-pair__lab">
      <span class="clx-pair__num{% if sq_isfree %} clx-pair__num--free{% endif %}">{{ sq_i }}</span>
      <span class="clx-pair__labtext">{{ sq_steplab }}</span>
      {%- unless sq_pair_style == 'alo' -%}
      <b class="clx-pair__picked" data-clx-picked="{{ sq_role }}">{{ sq_pair_current }}</b>
      {%- if sq_isfree -%}<span class="clx-pair__badge">{{ section.settings.sq_pair_free_badge | default: 'FREE' }}</span>{%- endif -%}
      {%- endunless -%}
    </p>
    {%- if sq_pair_style == 'swatches' -%}
    <div class="clx-pv" data-clx-preview="{{ sq_role }}">
      <img class="clx-pv__img" data-clx-preview-img src="" alt="" loading="lazy" decoding="async">
    </div>
    {%- elsif sq_pair_style == 'alo' -%}
    <div class="clx-alo__stage">
      <div class="clx-alo__strip" data-clx-strip="{{ sq_role }}" tabindex="0"
           aria-label="{{ sq_steplab | escape }}"></div>
      {%- if sq_isfree -%}
      <span class="clx-pair__badge clx-alo__badge">{{ section.settings.sq_pair_free_badge | default: 'FREE' }}</span>
      {%- endif -%}
      <div class="clx-alo__dots" data-clx-stripdots="{{ sq_role }}" aria-hidden="true"></div>
    </div>
    {%- endif -%}
    {%- if sq_pair_style == 'alo' -%}<div class="clx-alo__rail" data-clx-rail data-step="{{ sq_i }}" data-step-label="{{ sq_steplab | escape }}">{%- endif -%}
    <div class="clx-pair__cards clx-pair__cards--{{ sq_pair_style }}" role="radiogroup"
         aria-label="{{ sq_steplab | escape }}">
      {{ sq_pair_cards | replace: 'SQROLE', sq_role }}
    </div>
    {%- if sq_pair_style == 'alo' -%}
      <button type="button" class="clx-alo__back" data-clx-railback
              aria-label="Show the earlier colours">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5 8 12l7 7"/></svg>
      </button>
      <button type="button" class="clx-alo__more" data-clx-railmore
              aria-label="Show the rest of the colours">
        <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m9 5 7 7-7 7"/></svg>
      </button>
    </div>
    {%- endif -%}
    {%- if sq_pair_style == 'alo' -%}
    <p class="clx-alo__chosen">
      <b class="clx-pair__picked" data-clx-picked="{{ sq_role }}">{{ sq_pair_current }}</b>
      {%- if sq_isfree -%}<span class="clx-pair__badge clx-pair__badge--inline">{{ section.settings.sq_pair_free_badge | default: 'FREE' }}</span>{%- endif -%}
    </p>
    {%- endif -%}
    {%- if sq_isfree and forloop.last and section.settings.sq_pair_free_hint != blank -%}
    <p class="clx-pair__hint">{{ section.settings.sq_pair_free_hint }}</p>
    {%- endif -%}
  </div>
  {%- endfor -%}

  {%- if sq_combo_offer -%}
  <p class="clx-pair__pack">
    <span class="clx-pair__packkey">{{ section.settings.sq_pack_label | default: 'Your set' }}</span>
    <b data-clx-packname></b>
  </p>
  <p class="clx-pair__packwarn" data-clx-packwarn hidden>
    {{ section.settings.sq_pack_warn | default: 'That mix is not one of our sets. Pick again from the colours still shown.' }}
  </p>
  {%- endif -%}"""

# Computed once, before the card markup is captured, because the cards and the browse row
# both have to skip colours this offer cannot supply.
GATE_LIQUID = """
{%- comment -%}
  Which colours this offer's supplier can actually ship, as |Name| segments so a
  `contains` test cannot match a colour whose name is a substring of another. Empty when
  the product carries no gate, and then nothing is filtered.
{%- endcomment -%}
{%- assign sq_offer_key = section.settings.sq_promo_offer_code | default: 'b2g2f' -%}
{%- assign sq_combo_all = selected_product.metafields.custom.pdp_allowed_colour_sets.value -%}
{%- comment -%}
  V5 renamed three colourways to the supplier's names, but the photographs are SHARED
  media: V3.0, V2.0, the base product and both V5 products are attached to the same
  MediaImage records, and `alt` lives on the record, so one photo has one alt for every
  product. The alt therefore has to keep the original names, and V5 maps its new names
  onto them here. Drops out per colour as the recolour pass adds real frames.
{%- endcomment -%}
{%- assign sq_alt_alias = blank -%}
{%- if sq_combo_all -%}
  {%- assign sq_alt_alias = sq_combo_all.colour_alt_aliases -%}
{%- endif -%}
{%- assign sq_combo_offer = blank -%}
{%- if sq_combo_all -%}
  {%- if sq_combo_all.offers -%}
    {%- assign sq_combo_offer = sq_combo_all.offers[sq_offer_key] -%}
  {%- else -%}
    {%- assign sq_combo_offer = sq_combo_all -%}
  {%- endif -%}
{%- endif -%}
{%- assign sq_gate_colours = '' -%}
{%- if sq_combo_offer and sq_combo_offer.sets -%}
  {%- for sq_s in sq_combo_offer.sets -%}
    {%- for sq_sc in sq_s.colours -%}
      {%- capture sq_sck -%}|{{ sq_sc }}|{%- endcapture -%}
      {%- unless sq_gate_colours contains sq_sck -%}
        {%- assign sq_gate_colours = sq_gate_colours | append: sq_sck -%}
      {%- endunless -%}
    {%- endfor -%}
  {%- endfor -%}
{%- endif -%}
"""

# The owner's call (2026-10-26): a colour that cannot be ordered is not greyed out, it is
# not on the page at all. This is the render-time half - the colour never reaches the DOM.
# The picker does the rest, hiding colours as earlier picks narrow what is still possible.
SKIP_LIQUID = """  {%- if sq_gate_colours != blank -%}
    {%- capture sq_ck -%}|{{ sq_c }}|{%- endcapture -%}
    {%- unless sq_gate_colours contains sq_ck -%}{%- continue -%}{%- endunless -%}
  {%- endif -%}
"""

# The picker needs to know where Length and Size sit to read the shopper's choice: the
# Buy 1 Get 1 supplier sells its Capri cut as different items with fewer colourways, and
# the order line carries the ASIN for the chosen size.
# The client-side gallery filter has the same problem as the Liquid one: it matches a
# photo by `alt contains <selected colour>`, and the alt on the SHARED media carries the
# original colour name. This resolves the selected colour through the same alias map,
# read from the data-clx-combos JSON the section already emits, and falls back to the
# raw name on any error so a missing or malformed map cannot empty the gallery.
ALIAS_JS = """function clxAltName(norm) {
  try {
    if (clxAltName._m === undefined) {
      var el = document.querySelector('[data-clx-combos]');
      var raw = el ? (JSON.parse(el.textContent || '{}').colour_alt_aliases || {}) : {};
      var m = {};
      Object.keys(raw).forEach(function (k) {
        m[normalizeMediaValue(k)] = normalizeMediaValue(raw[k]);
      });
      clxAltName._m = m;
    }
    return clxAltName._m[norm] || norm;
  } catch (e) { return norm; }
}
"""

ALIAS_LIQUID = """  {%- assign sq_calt = sq_c -%}
  {%- if sq_alt_alias -%}
    {%- assign sq_alias_hit = sq_alt_alias[sq_c] -%}
    {%- if sq_alias_hit != blank -%}{%- assign sq_calt = sq_alias_hit -%}{%- endif -%}
  {%- endif -%}
"""

POSITIONS_LIQUID = """{%- assign sq_len_pos = 0 -%}
{%- assign sq_size_pos = 0 -%}
{%- for sq_o in selected_product.options_with_values -%}
  {%- assign sq_on = sq_o.name | downcase -%}
  {%- if sq_on contains 'length' -%}{%- assign sq_len_pos = forloop.index -%}{%- endif -%}
  {%- if sq_on contains 'size' -%}{%- assign sq_size_pos = forloop.index -%}{%- endif -%}
{%- endfor -%}
"""

# Rails beyond the second, the blocked state, and the set line. Everything else is
# already styled by snippets/clx-square-pdp-styles.liquid.
EXTRA_CSS = """
{%- comment -%} V5 additions: more than two rails, and a gate that can refuse one {%- endcomment -%}
<style data-clx-quad-css>
.clx-pair__step[data-clx-step]{position:relative}
/* A colour that cannot be supplied is not shown at all - not crossed out, not greyed.
   `hidden` alone loses to the display rules these swatches already carry, so the class
   does the hiding and has to be able to beat them. */
.clx-gate-off{display:none !important}
.clx-pair__pack{display:flex;align-items:center;gap:7px;margin:10px 0 0;font-size:13px;color:#333}
.clx-pair__packkey{color:#6b6b6b}
.clx-pair__pack b{font-weight:600}
.clx-pair__packwarn{margin:8px 0 0;padding:9px 11px;border-radius:6px;
  background:#fdecec;color:#8c1c1c;font-size:13px;line-height:1.35}
.clx-pair__packwarn[hidden]{display:none}
[data-clx-atc].is-blocked{opacity:.55;cursor:not-allowed}
.clx-pair__badge--inline{margin-left:6px}
</style>
"""

NEW_SETTINGS = [
    {"type": "header", "content": "Multi-pick offer (V5)"},
    {"type": "range", "id": "sq_pick_count", "label": "Colour picks",
     "info": "2 is the Buy 1 Get 1 page. 4 is Buy 2 Get 2 Free.",
     "min": 2, "max": 6, "step": 1, "default": 2},
    {"type": "range", "id": "sq_pick_free_count", "label": "Of those, free",
     "min": 1, "max": 5, "step": 1, "default": 1},
    {"type": "text", "id": "sq_pack_label", "label": "Set label", "default": "Your set"},
    {"type": "textarea", "id": "sq_pack_warn", "label": "Blocked-combination message",
     "info": "Shown when the four colours are not a set the supplier ships.",
     "default": "That mix is not one of our sets. Pick again from the colours still shown."},
]


def build_section():
    src = open(SECTION_IN, encoding="utf-8").read()

    expect_one(src, STEP_START, "two-pick step block start")
    expect_one(src, STEP_END, "pair capture end")
    expect_one(src, "data-clx-pair data-section-id", "pair wrapper")
    expect_one(src, "{% render 'clx-pdp-pair-script'", "pair script render")

    a = src.index(STEP_START)
    b = src.index(STEP_END, a) + len(STEP_END)
    doomed = src[a:b]
    if doomed.count("clx-pair__step--free") != 1 or doomed.count('data-clx-picked="free"') != 2:
        fail("the slice being replaced is not the two-rail block "
             "(%d free steps) - re-read the live section"
             % doomed.count("clx-pair__step--free"))
    out = src[:a] + STEPS_LOOP + src[b:]

    # The quad script boots on its own hook, so the wrapper stops answering to the
    # pair script's. Both scripts on one page would double every add to the bag.
    out = out.replace("data-clx-pair data-section-id", "data-clx-quad data-section-id", 1)
    out = out.replace("{% render 'clx-pdp-pair-script'",
                      "{% render 'clx-pdp-quad-script'", 1)

    # The dev themes available for staging are pre-refactor: their own copy of this
    # section still has these two scripts INLINED, so the snippet files do not exist
    # there. V5 carries its own suffixed copies instead of relying on names the host
    # theme may not have - and because no existing file references the suffixed names,
    # adding them cannot change any page that is already on that theme.
    for base in ("clx-pdp-variant-script", "clx-pdp-shoplook-script"):
        expect_one(out, "{% render '" + base + "'", base + " render")
        out = out.replace("{% render '" + base + "'",
                          "{% render '" + base + "-v5'", 1)

    # ---- the gate: work out this offer's colours, then skip the rest at render time
    HEXMAP = ("{%- assign sq_hexmap = selected_product.metafields.custom"
              ".pdp_swatch_hex_map.value -%}")
    expect_one(out, HEXMAP, "swatch hex map assign")
    out = out.replace(HEXMAP, HEXMAP + "\n" + GATE_LIQUID, 1)

    # ---- photo lookup: match the alt the SHARED media actually carries.
    # Both of these pick a colourway's photos with `alt contains <colour>`, which stops
    # working the moment a V5 name differs from the name on the file. sq_calt is the
    # name to match; it equals sq_c unless the alias map says otherwise.
    ALT_A = ("{%- assign sq_first = true -%}\n"
             "{%- for sq_m in selected_product.media -%}\n"
             "{%- if sq_m.alt and sq_m.alt contains sq_c -%}")
    expect_one(out, ALT_A, "alo media-json alt test")
    out = out.replace(ALT_A,
                      "{%- assign sq_first = true -%}\n" + ALIAS_LIQUID
                      + "{%- for sq_m in selected_product.media -%}\n"
                      "{%- if sq_m.alt and sq_m.alt contains sq_calt -%}", 1)

    ALT_B = ("  {%- for sq_m in selected_product.media -%}\n"
             "    {%- if sq_m.alt and sq_m.alt contains sq_c -%}"
             "{%- assign sq_img = sq_m.preview_image -%}{%- break -%}{%- endif -%}")
    expect_one(out, ALT_B, "swatch thumbnail alt test")
    out = out.replace(ALT_B,
                      ALIAS_LIQUID
                      + "  {%- for sq_m in selected_product.media -%}\n"
                      "    {%- if sq_m.alt and sq_m.alt contains sq_calt -%}"
                      "{%- assign sq_img = sq_m.preview_image -%}"
                      "{%- break -%}{%- endif -%}", 1)

    if "contains sq_c -%}" in out:
        fail("an alt test still matches the raw colour name rather than sq_calt")

    CARDS_HEAD = ("{%- capture sq_pair_cards -%}\n{%- for sq_c in sq_pair_colours -%}\n"
                  "  {%- assign sq_img = blank -%}")
    expect_one(out, CARDS_HEAD, "swatch card loop head")
    out = out.replace(
        CARDS_HEAD,
        "{%- capture sq_pair_cards -%}\n{%- for sq_c in sq_pair_colours -%}\n"
        + SKIP_LIQUID + "  {%- assign sq_img = blank -%}", 1)

    BROWSE_HEAD = ("    {%- for sq_c in sq_pair_colours -%}\n"
                   "      {%- assign sq_hex = '#D9D9D9' -%}")
    expect_one(out, BROWSE_HEAD, "browse row loop head")
    out = out.replace(
        BROWSE_HEAD,
        "    {%- for sq_c in sq_pair_colours -%}\n" + SKIP_LIQUID
        + "      {%- assign sq_hex = '#D9D9D9' -%}", 1)

    # ---- tell the picker where Length and Size are
    WRAP = '<div class="main-product__block clx-pair clx-pair--{{ sq_pair_style }}'
    expect_one(out, WRAP, "pair wrapper open")
    out = out.replace(WRAP, POSITIONS_LIQUID + WRAP, 1)

    POS_ATTR = 'data-colour-position="{{ sq_pair_pos | plus: 1 }}">'
    expect_one(out, POS_ATTR, "colour position attribute")
    out = out.replace(
        POS_ATTR,
        'data-colour-position="{{ sq_pair_pos | plus: 1 }}"\n'
        '     data-length-position="{{ sq_len_pos }}"\n'
        '     data-size-position="{{ sq_size_pos }}">', 1)

    # ---- schema: the two new counts, and a name of its own in the editor
    m = re.search(r"\{%\s*schema\s*%\}(.*?)\{%\s*endschema\s*%\}", out, re.S)
    if not m:
        fail("no schema block found")
    schema = json.loads(m.group(1))
    have = {s.get("id") for s in schema.get("settings", []) if isinstance(s, dict)}
    added = [s for s in NEW_SETTINGS if s.get("id") not in have]
    schema["settings"] = schema.get("settings", []) + added
    schema["name"] = "square hero v5 (4 pick)"
    out = out[:m.start()] + "{% schema %}" + json.dumps(schema, separators=(",", ":")) \
        + "{% endschema %}" + out[m.end():]

    # styles go before the schema, which must stay the last thing in the file
    i = out.index("{% schema %}")
    out = out[:i] + EXTRA_CSS + "\n" + out[i:]

    os.makedirs(os.path.dirname(SECTION_OUT), exist_ok=True)
    open(SECTION_OUT, "w", encoding="utf-8", newline="\n").write(out)
    return out, len(added)


def build_snippet():
    body = open(QUAD_IN, encoding="utf-8").read()
    os.makedirs(os.path.dirname(SNIPPET_OUT), exist_ok=True)
    open(SNIPPET_OUT, "w", encoding="utf-8", newline="\n").write(body)
    return body


def build_template(spec):
    raw = open(TEMPLATE_IN, encoding="utf-8").read()
    head = ""
    m = re.match(r"\s*/\*.*?\*/\s*", raw, re.S)
    if m:
        head = m.group(0)
    data = json.loads(raw[m.end():] if m else raw)

    secs = data["sections"]
    key = None
    for k, s in secs.items():
        if s.get("type") == "clx-square-pdp":
            key = k
            break
    if not key:
        fail("no clx-square-pdp section in the V3 template")

    s = secs[key]
    s["type"] = "clx-square-pdp-v5"
    st = s["settings"]

    st["sq_pick_count"] = spec["picks"]
    st["sq_pick_free_count"] = spec["free"]
    st["sq_pack_label"] = "Your set"
    st["sq_pack_warn"] = ("That mix is not one of our sets. "
                          "Pick again from the colours still shown.")

    # the offer, said the same way everywhere on the page
    st["sq_promo_offer"] = spec["copy"]
    st["sq_promo_offer_code"] = spec["offer"]
    st["promo_text"] = spec["copy"]
    st["offer_text"] = spec["copy"]
    st["sq_pair_offer"] = spec["copy"]
    st["sq_pair_prompt"] = spec["prompt"]
    st["sq_pair_paid_label"] = "Colour"
    st["sq_pair_free_label"] = "Free pair"
    st["sq_pair_free_badge"] = "FREE"
    st["sq_browse_label"] = "Colour"
    st["product_selector"] = spec["handle"]
    st["selected_color"] = "Black"

    # Shop Pay quarters what the bag actually charges - the pairs that are paid for, not
    # every pair in the set. The V3 template carried a two-pair figure for both.
    paid = UNIT_PRICE * (spec["picks"] - spec["free"])
    st["sq_installments"] = ("or 4 interest-free payments of <b>$%.2f</b> "
                             "with Shop Pay" % (paid / 4.0))

    out_path = os.path.join(TEMPLATE_DIR, "product.%s.json" % spec["suffix"])
    out = head + json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    open(out_path, "w", encoding="utf-8", newline="\n").write(out)
    return data, key, out_path


def build_copies():
    """The two snippets V5 carries its own copies of, patched where they need it.

    These used to be copied by hand, which is how the gallery filter kept the plain
    `alt contains selectedColor` test after the colourways were renamed. build.py owns
    them now so the patch cannot be lost on the next copy.
    """
    made = []
    for base in ("clx-pdp-variant-script", "clx-pdp-shoplook-script"):
        body = open(os.path.join(SRC, "live", base + ".liquid"),
                    encoding="utf-8").read()
        if base == "clx-pdp-variant-script":
            HOOK = "function updateProductMedia(variant) {"
            expect_one(body, HOOK, "updateProductMedia")
            body = body.replace(HOOK, ALIAS_JS + HOOK, 1)

            TEST = ("var alt = normalizeMediaValue(item.getAttribute('data-media-alt'));"
                    "\nreturn alt && alt.indexOf(selectedColor) !== -1;")
            expect_one(body, TEST, "gallery alt filter")
            body = body.replace(
                TEST,
                "var alt = normalizeMediaValue(item.getAttribute('data-media-alt'));"
                "\nreturn alt && alt.indexOf(clxAltName(selectedColor)) !== -1;", 1)

            if "indexOf(selectedColor)" in body:
                fail("the gallery filter still matches the unaliased colour name")
        out = os.path.join(DIST, "snippets", base + "-v5.liquid")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "w", encoding="utf-8", newline="\n").write(body)
        made.append((base + "-v5.liquid", len(body)))
    return made


def main():
    sec, added = build_section()
    snip = build_snippet()
    copies = build_copies()
    built = [(spec,) + build_template(spec) for spec in OFFERS]

    # ---- the checks that would have caught every way this can go quietly wrong
    problems = []
    gate = json.load(open(os.path.join(HERE, "data", "allowed-colour-sets.json"),
                          encoding="utf-8"))
    palette = gate.get("palette", [])
    for spec, tpl, key, path in built:
        sset = tpl["sections"][key]["settings"]
        if sset.get("sq_pick_count") != spec["picks"]:
            problems.append("%s: pick count is not %d" % (spec["suffix"], spec["picks"]))
        if sset.get("sq_pick_free_count") != spec["free"]:
            problems.append("%s: free count is not %d" % (spec["suffix"], spec["free"]))
        if sset.get("sq_promo_offer_code") != spec["offer"]:
            problems.append("%s: offer code is not %s" % (spec["suffix"], spec["offer"]))
        if tpl["sections"][key]["type"] != "clx-square-pdp-v5":
            problems.append("%s: still points at the V3 section" % spec["suffix"])
        # every offer in the data must have sets of the right width, or the picker drops
        # them all at runtime and the page silently loses its gate
        off = (gate.get("offers") or {}).get(spec["offer"])
        if not off:
            problems.append("%s: no %s offer in allowed-colour-sets.json"
                            % (spec["suffix"], spec["offer"]))
            continue
        if off.get("picks") != spec["picks"]:
            problems.append("%s: data says %s picks, template says %s"
                            % (spec["suffix"], off.get("picks"), spec["picks"]))
        bad = [s for s in off["sets"] if len(s["colours"]) != spec["picks"]]
        if bad:
            problems.append("%s: %d set(s) are not %d colours wide"
                            % (spec["suffix"], len(bad), spec["picks"]))
        stray = sorted({c for s in off["sets"] for c in s["colours"]} - set(palette))
        if stray:
            problems.append("%s: set colours outside the palette: %s"
                            % (spec["suffix"], ", ".join(stray)))
    if "data-clx-pair data-section-id" in sec:
        problems.append("section still carries the pair hook")
    if "clx-pdp-pair-script" in sec:
        problems.append("section still renders the pair script")
    if sec.count("data-clx-step=") != 1:
        problems.append("expected one data-clx-step in the loop")
    if "{%- endfor -%}" not in STEPS_LOOP:
        problems.append("rail loop is not closed")
    for tag in ("{% schema %}", "{% endschema %}"):
        if sec.count(tag) != 1:
            problems.append("schema tag %s appears %d times" % (tag, sec.count(tag)))
    if not sec.rstrip().endswith("{% endschema %}"):
        problems.append("schema is not the last thing in the section")
    if "data-clx-quad-js" not in snip:
        problems.append("quad script lost its marker")
    if "addAllPairs" not in snip:
        problems.append("quad script lost its bag builder")
    # the hide-not-grey rule, in both halves
    if "clx-gate-off" not in snip:
        problems.append("picker no longer hides unavailable colours")
    if "is-blocked" in snip.replace("btn.classList.toggle('is-blocked'", ""):
        problems.append("picker still greys colours out somewhere")
    if sec.count("{%- continue -%}") != 2:
        problems.append("expected the render-time colour skip in both loops, found %d"
                        % sec.count("{%- continue -%}"))
    for attr in ('data-length-position="{{ sq_len_pos }}"',
                 'data-size-position="{{ sq_size_pos }}"',
                 "{{ sq_combo_all | json }}"):
        if attr not in sec:
            problems.append("section is missing " + attr)

    # Liquid balance on the block we wrote, which is the only part that is new
    opens = len(re.findall(r"{%-?\s*(if|for|unless|case|capture|comment)\b", STEPS_LOOP))
    closes = len(re.findall(r"{%-?\s*end(if|for|unless|case|capture|comment)\b", STEPS_LOOP))
    if opens != closes:
        problems.append("rail loop opens %d blocks and closes %d" % (opens, closes))

    print("section  -> %s  (%d bytes, +%d settings)" % (SECTION_OUT, len(sec), added))
    print("snippet  -> %s  (%d bytes)" % (SNIPPET_OUT, len(snip)))
    for spec, _t, _k, path in built:
        off = (gate.get("offers") or {}).get(spec["offer"], {})
        colours = sorted({c for s in off.get("sets", []) for c in s["colours"]})
        print("template -> %s  (%s, %d picks, %d free, %d sets, %d colours: %s)"
              % (path, spec["offer"], spec["picks"], spec["free"],
                 len(off.get("sets", [])), len(colours), ", ".join(colours)))
    if problems:
        for p in problems:
            sys.stderr.write("FAIL: " + p + "\n")
        raise SystemExit(1)
    print("checks: ok")


if __name__ == "__main__":
    main()
