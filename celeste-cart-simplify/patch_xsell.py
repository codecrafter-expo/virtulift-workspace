# -*- coding: utf-8 -*-
"""
PDP cross-sell rail -> cart-grade card + quick view.

Round 26 (2026-10-06). Two passes, both recorded here:

  pass 1  the rail sent every tap to a product page. The bag's "Complete Your Fit" opens
          assets/hl-quick.js instead and never leaves the page. hl-quick.css / hl-quick.js are
          ALREADY on every page (sections/hl-drawer loads them, verified on the live PDP), so
          the rail needed only a [data-hl-quick] trigger, a config block, and a click target
          covering the whole card.

  pass 2  owner asked for the bag's CARD too: the "+" affordance, and title -> price -> offer
          instead of price -> offer -> title. Tokens below are measured from the LIVE bag
          (.hl-cyf__* in assets/hl-bag.css + snippets/hl-rec-card.liquid) on 2026-10-06:

              item          #FFF, 1px solid rgb(229,224,213), radius 10px, overflow hidden
              media         aspect-ratio 4/5, bg rgb(237,237,235)
              quick-add     absolute right/bottom, 36x36 box, padding 4px
                add         28x28, radius 27px, bg rgb(65,65,65), white glyph
              h4 title      12px / 15px, weight 700, padding 8px 8px 0
              price row     flex wrap, gap 4px, padding 2px 8px 8px, 12px, rgb(102,102,102)
                s           weight 400, line-through          <- compare comes FIRST
                final       weight 600
                discount    10.5px, weight 600, rgb(151,27,27), flex 0 0 100% (own line)

NOT IDEMPOTENT - it rebases new/sections/pdp-cross-sell-tabs.liquid from live/ itself, but
new/assets/hl-quick.js must be the deployed copy before the run:
    cp deployed/assets/hl-quick.js new/assets/hl-quick.js && python patch_xsell.py
"""
import io, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def rd(p): return io.open(p, encoding='utf-8', newline='').read()

def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='').write(s)

def sub(s, old, new, count, label):
    n = s.count(old)
    assert n == count, 'ANCHOR %s: expected %d occurrence(s), found %d' % (label, count, n)
    return s.replace(old, new)

def splice(s, start, end, new, label):
    """Replace everything from `start` through the end of `end`, both unique."""
    assert s.count(start) == 1, 'SPLICE %s: start not unique (%d)' % (label, s.count(start))
    assert s.count(end) == 1, 'SPLICE %s: end not unique (%d)' % (label, s.count(end))
    i = s.index(start)
    j = s.index(end) + len(end)
    assert j > i, 'SPLICE %s: end precedes start' % label
    return s[:i] + new + s[j:]

SRC = 'live/sections/pdp-cross-sell-tabs.liquid'
DST = 'new/sections/pdp-cross-sell-tabs.liquid'
os.makedirs('new/sections', exist_ok=True)
shutil.copyfile(SRC, DST)
x = rd(DST)
# Pinned pre-patch copy of hl-quick.js. It is NOT deployed/ on purpose: deployed/ records
# what push_live.py last sent, and a concurrent session's push_live.py run overwrote it
# with THIS script's own output on 2026-10-06, destroying the baseline mid-build.
# Recovered from theme 146170478643 (a copy of live taken before the rail work).
j = rd('xsell-base/assets/hl-quick.js')

# =========================================================================================
# PHASE 1 - hl-quick.js: optional colour preselect + a per-trigger "never auto-add".
# Both are additive and attribute-gated, so the bag is untouched: no bag card sets either.
# =========================================================================================
j = sub(
    j,
    "  var state = { p: null, chosen: {}, busy: false, thumb: null,\n"
    "                hasChart: false, handle: null, chartHtml: null };",
    "  var state = { p: null, chosen: {}, busy: false, thumb: null,\n"
    "                hasChart: false, handle: null, chartHtml: null, preColor: null, noAdd: false };",
    1, 'js/state')

j = sub(
    j,
    "  function openFor(handle, swapped) {\n"
    "    state.p = null; state.chosen = {}; state.busy = false;",
    "  function openFor(handle, swapped, preColor, noAdd) {\n"
    "    state.p = null; state.chosen = {}; state.busy = false;",
    1, 'js/openFor-sig')

j = sub(
    j,
    '    state.swapped = swapped;        // so "Try again" reproduces the original intent exactly',
    '    state.swapped = swapped;        // so "Try again" reproduces the original intent exactly\n'
    '    state.preColor = preColor || null;   // colour already chosen on a rail card, if any\n'
    '    state.noAdd = !!noAdd;               // trigger that must always show the sheet, never add',
    1, 'js/openFor-precolor')

# The auto-add is right for the bag's "+", which is a quick-ADD affordance. It is wrong for a
# tile whose whole surface reads as "show me this product": on the PDP rail the single-variant
# UltraSculpt Everyday Legging added itself and bounced the shopper to /cart before they had
# seen anything. Measured on staging 2026-10-06.
j = sub(
    j,
    "      if (!swapped && (p.options || []).every(function (o) { return state.chosen[o.name]; })) {\n"
    "        var v = current();\n"
    "        if (v && v.available) { add(); return; }\n"
    "      }\n"
    "      render();",
    "      if (!swapped && !state.noAdd && (p.options || []).every(function (o) { return state.chosen[o.name]; })) {\n"
    "        var v = current();\n"
    "        if (v && v.available) { add(); return; }\n"
    "      }\n"
    "      /* The colour the shopper already picked on a rail card, carried into the sheet.\n"
    "         Matched against the real option values, so a colour this product does not have is\n"
    "         ignored rather than leaving the sheet on a combination that resolves to nothing. */\n"
    "      if (state.preColor) {\n"
    "        var want = String(state.preColor).trim().toLowerCase();\n"
    "        (p.options || []).forEach(function (o) {\n"
    "          var nm = String(o.name || '').toLowerCase();\n"
    "          if (nm.indexOf('color') < 0 && nm.indexOf('colour') < 0) return;\n"
    "          (o.values || []).forEach(function (ov) {\n"
    "            if (String(ov.value).trim().toLowerCase() === want) state.chosen[o.name] = ov.value;\n"
    "          });\n"
    "        });\n"
    "      }\n"
    "      render();",
    1, 'js/precolor-apply')

j = sub(
    j,
    "        state.hasChart = trigger.getAttribute('data-hl-sizechart') === '1';\n"
    "        openFor(handle);",
    "        state.hasChart = trigger.getAttribute('data-hl-sizechart') === '1';\n"
    "        openFor(handle, false, trigger.getAttribute('data-hl-quick-color'),\n"
    "                trigger.hasAttribute('data-hl-quick-noadd'));",
    1, 'js/click')

j = sub(
    j,
    "      if (state.handle) openFor(state.handle, state.swapped);",
    "      if (state.handle) openFor(state.handle, state.swapped, state.preColor, state.noAdd);",
    1, 'js/retry')

wr('new/assets/hl-quick.js', j)

# =========================================================================================
# PHASE 2 - the card, rebuilt to the bag's.
# The whole interior is replaced in one splice: the old markup had TWO anchors (image, title)
# with the price and the offer in dead space between them, and the title last.
# Swatches and the ATC form stay OUTSIDE the anchor - they are controls, not navigation.
# Both data-card-url and data-card-title-url ride on the merged anchor because the swatch
# handler rewrites href through querySelectorAll('[data-card-url], [data-card-title-url]').
# =========================================================================================
CARD_START = ('                          <a\n'
              '                            class="pdp-cross-sell-card-image-link"\n')
CARD_END = ('                              <span class="pdp-cross-sell-card-title">{{ cross_product.title }}</span>\n'
            '                            </a>\n'
            '                          {%- endif -%}\n')

NEW_CARD = """                          {%- comment -%}
                            cl 2026-10-06: rebuilt to the bag's "Complete Your Fit" card -
                            media with a "+" bottom-right, then TITLE, then one price row
                            carrying <s>compare</s>, the final price, and the offer on its own
                            line. The old order (price, offer, title) read as three unrelated
                            lines and buried the product name under a discount string.

                            ONE anchor, so the whole tile - the "+" included - opens the
                            quick-view sheet that assets/hl-quick.js renders. It stays a real
                            href: with JS off, or when the sheet's three fetch attempts all
                            fail, the shopper still lands on the product page.

                            data-hl-quick-noadd is REQUIRED here. Without it a product whose
                            options have one value each (the single-variant UltraSculpt
                            Everyday Legging) is added to the bag by the mere act of opening
                            the sheet, and the shopper is sent to /cart having seen nothing.
                          {%- endcomment -%}
                          {%- assign show_card_promo = false -%}
                          {%- if section.settings.show_promo_badge and card_promo_label != blank -%}
                            {%- assign show_card_promo = true -%}
                          {%- endif -%}
                          <a
                            class="pdp-cross-sell-card-link"
                            href="{{ rec_url }}"
                            aria-label="View {{ cross_product.title | escape }}"
                            data-card-url
                            data-card-title-url
                            data-hl-quick="{{ cross_product.handle }}"
                            {%- if default_color_value != blank %} data-hl-quick-color="{{ default_color_value | escape }}"{% endif -%}
                            {%- if cross_product.metafields.custom.pdp_size_chart_data != blank %} data-hl-sizechart="1"{% endif -%}
                            data-hl-quick-noadd
                          >
                            <div class="pdp-cross-sell-card-image">
                              {%- if rec_image -%}
                                <img src="{{ rec_image | image_url: width: 600 }}" alt="{{ cross_product.title | escape }}" loading="lazy" data-card-image>
                              {%- else -%}
                                {{ 'product-1' | placeholder_svg_tag: 'pdp-cross-sell-placeholder' }}
                              {%- endif -%}
                              {%- comment -%}
                                Decorative: the anchor around it is what opens the sheet, so the
                                glyph is aria-hidden and pointer-events:none. It is an
                                affordance, not a second control.
                              {%- endcomment -%}
                              <span class="pdp-cross-sell-card-quick-add" aria-hidden="true">
                                <span class="pdp-cross-sell-card-add">
                                  <svg width="15" height="15" viewBox="0 0 12 12" focusable="false" aria-hidden="true"><path d="M6 1.5v9M1.5 6h9" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/></svg>
                                </span>
                              </span>
                            </div>

                            {%- if section.settings.show_product_title -%}
                              <h4 class="pdp-cross-sell-card-title"><span>{{ cross_product.title }}</span></h4>
                            {%- endif -%}

                            {%- if section.settings.show_price or show_card_promo -%}
                              <div class="pdp-cross-sell-card-price-row" data-card-price-row>
                                {%- if section.settings.show_price -%}
                                  {%- if rec_variant -%}
                                    {%- comment -%}
                                      Compare BEFORE the price, as the bag has it. The element is
                                      always emitted (hidden when there is nothing to strike) so
                                      the swatch handler's [data-card-compare] lookup keeps
                                      working after a colour change.
                                    {%- endcomment -%}
                                    {%- if section.settings.show_compare_price and rec_variant.compare_at_price > rec_variant.price -%}
                                      <s class="pdp-cross-sell-card-compare" data-card-compare>{{ rec_variant.compare_at_price | money }}</s>
                                    {%- else -%}
                                      <s class="pdp-cross-sell-card-compare is-hidden" data-card-compare></s>
                                    {%- endif -%}
                                    <span class="pdp-cross-sell-card-price" data-card-price>{{ rec_variant.price | money }}</span>
                                  {%- else -%}
                                    <span class="pdp-cross-sell-card-price" data-card-price>{{ cross_product.price | money }}</span>
                                  {%- endif -%}
                                {%- endif -%}
                                {%- if show_card_promo -%}
                                  <span class="pdp-cross-sell-card-promo">{{ card_promo_label }}</span>
                                {%- endif -%}
                              </div>
                            {%- endif -%}
                          </a>
"""
x = splice(x, CARD_START, CARD_END, NEW_CARD, 'card')

# default_color_value is resolved below the old anchor position; the merged anchor needs it in
# its attributes, so leave a note at the point of resolution.
x = sub(
    x,
    "                        {%- assign default_color_value = blank -%}\n"
    "                        {%- if color_option != blank and rec_variant -%}\n"
    "                          {%- assign default_color_value = rec_variant.options[color_option_index] -%}\n"
    "                        {%- endif -%}\n",
    "                        {%- assign default_color_value = blank -%}\n"
    "                        {%- if color_option != blank and rec_variant -%}\n"
    "                          {%- assign default_color_value = rec_variant.options[color_option_index] -%}\n"
    "                        {%- endif -%}\n"
    "                        {%- comment -%}\n"
    "                          Carried onto the anchor as data-hl-quick-color so the sheet opens on\n"
    "                          the colour the card is showing, not on the product's first variant.\n"
    "                        {%- endcomment -%}\n",
    1, 'liquid/resolve-note')

# =========================================================================================
# PHASE 3 - the swatch keeps data-hl-quick-color honest.
# Picking a colour already rewrites the card's href, image and price. Without this the sheet
# would still open on the ORIGINAL colour - the "Black shows purple" class of defect fixed in
# hl-quick-data on 2026-10-06, re-introduced one layer up.
# =========================================================================================
x = sub(
    x,
    """            if (variantUrl) {
              card.querySelectorAll('[data-card-url], [data-card-title-url]').forEach(function(link) {
                link.setAttribute('href', variantUrl);
              });
            }""",
    """            if (variantUrl) {
              card.querySelectorAll('[data-card-url], [data-card-title-url]').forEach(function(link) {
                link.setAttribute('href', variantUrl);
              });
            }

            /* Keep the quick-view trigger on the colour the card is now showing. */
            var colorValue = swatch.getAttribute('data-color-value');
            if (colorValue) {
              card.querySelectorAll('[data-hl-quick]').forEach(function(trigger) {
                trigger.setAttribute('data-hl-quick-color', colorValue);
              });
            }""",
    1, 'js/swatch-color')

# =========================================================================================
# PHASE 4 - the quick-view config block.
# assets/hl-quick.js reads [data-hl-quick-config] for the money format and the store root; on
# a PDP there was none, so it formatted money from a hardcoded "${{amount}}".
# =========================================================================================
x = sub(
    x,
    "{%- if section.settings.enable_section -%}\n"
    "  {%- assign selected_product = section.settings.selected_product | default: product -%}",
    "{%- if section.settings.enable_section -%}\n"
    "  {%- comment -%}\n"
    "    cl 2026-10-06: config for assets/hl-quick.js, which renders the quick-view sheet the\n"
    "    cards below open. Without it the sheet formats money from a hardcoded default instead\n"
    "    of shop.money_format. The bag emits the same block; the two never co-exist on a page.\n"
    "  {%- endcomment -%}\n"
    "  <script type=\"application/json\" data-hl-quick-config>\n"
    "    {\n"
    "      \"rootUrl\": {{ routes.root_url | json }},\n"
    "      \"moneyFormat\": {{ shop.money_format | strip_html | json }},\n"
    "      \"reviewAvatars\": [],\n"
    "      \"reviewStats\": []\n"
    "    }\n"
    "  </script>\n"
    "  {%- assign selected_product = section.settings.selected_product | default: product -%}",
    1, 'liquid/config')

# =========================================================================================
# PHASE 5 - CSS, appended as one override block rather than ten surgical edits.
# Same selector prefix as the rules above it, so equal specificity and later-wins; being last
# in the sheet it also beats the @media font multipliers, which is deliberate - the bag uses
# ONE type scale at every width and so does this now.
# =========================================================================================
CSS = """
    /* ======================================================================
       CART PARITY - cl 2026-10-06.
       Every value here was measured on the LIVE bag's .hl-cyf__* card, not
       chosen. Appended last on purpose: it supersedes the per-breakpoint font
       multipliers further up, because the bag renders one scale at 107px and
       at 698px alike and the owner asked for that card.
       ONE deliberate deviation: the "+" is 36px here, not the bag's 28px -
       the owner asked for a bigger target. 36px on a 156px card is 23% of the
       card width, against the bag's 28-on-107 at 26%, so it is still the
       smaller affordance proportionally.
       ====================================================================== */
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card {
      box-sizing: border-box;
      background: #FFF;
      border: 1px solid rgb(229, 224, 213);
      border-radius: 10px;
      overflow: hidden;
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-link {
      display: block;
      color: inherit;
      text-decoration: none;
      cursor: pointer;
      /* iOS paints a grey block over the whole tile on tap without this, which
         reads as a broken card rather than a press. */
      -webkit-tap-highlight-color: transparent;
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-image {
      position: relative;
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-quick-add {
      position: absolute;
      right: 0;
      bottom: 0;
      width: 44px;
      height: 44px;
      padding: 4px;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
    }

    /* CONTRAST. The bag's rgb(65,65,65) disc works there because the bag sits on white.
       On the rail it floats over the product photo, and the owner reported it as hard to
       see: mid-grey on a light-grey studio background is low contrast, and on the black
       legging shot the disc is LIGHTER than what is behind it, so it reads as a smudge.
       Near-black fill + a white ring is the pairing that survives both - the ring carries
       it on dark photos, the fill on light ones - and the shadow lifts it off busy areas. */
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-add {
      box-sizing: border-box;
      width: 36px;
      height: 36px;
      border-radius: 50%;
      background: #111111;
      /* !important, and the stroke restated below. The glyph is drawn with
         stroke="currentColor", and a broader PDP rule
         (.pp-section-<id> ... -> var(--pp-body-color)) also matches this element and
         outranks a two-class selector. Every OTHER property in this rule applied, so the
         disc looked right while the "+" inside it rendered #333 on #111 - a dark glyph on
         a near-black disc, invisible at every width. Verifying the background and border
         is not the same as verifying the mark. */
      color: #FFFFFF !important;
      border: 2px solid rgba(255, 255, 255, 0.92);
      box-shadow: 0 2px 6px rgba(0, 0, 0, 0.30);
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-add svg,
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-add svg path {
      stroke: #FFFFFF !important;
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} h4.pdp-cross-sell-card-title {
      margin: 0;
      padding: 8px 8px 0;
      font-size: var(--pdp-cross-title-size);
      line-height: 1.25;
      font-weight: 700;
      color: var(--pdp-cross-text-color);
    }

    /* TWO lines, where the bag clamps to one. The bag's names sit on a 698px row;
       these cards are 188px desktop / 156px mobile, where one line truncates almost
       every title ("Everyday High-Waisted Poc..."). The min-height reserves both
       lines so cards in a row still align. */
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-title span {
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      min-height: calc(var(--pdp-cross-title-size) * 2.5);
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-price-row {
      margin: 0;
      padding: 2px 8px 8px;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 4px;
      font-size: var(--pdp-cross-price-size);
      line-height: 1.2;
    }

    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-price {
      font-size: var(--pdp-cross-price-size);
      line-height: 1.2;
      font-weight: 600;
      color: var(--pdp-cross-sale-color);
    }

    /* Same size as the price, as the bag has it - the weight carries the contrast,
       not the size. */
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-compare {
      font-size: var(--pdp-cross-price-size);
      line-height: 1.2;
      font-weight: 400;
      color: var(--pdp-cross-compare-color);
      text-decoration: line-through;
    }

    /* flex 0 0 100% puts the offer on its own line under the prices. */
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-card-promo {
      flex: 0 0 100%;
      min-width: 0;
      margin: 0;
      font-size: var(--pdp-cross-promo-size);
      line-height: 1.33;
      font-weight: 600;
      color: #971B1B;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    /* Inset to the same 8px gutter as the text, and inside the card's new border.
       The bag's card has no swatches; these stay because they drive
       data-hl-quick-color, which is what makes the sheet open on the right colour. */
    .pdp-cross-sell-tabs-section-{{ section.id }} .pdp-cross-sell-swatches {
      margin: 0;
      padding: 0 8px 10px;
    }
  </style>"""
x = sub(x, "\n  </style>", CSS, 1, 'css/append')

# =========================================================================================
# PHASE 6 - the promo size setting needs half-pixel steps.
# The bag's offer line is 10.5px (0.875 of its 12px price row). This slider was min 9 / max 18
# / step 1, so 10.5 was not expressible and the template would have had to settle for 11.
# =========================================================================================
PROMO_SETTING = ('      "id": "card_promo_font_size",\n'
                 '      "label": "Card promo font size",\n'
                 '      "min": 9,\n'
                 '      "max": 18,\n'
                 '      "step": %s,')
x = sub(x, PROMO_SETTING % '1', PROMO_SETTING % '0.5', 1, 'schema/promo-step')

wr(DST, x)

print('patched  new/assets/hl-quick.js                    %7d bytes' % len(j))
print('patched  new/sections/pdp-cross-sell-tabs.liquid   %7d bytes' % len(x))
