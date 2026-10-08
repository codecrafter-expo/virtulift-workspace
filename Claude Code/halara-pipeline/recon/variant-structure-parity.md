Recon complete. Here is the technical map.

---

# Variant / option-structure parity with Halara — recon report

All paths below are under `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28/`. Nothing was edited.

---

## 1. Variant structure TODAY (Admin API 2024-10, shop `5k20rb-1r.myshopify.com` / "Celeste L'Amour")

### The four named products

| handle | title | status | templateSuffix | options (in order) | variants |
|---|---|---|---|---|---|
| `celeste-socinched-…-ultrasculpt-leggings-10-556` | UltraSculpt™ Lift Legging | ACTIVE | `buy-2-get-1-free` | **1 Color**, **2 Size** | 110 |
| `ultrasculpt-everyday-legging-b2g1f-49-95` | UltraSculpt™ Everyday Legging | ACTIVE | `buy-2-get-1-free` | **1 Color**, **2 Size** | 125 |
| `tc-test-ultrasculpt-high-rise` | UltraSculpt™ Leggings High Rise (Test) | UNLISTED | *(none → `product.json`)* | **1 Color**, **2 Size** | 108 |
| `celeste-mid-rise-button-zipper-side-pocket-corduroy-casual-pants` | Corduroy Mid-Rise Pant | ACTIVE | `buy-2-get-1-free` | **1 Color**, **2 Size** | 80 |

Full option values:

**`celeste-socinched-…-10-556`** (gid 7844806557747)
- `Color` (22): Volcanic Ash | Black | Carbon | Mood Indigo | Dawn Brown | Blackberry Cordial | Deep Woodland Green | Hazelnut Black | Fusion Coral | June Bug | Night's Purple | Aura Orange | Pink Power | Vallarta Blue | Red Plum | Evening Red | Whale Blue | Falling Gray Purple | Grass Grey Green | Kashmir | Thick Earthy Brown | Silent Blue
- `Size` (5): XS | S | M | L | XL
- tags: `4 For $118`, `badge:Best Seller`, `hl-bestsellers`, `hl-butt-lifting`, `hl-halara`, `hl-high-waisted`, `hl-pocket`, `hl-tummy-control`, `hl-ultrasculpt`, `promo: Buy 2 For $59`

**`ultrasculpt-everyday-legging-b2g1f-49-95`**
- `Color` (25): Dawn Brown | Black | Carbon | Mood Indigo | Volcanic Ash | Hot Fudge | Hazelnut Black | Night's Purple | Deep Woodland Green | Aura Orange | June Bug | Evening Red | Silent Blue | Whale Blue | Blue Flower Gray | Vallarta Blue | Pink Power | Red Plum | Falling Gray Purple | Thick Earthy Brown | Grass Grey Green | Iceberg Green | Kashmir | Woodsmoke | Buckskin
- `Size` (5): XS | S | M | L | XL
- tags: `4 For $118`, `badge:Best Seller`, `hl-bestsellers`, `promo: Buy 2 For $59`

**`tc-test-ultrasculpt-high-rise`** — the only one with Halara-style bracket labels
- `Color` (18): Black | Carbon | Mood Indigo | Deep Woodland Green | Hot Fudge | Volcanic Ash | Vallarta Blue | Aura Orange | Evening Red | Night's Purple | Blue Flower Gray | Blackberry Cordial | Red Plum | Pink Power | Silent Blue | Grass Grey Green | Woodsmoke | Dawn Brown
- `Size` (6): **XS(0/2) | S(4/6) | M(8/10) | L(12/14) | XL(16) | XXL**
- tags: `tc-ladder:leggings-core`, `tc-test`

**`celeste-mid-rise-…-corduroy-casual-pants`**
- `Color` (16): Acorn | Black | Hazel Mist Green | Rifle Green | Amber Gold | Demitasse | Foggy Blue | Phantom | Pomegranate | Blue Flower Gray | Baked Clay | White Swan | Desert Sand | Boa | Baked Apple | Fedora Red Purple
- `Size` (5): XS | S | M | L | XL
- tags: `badge:Best Seller`, `hl-bestsellers`, `hl-halara`, `promo: Buy 2 Get 1 Free`

### Catalog-wide (all 408 products in the shop, paged)

- Option-name tuples: `('Color','Size')` ×394, `('Size',)` ×6, `('Title',)` ×3, `('Team Name','Size','Color')` ×2, `('Color',)` ×2, `('Size','Color')` ×1.
- **Only 2 products in the whole store have 3 options** (`ref-amz-b08fm4lvb6`, `4-pack-leggings-for-women-…`), and both are Amazon reference imports.
- **No product anywhere has an option named `Length`.** Not one.
- templateSuffix distribution: `buy-2-get-1-free` 192, `gs-pdp` 170, `vuori-with-true-classic` 24, none 14, `amazon-true-classic` 3, `""` 2, plus 4 one-offs.
- Distinct Size value sets include `XS(0/2) | S(4/6) | M(8/10) | L(12/14) | XL(16) | XXL` on **29 products**, and the same plus `Mixed` on 3. So the Halara `XS(0/2)`-style labelling already exists; what the screenshot adds beyond that is `2X` / `3X` (the store's 3XL products use `3XL`, not `3X`).
- Variant counts: max **192**, **59 products already exceed 100 variants**, **none exceed 250**.

### The real constraint on API version 2024-10

Queried directly rather than assumed:

```
{ shop { resourceLimits { maxProductOptions maxProductVariants } } }
→ { "maxProductOptions": 3, "maxProductVariants": 2048 }
```

So this shop is on the **new variant limits**: **3 options max, 2048 variants max**, and that is already in force — the 110/125/108-variant products above are live proof that the legacy 100 cap does not apply here.

**Is Colour × Length × Size feasible?** At the platform level, yes, comfortably:
- 3 options is exactly the ceiling — Colour + Length + Size consumes *all three*. There is no room for a fourth dimension (no "Pack", no "Inseam" alongside).
- Screenshot matrix = 22 colours × 7 lengths × 8 sizes = **1,232 variants ≤ 2048**. Even 25 × 7 × 8 = 1,400 fits. You run out of room around 25 × 7 × 12.

**The binding constraint is not the Admin API, it is Liquid.** `product.variants` in Liquid is capped (250), and this theme dumps the *entire* variant list into the page twice:
- `sections/shopdev-halara-legging-product-page-new.liquid:1736` — `{% for v in selected_product.variants %}` into `ProductJson-{section.id}`, which is the **only** client source for variant resolution (read at :2139).
- `snippets/gs-purchase.liquid:687` — same pattern into `[data-gs-purchase-data]`.

Additionally `gs-purchase.liquid:211` and `:287` each run a **full `for v in product.variants` scan inside a per-value loop** — that is O(colours × variants) and O(sizes × variants) of Liquid per render. At 22×1232 that is ~27k iterations for the swatch loop alone. Today's worst case is 25×125 ≈ 3k.

Because the store has **never shipped a product above 250 variants**, the 250 cap is untested on this theme. A 1,232-variant product is the first thing that would hit it, and the failure mode is silent: `ProductJson` would contain a truncated variant array, `findVariant()` (`:2181`) would return `null` for the missing combinations, and the size tiles for them would go grey via `updateSizeAvailability()` (`:2213`). Verify with a real >250-variant draft before committing to a full matrix; the safe design is ≤250 variants (e.g. 22 × 7 × 8 = 1232 is *not* safe; 5 colours × 7 lengths × 7 sizes = 245 is).

---

## 2. Where the buy-box renders option selectors, for the suffixes actually in use

Two entirely different buy-boxes are live. The reference products use the **first**, not `gs-purchase`.

### 2a. `templateSuffix = buy-2-get-1-free` (192 products — including 3 of the 4 named)

`templates/product.buy-2-get-1-free.json:4` → section `shopdev-halara-legging-product-page-new`.

**The three-option picker already exists and is already wired into this exact template.** Block order from `templates/product.buy-2-get-1-free.json`:

```
color_selector_6kcphi  -> color_selector   {"show_selected_label": true, "color_swatch_style": "solid", …}
length_selector_t7HknA -> length_selector  {"show_selected_label": true}
size_selector_mCbmBX   -> size_selector    {"heading": "Select Size (US)", "size_chart_label": "Size Chart", "size_chart_url": ""}
clx_fit_cue            -> custom_liquid    (fit cue line)
add_to_bag_p4Lym4      -> add_to_bag       {"add_to_cart_text": "+ ADD TO BAG", "sold_out_text": "SOLD OUT"}
…
size_chart_modal_Ghb9bK-> size_chart_modal {"enable_size_chart": true, "size_chart_title": "Size Chart", …}
```

That is the screenshot, element for element — including the literal strings `"Select Size (US)"`, `"Size Chart"` and `"+ ADD TO BAG"`. **`length_selector` renders nothing today for one reason only: no product has an option named `Length`.**

`length_selector` — `sections/shopdev-halara-legging-product-page-new.liquid:1156-1181`:

```liquid
{%- when 'length_selector' -%}
{% for option in selected_product.options_with_values %}
{% assign option_name_lower = option.name | downcase %}
{% if option_name_lower == 'length' %}
<div class="main-product__block pdp-option-block pdp-length-option-block" … data-hl-block="{{ block.type }}">
<div class="pdp-option-heading-row">
<span class="pdp-option-heading">{{ option.name }}</span>
{% if block.settings.show_selected_label %}
<span class="pdp-option-selected-label" id="pdp-length-label-{{ section.id }}">{{ current_variant.options[forloop.index0] }}</span>
{% endif %}
</div>
<div class="pdp-option-button-grid">
{% for value in option.values %}
<button type="button" class="pdp-size-btn pdp-option-selector {% if is_current %}active{% endif %}"
data-option-position="{{ option.position }}"
data-option-value="{{ value }}"
data-section-id="{{ section.id }}">{{ value }}</button>
```

`size_selector` with the Size Chart link — `:1182-1212`:

```liquid
{%- when 'size_selector' -%}
{% if option_name_lower == 'size' %}
<div class="main-product__block pdp-option-block pdp-size-option-block" … >
<div class="pdp-size-heading-row">
<span class="pdp-size-heading-left">
<span class="pdp-option-heading">{{ block.settings.heading | default: 'Select Size (US)' }}</span>
<span class="pdp-option-selected-label pdp-selected-size-label" id="pdp-size-label-{{ section.id }}">…</span>
</span>
{% if block.settings.size_chart_label != blank %}
<button type="button" class="pdp-size-chart-link" data-size-chart-open="{{ section.id }}" aria-controls="pdp-size-chart-modal-{{ section.id }}">{{ block.settings.size_chart_label }}</button>
{% endif %}
</div>
<div class="pdp-option-button-grid">
… <button type="button" class="pdp-size-btn pdp-option-selector …"><span>{{ value }}</span></button>
</div>
<p class="pdp-size-error" id="pdp-size-error-{{ section.id }}" role="alert" hidden>Please Select Size</p>
```

Tiles + 3-column grid, from `snippets/celeste-pdp-new-styles.liquid`:
```css
.pdp-option-button-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:11px}
.pdp-size-btn{min-height:55px;border:1px solid #DDDDDD;border-radius:2px;display:flex;align-items:center;justify-content:center;cursor:pointer;font-size:14px;transition:border-color 0.2s}
.pdp-size-btn:hover,.pdp-size-btn.active{border-color:#000000}
.pdp-size-heading-row{justify-content:space-between}
.pdp-size-chart-link{color:#333333 !important;text-decoration:underline}
```
Length and Size share `.pdp-option-button-grid` + `.pdp-size-btn`, so **the Length group is already tiled and 3-up for free**.

`+ ADD TO BAG` — `:1222-1237`, full-width dark green from `--pp-button-background-color, #008334`:
```liquid
{%- when 'add_to_bag' -%}
{% form 'product', selected_product, id: pdp_main_form_id, data-section-id: section.id %}
<input type="hidden" name="id" id="pdp-variant-id-{{ section.id }}" value="{{ current_variant.id }}">
<button type="submit" id="pdp-add-to-bag-{{ section.id }}"
class="pdp-main-atc-button w-full text-white text-[20px] py-[16px] …"
style="background-color: var(--pp-button-background-color, #008334); …">
```

**Does the JS support three options? Yes — it is fully position-generic.** `:2181-2196`:
```js
function findVariant() {
  var firstMatch = null;
  for (var i = 0; i < variants.length; i++) {
    var variant = variants[i]; var match = true;
    for (var pos in selectedOptions) {
      var idx = parseInt(pos) - 1;
      if (variant.options && variant.options[idx] !== selectedOptions[pos]) { match = false; break; }
    }
    if (match) { if (variant.available) return variant; if (!firstMatch) firstMatch = variant; }
  }
  return firstMatch;
}
```
`selectedOptions` is keyed by `data-option-position` (`:2141-2158`), `variantMatchesExcept` (`:2204`) is also position-generic, and `:2165` already has an explicit `if (optionNameLower === 'length')` branch updating `#pdp-length-label-{sectionId}`. `ProductOptionsJson-{section.id}` (`:1738`) is `{{ selected_product.options | json }}` — all three names.

**Four concrete gaps for a 3-option product on this template:**

1. **The "Please Select Size" gate is bypassable by clicking a Length tile.** `:3001-3002`:
   ```js
   let chosen = {% if selected_product.selected_variant %}true{% else %}false{% endif %};
   const sizeBtn = (el) => el && el.closest && el.closest('.pdp-size-btn[data-section-id="' + sid + '"]');
   ```
   and `:3017` `document.addEventListener('click', (e) => { if (sizeBtn(e.target)) { chosen = true; hide(); } }, true);`
   Length buttons carry class `pdp-size-btn` (`:1172`), so a Length click sets `chosen = true` and Add-to-Bag proceeds with no size chosen. The selector needs narrowing to `.pdp-size-option-block .pdp-size-btn`.
2. **No cross-availability marking for Length.** `updateSizeAvailability()` (`:2213-2217`) scopes to `.pdp-size-option-block .pdp-size-btn` only, so Length tiles never get `.pdp-size-unavailable` (the diagonal-strike style at `celeste-pdp-new-styles`: `.pdp-size-btn.pdp-size-unavailable::after{…transform:rotate(-14deg)…}`).
3. **`hl-pdp-parity` only re-grids `size_selector`.** `snippets/hl-pdp-parity.liquid:56`:
   `sec.querySelectorAll('[data-hl-block="size_selector"] .pdp-size-btn').forEach((b) => b.parentElement.classList.add('hl-size-grid'));`
   → `assets/hl-pdp-parity.css:94` `.hl-size-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px }`. On `body.hl-pdp-page` the Length group keeps the base 11px gap while Size gets 8px (16px at `:302`).
4. **`size_chart_url` is a dead setting** — it appears only inside `{% schema %}` (line 3047) and nowhere in the template body. The link always opens the modal via `data-size-chart-open`.

### 2b. `templateSuffix = gs-pdp` (170 products) — `snippets/gs-purchase.liquid`

`templates/product.gs-pdp.json:4` → `sections/gs-main-product.liquid`, which renders `{% render 'gs-purchase', … %}` at `sections/gs-main-product.liquid:200`.

**This picker does NOT support a third option.** It resolves exactly two indices, `gs-purchase.liquid:107-136`:
```liquid
assign colour_idx = -1
assign size_idx = -1
for option in product.options_with_values
  assign oname = option.name | downcase | strip
  if oname == 'color' or oname == 'colour'
    if colour_idx == -1
      assign colour_option = option
      assign colour_idx = option.position | minus: 1
    endif
  elsif oname == 'size'
    …
```
A `Length` option matches neither branch and is **discarded entirely**. Worse, it fails silently and wrongly: the size-tile resolver at `:287-298` takes the *first* variant matching (size, colour) and ignores everything else —
```liquid
for v in product.variants
  if v.options[size_idx] == sname
    if has_colour
      if v.options[colour_idx] == selected_colour
        assign tile_variant = v
        break
```
so every size tile would hard-bind to whichever Length happens to come first in variant order, with no UI to change it. The JSON contract confirms the two-dimension model — `:675-676` `"colourIndex": {{ colour_idx }}, "sizeIndex": {{ size_idx }}`.

It *does* render tiles with a Size Guide link — `:541-551`:
```liquid
<div class="gs-purchase__part gs-size-header" data-gs-purchase-part="size-header">
  <span class="gs-size-header__label" id="gs-size-label-{{ sid }}">{{ label_select_size }}</span>
  <button type="button" class="gs-size-header__guide" data-gs-size-guide-open aria-haspopup="dialog" aria-controls="gs-size-guide">{{ label_size_guide }}</button>
</div>
<fieldset class="gs-purchase__part gs-size-grid gs-size-grid--four" data-gs-purchase-part="sizes" data-gs-size-grid …>
```
Tiles are radios named `id` in one group (`:332-346`), with a bracket suffix (`:341` `<span class="gs-size-tile__bracket">({{ bracket }})</span>`) resolved from the Gymshark size guide's US column or `chart_rows[].country_sizes[default_country]` (`:310-328`).

**Recommendation for this subsystem: build the Length work on `buy-2-get-1-free` / `shopdev-halara-legging-product-page-new`, not on `gs-purchase`.** The former is already 95% there; the latter needs a structural rewrite of its option model.

### 2c. Also present but not used by these suffixes
`snippets/pdp-size-picker.liquid` has a **generic third-option group** already spec'd — header comment lines 27-29:
> `WHAT (part: 'extra'): a generic third option group (spec 3.8, e.g. Length) rendered as 44px chips with 8px 16px padding. Off unless the section enables it AND the product has a third option.`

with `:138` `<div class="pdp-size pdp-extra" data-pdp-extra data-option-position="{{ extra_position }}">`. But `:35` says `USE WHEN: sections/pdp-vuori.liquid only` — i.e. the `vuori-with-true-classic` suffix (24 products), not the Halara one. It is a useful reference implementation to copy chip sizing from.

---

## 3. The right-pointing arrow marker on some size/length tiles

**Nothing in this theme implements an arrow or triangle marker on a size or length tile.** I searched the whole theme for `triangle`, `clip-path`, `caret`, `chevron`, `corner`, and `::after{content:""` on `.pdp-size-btn` / `.gs-size-tile`. The `ph ph-caret-right` icons that exist are all on offering/promo cards (`shopdev…:1530, 1589, 1595, 1604, 1608-1611, 2559`), never on an option tile.

**The one existing corner-marker affordance is colour-only and text-only** — the comment at `shopdev…:1132` even calls it Halara's:
```css
/* Halara-style corner label: white rotated tag overlapping the top-right edge */
.pdp-swatch-badge{position:absolute;top:0;right:-10px;display:block;width:35px;height:13px;transform:rotate(45deg);border-radius:100% 100% 0 0;background:#fff;color:#333;font-size:9px !important;font-weight:700;line-height:13px !important;text-align:center;…;z-index:9}
```
Fed by `custom.pdp_swatch_badges` — `shopdev…:1034, 1056-1057, 1122`:
```liquid
{%- assign _sw_badges = selected_product.metafields.custom.pdp_swatch_badges.value -%}
{%- assign _bdg = '' -%}
{%- if _sw_badges -%}{%- assign _bdg = _sw_badges[value] | default: '' -%}{%- endif -%}
…
{% if _bdg != blank %}<span class="pdp-swatch-badge">{{ _bdg }}</span>{% endif %}
```
Live value on `tc-test-ultrasculpt-high-rise`:
`{"Black":"FAV","Carbon":"FAV","Pink Power":"New","Blackberry Cordial":"New","Vallarta Blue":"New","Evening Red":"New"}`

So: a rotated white corner tag carrying short text (`FAV`, `New`), on **colour swatches only**, keyed by the exact option value (not the handleized key).

**There is no "more" / "expand" / "sub-options" affordance in the size or length pickers, anywhere in the theme.** The only expanders are colour:
- `shopdev…:1140-1150` — `[data-swatch-more]` toggling `.pdp-show-all`, label flips to `'Show fewer colors'`.
- `gs-purchase.liquid:531` — `<button class="gs-swatches__more" data-gs-swatches-more …>` with `label_show_more` default `'+[count] more'` (`:41`), gated on `swatch_limit` default 12 (`:104`).
- `sections/celeste-swatch-expander.liquid:26` — reads `custom.pdp_swatch_visible_limit`.

**On what the arrow means on Halara: I cannot determine that from this repo, and I am not going to guess it as fact.** Nothing in the theme, the metafields, or the scraped reference data encodes it. The two things it could plausibly be — a stock/limited marker, or a "this tile leads somewhere" affordance in the sense of the corner tag above — are distinguishable only by looking at a live Halara PDP, which is outside this read-only recon. What I can say concretely: **if it turns out to be a per-value corner marker, the mechanism to reuse is `pdp-swatch-badge` + a new `custom.pdp_size_badges` / `pdp_length_badges` metafield keyed exactly like `pdp_swatch_badges`**, and the CSS would need `overflow:visible` on `.pdp-size-btn` the way `shopdev…:1127-1129` does it for `.pdp-color-swatch`. Recommend getting a second screenshot with the arrow tile hovered/tapped before building anything.

---

## 4. `snippets/gs-size-guide.liquid` — how Size Chart works, and which metafields feed it

**Important: `gs-size-guide.liquid` is NOT what the reference products use.** It is reachable only from `gs-purchase` (the `gs-pdp` suffix) and from `sections/gs-product-tabs.liquid:533`. The `buy-2-get-1-free` products use a **different** modal. Both are documented below because they share the same metafield.

### 4a. `gs-size-guide.liquid` (the `gs-pdp` path)

Rendered as the body of a sheet, `gs-purchase.liquid:388-391` then `:661`:
```liquid
{%- capture size_guide_body -%}
  {%- render 'gs-size-guide', product: product, chart: chart, section_id: sid, block: block -%}
{%- endcapture -%}
…
{%- render 'gs-sheet', id: 'gs-size-guide', title: label_size_guide, content: size_guide_body, size: 'wide', close_label: label_close, class: 'gs-purchase-sheet gs-purchase-sheet--size-guide' -%}
```
Opened by `[data-gs-size-guide-open]` (`gs-purchase.liquid:543` and `:554`) and by the Description tab (`sections/gs-product-tabs.liquid:533-535`). Behaviour lives in `assets/gs-purchase.js` via `<gs-size-guide>`; the header comment (`gs-size-guide.liquid:7-8`) is explicit that the toggles are **pure attribute switches** — every country/length/unit value is pre-rendered and CSS shows the active one.

**Metafields it reads:**
- **`custom.pdp_size_chart_data`** (json) — the primary source. `:19` `assign chart = product.metafields.custom.pdp_size_chart_data.value`.
- **`product.metafields.gymshark.size_guide`** (json) — an *override*. `:143-147`: if `gs_sg.sizesV2.rows.size > 0` then `gs_mode = true` and the Gymshark layout **replaces** the Celeste one entirely.
- **`gymshark.review_summary`** (secondary "Fit" rating) — not the chart, but drives the fit recommender in `gs-purchase.liquid:59-79`.
- It does **not** read `pdp_size_chart_body_measurements`, `pdp_size_chart_note`, `pdp_size_chart_model_image` etc. Those are the *other* modal's inputs (§4b).

**`pdp_size_chart_data` shape**, verified live on `celeste-socinched-…-10-556` (3,907 bytes). Top-level keys: `title, default_country, default_unit, default_length, countries, lengths, body_title, body_note, body_measurements, product_title, product_note, product_measurements, model_title, model_fit, measure_title, how_to_measure`.

**This is the single most important finding for Length parity — the chart already models Length, and already uses the exact Halara labels:**
```json
"default_length": "full",
"lengths": [{"code":"full","label":"Full Length"},{"code":"78","label":"7/8 Length"}],
"countries": [{"code":"US","label":"US SIZE"},{"code":"UK","label":"UK SIZE"},{"code":"EU","label":"EU SIZE"},{"code":"AU","label":"AU SIZE"}]
```
and every measurement is bucketed **by length, then by key, then by unit**:
```json
"body_measurements":[{"size":"XS",
  "country_sizes":{"US":"0 - 2","UK":"4 - 6","EU":"32 - 34","AU":"4 - 6"},
  "measurements":{"78":{"waist":{"in":"25.5-26.5","cm":"65-67"},"hip":{"in":"35-36","cm":"89-91"}},
                  "full":{"waist":{"in":"25.5-26.5","cm":"65-67"},"hip":{"in":"35-36","cm":"89-91"}}}}]
"product_measurements":[{"size":"XS",
  "measurements":{"78":{"inseam":{"in":"25","cm":"63.5"},"outseam":{"in":"34","cm":"86"}},
                  "full":{"inseam":{"in":"28","cm":"71"},"outseam":{"in":"37","cm":"94"}}}}]
"model_fit":{"image":"","title":"Model is 5'8\", wearing: S","details":{"bust":…,"waist":…,"hip":…,"size_worn":"S"},"models":[{"name":"Yoyo","size":"XS",…},{"name":"Jing","size":"M",…}]}
```
Rendering: `:83-108` builds the length list from `chart.lengths` (falling back to the measurement keys of the first row, then to `default_length`); `:318-321` renders the **length segmented control** only when `length_count > 1`:
```liquid
{%- if length_count > 1 -%}
  <div class="gs-sg__group" role="group" aria-label="{{ label_length | escape }}">
    {%- for l in length_list -%}
      <button type="button" class="gs-sg__seg" data-gs-length-btn="{{ l }}" aria-pressed="…">{{ length_label_list[forloop.index0] | default: l }}</button>
```
and each cell emits one `<span data-gs-length-val>` per length × 2 units (`:379-384`):
```liquid
{%- assign mval = brow.measurements[l][mkey] -%}
<span data-gs-length-val="{{ l }}" data-gs-in="{{ mval.in }}" data-gs-cm="{{ mval.cm }}"><span data-gs-unit-val="in">{{ mval.in | default: '-' }}</span><span data-gs-unit-val="cm">{{ mval.cm | default: '-' }}</span></span>
```
Columns are `Size | {country} size | Waist | Hip | Inseam | Outseam` (`:340-348`), with `body_keys = 'waist,hip'` and `product_keys = 'inseam,outseam'` (`:132-133`). Tabs: "Size Guide" / "Fit Guide", the second only when `model_fit` or `how_to_measure` is present (`:57-61, :303-311`). Empty state `'Size guide coming soon'` at `:398`.

### 4b. The modal the reference products actually use — `size_chart_modal`

Link: `shopdev…:1194` `data-size-chart-open="{{ section.id }}"` → modal `pdp-size-chart-modal-{{ section.id }}` (`:1966-1967`), drawer markup `:1964-2053`, behaviour `assets/pdp-size-chart-v2.js` (564 lines, loaded at `shopdev…:2-3`), which binds via `:485` `'[aria-controls="' + modalId + '"], [data-size-chart-open="' + sectionId + '"]'`.

Metafields captured at `shopdev…:42-53`:
```liquid
{% assign mf_size_chart_enabled            = …custom.pdp_enable_size_chart.value %}
{% assign mf_size_chart_title              = …custom.pdp_size_chart_title.value %}
{% assign mf_size_chart_body_measurements  = …custom.pdp_size_chart_body_measurements.value %}
{% assign mf_size_chart_product_measurements = …custom.pdp_size_chart_product_measurements.value %}
{% assign mf_size_chart_note               = …custom.pdp_size_chart_note.value %}
{% assign mf_size_chart_model_image        = …custom.pdp_size_chart_model_image.value %}
{% assign mf_size_chart_model_text         = …custom.pdp_size_chart_model_text.value %}
{% assign mf_size_chart_model_measurements = …custom.pdp_size_chart_model_measurements.value %}
{% assign mf_size_chart_body_measure_image = …custom.pdp_size_chart_body_measure_image.value %}
{% assign mf_size_chart_product_measure_image = …custom.pdp_size_chart_product_measure_image.value %}
{% assign mf_size_chart_body_measure_copy  = …custom.pdp_size_chart_body_measure_copy %}
{% assign mf_size_chart_data               = …custom.pdp_size_chart_data.value %}
```

**Precedence chain** (`:1895-1958`), highest first, per field:
1. `custom.pdp_enable_size_chart` — if non-blank it *wins* over both the block and section switches (`:1899-1901`).
2. `size_chart_modal` block settings (`:1930-1957`).
3. Section settings (`:1902-1929`).

Payload — `:2054-2075`, `<script type="application/json" id="PdpSizeChartData-{{ section.id }}">`:
```
"json_metafield": {{ mf_size_chart_data | json }}   ← pdp_size_chart_data, the preferred source
"fallback_json":  {{ fallback_size_chart_json … }}
"legacy": { title, body_note, product_note, countries_string, lengths_string, default_country, default_unit, default_length,
            body_measurements (pdp_size_chart_body_measurements), product_measurements, model_fit{title,image,details}, how_to_measure{…} }
```
**This modal also already has a Length toggle.** Block schema defaults (`{% schema %}`, block `size_chart_modal`, limit 1):
```
enable_length_toggle  default true
default_length        default "full"
length_options        default "Full Length|full,7/8 Length|78"
enable_country_selector true / default_country "US" / country_options "US SIZE|US,UK SIZE|UK,EU SIZE|EU,AU SIZE|AU"
enable_unit_toggle    true / default_unit "in"
show_body_measurements / show_product_measurements / show_model_fit / show_how_to_measure  all true
accent_color "#244317", border_color "#DADADA", drawer_width 80, drawer_max_width 1080, overlay_opacity 28
```
Mount points `:2027` and `:2037` `<div class="pdp-size-chart-length-toggle" role="group" aria-label="Length" data-size-chart-length-controls></div>`, populated by `assets/pdp-size-chart-v2.js:278-281`:
```js
sizeChartModal.querySelectorAll('[data-size-chart-length-controls]').forEach(function (group) {
  group.innerHTML = sizeChartConfig.lengths.map(function (length) {
    var code = normalizeCode(length.code).toLowerCase();
    return '<button type="button" class="pdp-size-chart-length-btn" data-size-chart-length="' + escapeHtml(code) + '" aria-pressed="false">' + escapeHtml(length.label) + '</button>';
```
with `getMeasurement()` (`:185-195`) doing the bucket lookup and falling back `row.measurements[code] || [CODE] || .full || .default`, and `:125` parsing `lengths_string` when `data.lengths` is absent.

**Parity note:** the size-chart length codes (`full`, `78` → labels `Full Length`, `7/8 Length`) and a future `Length` *variant option* would be two independent systems. Halara's buy-box Length values are `7/8 Length | Full Length | Capri | Pedal Pusher | 5 inches | 7 inches | 9 inches` — seven. The chart currently carries two. Making them agree means extending `pdp_size_chart_data.lengths` to seven codes and adding seven measurement buckets per row, **and** deciding whether the buy-box Length selection should drive the chart's length toggle (nothing wires them together today — `pdp-size-chart-v2.js` never reads `selectedOptions`).

---

## 5. Colour swatch hex — `snippets/hl-swatch-hex.liquid` and `custom.pdp_swatch_hex_map`

`snippets/hl-swatch-hex.liquid` (55 lines). Its own header comment states the intent:
> prints the swatch colour for a colour value. Same lookup as the Halara product page (`sections/shopdev-halara-legging-product-page-new.liquid`): product metafield `custom.pdp_swatch_hex_map`, then a name list, then the value's native swatch colour, then `#D9D9D9`.
> Params: `product`, `value` (string), `native` (optional: the native swatch colour)

Fallback chain as coded (`hl-swatch-hex.liquid:8-55`):

1. **Seed**: `assign swatch_color = '#D9D9D9'` (`:8`), `assign swatch_key = value | handleize` (`:9`).
2. **`custom.pdp_swatch_hex_map`, exact value key** — `:12` `assign _hex = _swmap[value]`.
3. **Same map, handleized key** — `:13-15` `if _hex == blank / assign _hex = _swmap[swatch_key]`. (So both `"Mood Indigo"` and `"mood-indigo"` resolve.)
4. **Hardcoded `case swatch_key`** — `:21-53`, 29 `when` arms, fires **only if still `#D9D9D9`**: `black #000000`, `white #FFFFFF`, `navy #0B1C3D`, `carbon #263640`, `mood-indigo #42516B`, `volcanic-ash #5C5C5A`, `deep-woodland-green #334531`, `grass-grey-green #6F7A66`, `palm-green`, `olive-green`, `sea-blue`, `blue-gray`, `indigo-blue`, `light-blue`, `light-grey`, `dark-grey`, `white-ash`, `porcelain-pink`, `pink`, `rose-red`, `burgundy`, `berry`, `purple`, `light-purple`, `grayish-purple`, `coffee`, `brown`, `dark-brown`, `yellow`.
5. **Native Shopify swatch** — `:54` `{%- if swatch_color == '#D9D9D9' and native != blank -%}{%- assign swatch_color = native -%}{%- endif -%}`.
6. **Final fallback**: `#D9D9D9` (neutral grey), echoed at `:55` `{{- swatch_color -}}`.

Callers pass `native`: `sections/hl-bag.liquid:2077`, `sections/hl-quick-data.liquid:66`, `snippets/hl-bag-line.liquid:37` (no native) and `:378`.

**The PDP's own chain is NOT byte-identical to the snippet — it has an extra layer.** `shopdev…:1058-1104`:
```liquid
{%- assign swatch_color = '#D9D9D9' -%}
{%- assign _swmap = selected_product.metafields.custom.pdp_swatch_hex_map.value -%}
…
{%- if _hex == blank -%}{%- assign _hex = _swmap[swatch_key] -%}{%- endif -%}
{%- if _hex != blank -%}{%- assign swatch_color = _hex -%}{%- endif -%}
{%- if swatch_color == '#D9D9D9' -%}
{%- case swatch_key -%}   … same 29 arms …
{%- endcase -%}
{%- endif -%}
{%- if swatch_key contains 'black' -%}{%- assign swatch_color = '#000000' -%}{%- endif -%}
{%- if swatch_key contains 'navy'  -%}…{%- endif -%}
{%- if swatch_key contains 'carbon' -%}…{%- endif -%}
{%- if swatch_key contains 'indigo' -%}{%- assign swatch_color = '#42516B' -%}{%- endif -%}
{%- if swatch_key contains 'green' and swatch_key contains 'woodland' -%}…{%- endif -%}
{%- if swatch_key contains 'green' and swatch_key contains 'grass' -%}…{%- endif -%}
{%- if swatch_key contains 'ash' and swatch_key contains 'volcanic' -%}…{%- endif -%}
{%- if swatch_key contains 'grey' or swatch_key contains 'gray' -%}{%- unless swatch_key contains 'green' -%}{%- assign swatch_color = '#8A8D8F' -%}{%- endunless -%}{%- endif -%}
```
Two real divergences from `hl-swatch-hex.liquid`:
- These `contains` rules are **unconditional overrides** — they are *not* guarded by `if swatch_color == '#D9D9D9'`, so they **stomp a mapped hex**. `Hazelnut Black` → key contains `black` → forced `#000000` even though the map may specify otherwise. Same for anything containing `grey`/`gray` → `#8A8D8F`.
- The PDP has **no `native` fallback** — `shopdev…` never reads `value.swatch.color`. So on the PDP a colour absent from the map and from all name rules renders `#D9D9D9`, while the same colour in the bag/quick-look renders its native swatch colour.

Rendering, `shopdev…:1116-1122`: `<span class="pdp-swatch-inner" data-swatch="{{ value }}" data-swatch-key="{{ swatch_key }}" style="{% if swatch_mode == 'image' and swatch_image != blank %}background-image: url(…){% else %}background-color: {{ swatch_color }};{% endif %}">`, i.e. `color_swatch_style: "solid"` (the b2g1f setting) takes the hex path; `"image"` would use the variant's featured media instead (resolved `:1041-1050`).

Live `custom.pdp_swatch_hex_map` on `celeste-socinched-…-10-556` (550 bytes, 22 keys, exact-value keyed):
`{"Volcanic Ash":"#484848","Black":"#000000","Carbon":"#292E37","Mood Indigo":"#343A4E","Dawn Brown":"#78695A","Blackberry Cordial":"#432A47","Deep Woodland Green":…, …}`
Note `Volcanic Ash` is `#484848` in the map vs `#5C5C5A` in the hardcoded `case`, and `Carbon` `#292E37` vs `#263640` — so the map is authoritative and the `case` list is stale. Both are overridden for `Hazelnut Black` by the `contains 'black'` rule.

---

## 6. What must be true of a NEWLY created product to render identically to the reference PDP

Target = `celeste-socinched-high-waisted-butt-lifting-tummy-control-side-pocket-shaping-workout-ultrasculpt-leggings-10-556`.

### A. Template suffix — required
`templateSuffix = "buy-2-get-1-free"` (→ `templates/product.buy-2-get-1-free.json` → `shopdev-halara-legging-product-page-new`). This one field controls three separate systems:
- the buy-box itself;
- `layout/theme.liquid:26` — `hl_templates = 'buy-2-get-1-free,canvas-sidebar,hl-bestsellers,offer,halara,hl-checkout,review,address'`, the Halara white/grey chrome;
- `snippets/gs-cd-scope.liquid:16` — `when 'cart.halara', 'collection.canvas-sidebar', 'collection.hl-bestsellers', 'collection.offer', 'product.buy-2-get-1-free' → echo 'theme'`, i.e. *which bag drawer the page gets*. Any other suffix routes to the Gymshark mini-bag instead of the Halara router. Directly load-bearing for the new drawer-cart journey.

### B. Option structure — required, and exact
- Option 1 **must be literally named `Color`** — `shopdev…:997` is lenient (`contains 'color'/'colour'`), but `snippets/hl-bag.js:283` uses strict `/^colou?r$/i` for the in-cart quick-look. Use `Color` (US spelling, no variations).
- Option named **exactly `Size`** — `shopdev…:1186` is `option_name_lower == 'size'`, an exact match. `"Select Size (US)"` is the *block heading setting*, **not** the option name; naming the option `Select Size (US)` would render nothing. (The JS at `:2199` is looser — `indexOf('size')` — so a mismatch would half-work and be confusing.)
- For Length: option named **exactly `Length`** — `shopdev…:1160` is `option_name_lower == 'length'`, exact.
- Position order matters only for `data-option-position`/`options[idx]` alignment, which is handled generically; but put Color first to match the reference and the swatch/media code.
- Size values must match the size-chart `size` keys **case-insensitively** — `gs-size-guide.liquid:322-324` and `:359-365` match on `| downcase`.
- ≤3 options, ≤2048 variants (verified limits), and see §1 on keeping total variants ≤250 for Liquid safety.

### C. Tags — none are required by the PDP
I checked: `awk 'NR<3047 && /tags contains/' sections/shopdev-halara-legging-product-page-new.liquid` returns **nothing**. The section has zero tag gates. Tags matter only for:
- **`badge:<text>`** — `shopdev…:515-517` renders one pill per `badge:`-prefixed tag, but **only if a `badge` block is in the template**, and `templates/product.buy-2-get-1-free.json` has no `badge` block. So `badge:Best Seller` is inert on this PDP; it is consumed by `sections/halara-style-collection-grid.liquid:796-797`, `sections/pdp-cross-sell-tabs.liquid:287` and `snippets/gs-buybox-tags.liquid:42` — i.e. **collection cards and cross-sell tiles**. Include it for parity off-PDP.
- **`hl-bestsellers`, `hl-halara`, `hl-ultrasculpt`, `hl-high-waisted`, `hl-tummy-control`, `hl-butt-lifting`, `hl-pocket`** — collection/filter membership only.
- **`promo: <text>`, `4 For $118`** — read by `snippets/hl-offer-text.liquid` / `snippets/gs-buybox-tags.liquid`, not by the picker.

### D. Collection membership — required for the offer copy
`shopdev…:19-20`:
```liquid
{% assign hl_in_b2g1f = false %}
{% for hl_bc in selected_product.collections %}{% if hl_bc.handle == 'buy-2-get-1-free' %}{% assign hl_in_b2g1f = true %}{% break %}{% endif %}{% endfor %}
```
and `:22-32`, where a product **outside** `section.settings.offer_collection` gets `mf_promo_text = ''` — no offer pill at all. So the new product must be **in the `buy-2-get-1-free` collection** (and in the section's configured offer collection) or the offer copy silently disappears. `hl_in_b2g1f` also rewrites offering-card subtitles at `:1527, 1546, 1586, 1608`.

### E. Metafields

The section reads exactly these 37 (`awk 'NR<3047' … | grep -o "metafields\.[a-z_]*\.[a-z_0-9]*" | sort -u`):

**Required for the buy-box / size-chart subsystem (this recon's scope):**
| metafield | type | why |
|---|---|---|
| `custom.pdp_enable_size_chart` | boolean | `:1899-1901` — the master switch; overrides block *and* section. Without `true` the Size Chart link's modal never renders. |
| `custom.pdp_size_chart_title` | single_line_text | `:1960` modal `<h2>` |
| `custom.pdp_size_chart_data` | json | `:2056` `"json_metafield"` — the real chart (countries / **lengths** / body+product measurements / model_fit / how_to_measure) |
| `custom.pdp_swatch_hex_map` | json | `:1059-1062` — swatch hex, exact-value or handleized keys. Without it every colour falls to the 29-name `case` then `#D9D9D9`. |
| `custom.pdp_swatch_badges` | json | `:1034, 1056-1057, 1122` — the corner tag. Optional. |
| `custom.pdp_swatch_visible_limit` | number_integer | `:1035` — swatches before the "+N more" toggle. Optional (default 0 = no limit). |

**Required for the rest of the page to look like the reference** (all present on the reference product):
`custom.pdp_brand_name`, `custom.pdp_title_override`, `custom.pdp_rating`, `custom.pdp_review_count`, `custom.pdp_promo_text`, `custom.pdp_promo_collection`, `descriptors.short_description`, `custom.pdp_fabric_title`, `custom.pdp_fabric_description`, `custom.pdp_fabric_features`, `custom.pdp_community_title`, `custom.pdp_community_points`, `custom.pdp_designed_for_title`, `custom.pdp_designed_for_items`, `custom.shop_this_look_products`.

**Optional / fallback-only:** `custom.pdp_reviews_link` (falls back to `#celeste-reviews`, `:961`), `custom.pdp_rating_suffix` (`:969`), `custom.pdp_offerings`, `custom.pdp_video`, `custom.pdp_videos`, `custom.variant_group_images` (`:2125`), `custom.free_ship_threshold`, and the legacy size-chart set `pdp_size_chart_body_measurements`, `pdp_size_chart_product_measurements`, `pdp_size_chart_note`, `pdp_size_chart_model_image`, `pdp_size_chart_model_text`, `pdp_size_chart_model_measurements`, `pdp_size_chart_body_measure_image`, `pdp_size_chart_product_measure_image`, `pdp_size_chart_body_measure_copy` — these only feed `"legacy"` in the payload and are unused when `pdp_size_chart_data` is present.

**Not read by this template at all:** `custom.model_notes`, `custom.pack_config`, `custom.claim_chips`, `custom.pdp_key_attributes`, `custom.product_highlights`, `custom.pdp_fabric_feature`, `custom.pdp_shipping_*`, `custom.pdp_return_*` — all present on `tc-test-ultrasculpt-high-rise` (which has no suffix). Don't copy them expecting an effect here.

### F. Also required, easily missed
- **Media alt text** must end in ` - <colour name>` for the colour→image mapping. `gs-purchase.liquid:190-201` does the suffix match (`assign suffix = ' - ' | append: cname_d`, then a slice-compare on the tail). `shopdev…:1041-1050` instead uses `swatch_variant.featured_media` / `featured_image`, so on *this* template every colour needs a variant with a featured image.
- **`section.settings.offer_collection`** must be configured on the section for the offer pill to appear at all (`:22-32`).

### G. Summary of what has to be built (vs. what already exists) for Colour × Length × Size

Already in place, no work: the `length_selector` block (`shopdev…:1156-1181`), its presence in `templates/product.buy-2-get-1-free.json` as `length_selector_t7HknA`, the 3-column tile grid and `.pdp-size-btn` styling shared with Size, the position-generic `findVariant()` / `variantMatchesExcept()` (`:2181-2212`), the `'length'` label branch in JS (`:2165`), `ProductOptionsJson` carrying all three names (`:1738`), the size-chart Length toggle in both `pdp-size-chart-v2.js:278` and `gs-size-guide.liquid:318`, `custom.pdp_size_chart_data.lengths` already containing `Full Length` / `7/8 Length`, and N-option-safe cart quick-look (`hl-bag.js:256-258` `v.options.every(...)`, `hl-bag-line.liquid:373-383` looping all `options_with_values`).

To build: (1) create products with a literal `Length` option; (2) fix the `.pdp-size-btn` selector in the ATC gate (`shopdev…:3002`) so a Length click doesn't satisfy the size requirement; (3) extend `updateSizeAvailability` (`:2213`) to mark unavailable Length tiles too; (4) add `[data-hl-block="length_selector"]` to `hl-pdp-parity.liquid:56`; (5) extend `pdp_size_chart_data.lengths` from 2 to the 7 Halara codes with matching measurement buckets; (6) decide whether Length values carry the `2X`/`3X` naming or the store's existing `XXL`/`3XL`; (7) keep total variants ≤250 or verify Liquid behaviour above it first; (8) do **not** route these products through `gs-pdp` / `gs-purchase`, which cannot represent a third option.