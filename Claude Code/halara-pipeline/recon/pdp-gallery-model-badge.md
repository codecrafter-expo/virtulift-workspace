# PDP GALLERY RECON — "Model is 5'8" wearing size L" badge, bottom-right of the image frame

All paths below are relative to `C:/Users/keita/OneDrive/Desktop/Claude Code/halara-pipeline/theme_merged_sep28/`.

---

## 1. Every PDP gallery implementation + template → section map

### Admin API: distinct `templateSuffix` (GraphQL 2024-10, 408 products total)

**Non-gymshark: 238 products** (240 in `_catalog.txt`; API returns 238 after excluding vendor/handle containing "gymshark")

| templateSuffix | count | status breakdown |
|---|---|---|
| `buy-2-get-1-free` | **192** | 182 ACTIVE, 10 DRAFT |
| `vuori-with-true-classic` | 24 | 24 DRAFT |
| *(none / default `product.json`)* | 16 | 7 ACTIVE, 5 DRAFT, 4 UNLISTED |
| `amazon-true-classic` | 3 | 3 DRAFT |
| `celeste-l-amour-s-seamles` | 1 | 1 DRAFT — **no `templates/product.celeste-l-amour-s-seamles.json` exists** |
| `product-landing-a` | 1 | 1 DRAFT — **no template file exists** |
| `gift` | 1 | 1 DRAFT |

Gymshark: 170 products, all `gs-pdp`.

**So: 182 of 192 live non-gymshark PDPs are ACTIVE on `buy-2-get-1-free`. That is the gallery that matters.**

### template.suffix → main section → gallery

| template | `main` section (from `order`) | gallery implementation |
|---|---|---|
| `product.buy-2-get-1-free.json` | **`shopdev-halara-legging-product-page-new`** (first in `order`; the `main` key holds `main-product-b2g1` but it is `"disabled": true`, as are `product-details-tabs`, `halara-style-collection-grid`, `apps`) | inline `.pdp-image-grid` in `sections/shopdev-halara-legging-product-page-new.liquid:270-338` |
| `product.json` (default), `.buy-2-get-3-free`, `.apparel`, `.single-product`, `.lulu-dupe`, `.subscription`, `.quick-view` | `main-product` | `snippets/product-media-gallery.liquid` via `sections/main-product.liquid:230` and `:239` (`<media-gallery>` custom element, `assets/theme.js:1509`) |
| `product.vuori-with-true-classic.json` | `pdp-vuori` | `snippets/pdp-gallery-vuori.liquid` + `assets/pdp-vuori.js` |
| `product.gs-pdp.json` (gymshark, 170) | `gs-main-product` | `snippets/gs-gallery.liquid` + `assets/gs-gallery.js` + `assets/gs-gallery.css` |
| `product.amazon-true-classic.json`, `.amazon-bundles.json` | `tc-main-product` + separate `amz-gallery` section | `snippets/tc-gallery.liquid` + `assets/tc-pdp.js` (+ `sections/amz-gallery.liquid` re-pairs slides) |
| `product.true-classic.json`, `.amazon-bra.json`, `.amazon-socks.json` | `tc-main-product` | `snippets/tc-gallery.liquid` |
| `product.gift.json` | `gift-product` | none |
| `main-product-b2g1` (disabled) | — | `snippets/product-media.liquid` (`.m-media-gallery`, `assets/product-media.js`, loaded at `sections/main-product-b2g1.liquid:232`) |

**Dead-code warning:** two different `media-gallery` custom elements exist — `assets/product-media.js:1-4` (guarded by `if (!customElements.get("media-gallery"))`) and `assets/theme.js:2095` (`customElements.define('media-gallery', MediaGallery)` — **unguarded**, will throw if `product-media.js` registers first). Currently harmless because `product-media.js` only loads from the disabled `main-product-b2g1`.

---

## 2. The "image frame" element per gallery (bottom-right anchor)

### A. `shopdev-halara-legging-product-page-new` — **THE LIVE ONE (182 products)**

- **Frame element:** `<div class="pdp-bg-product pdp-media-item [is-visible]" data-section-id data-media-id data-media-alt data-variant-ids>` — `sections/shopdev-halara-legging-product-page-new.liquid:280-284` (placeholder branch `:327`).
- Parent grid: `<div class="pdp-image-grid" id="pdp-media-grid-{{ section.id }}" data-max-visible-media="6">` — `:270`.
- **Already `position: relative`:** YES.
  - `snippets/celeste-pdp-new-styles.liquid:385` (minified, char offset ~832): `.pp-section-{{ section.id }} .pdp-media-item{position:relative}` and `.pp-section-{{ section.id }} .pdp-media-panel{position:relative}`
  - Also forced on mobile: `sections/celeste-swatch-expander.liquid:52-56` → `.pdp-image-grid.clx-gallery-fallback .pdp-media-item.is-visible{ … position:relative !important; aspect-ratio:455/420 !important; overflow:hidden !important }`
- **Existing overlay precedent at bottom-LEFT:** `.pdp-shop-look-trigger--over{position:absolute;left:18px;bottom:18px;z-index:20}` (`celeste-pdp-new-styles.liquid:385`), re-declared `z-index:30` at `:397`, mobile `left:12px;bottom:12px` at `:427`. It is rendered *inside* `.pdp-media-item` at `shopdev…:311-322`. **Bottom-right is free** — and on the live template it is doubly free because `shop_look_enable = false` in `templates/product.buy-2-get-1-free.json`.
- Caveat: desktop rule sets `.pdp-media-item{overflow:hidden !important}` (`celeste-pdp-new-styles.liquid:385`) — an inset badge is fine, anything bleeding outside the tile will be clipped.

### B. `product-media-gallery.liquid` (`main-product`, 16 default + b2g3f etc.)

- **A model badge ALREADY EXISTS HERE.** `<p class="pdp-gallery__model-note" data-model-note data-model-note-default data-model-notes>` — `snippets/product-media-gallery.liquid:367-373`.
- **Frame element it anchors to:** `<div class="pdp-gallery__main">` — `:188`. `position: relative` declared at `:524-531` with the literal comment *"Anchor for the model note in the corner."*
- CSS is exactly the requested spec — `:541-559`: `position:absolute; inset-block-end: var(--space-3); inset-inline-end: var(--space-3); z-index:2; border-radius: var(--radius-pill); backdrop-filter blur at :561-567; desktop bumps to --space-4 at :569-576`.
- Per-slide frame (if you want it per image instead): `<div class="pdp-gallery__slide" data-gallery-slide data-media-id data-media-color>` — `:274-281`, `position: relative` at `:591-593`.

### C. `pdp-gallery-vuori.liquid` (`pdp-vuori`, 24 DRAFT)

- **Frame:** `<div class="pdp-v-gallery-wrap" data-pdp-gallery data-selected-colour>` — `snippets/pdp-gallery-vuori.liquid:84`. `position: relative` at `assets/pdp-vuori.css:792-794`.
- Per-slide: `<div class="pdp-v-gallery__slide" data-pdp-slide data-colour data-media-id>` — `:122-129`; `position: relative` at `assets/pdp-vuori.css:799-801`.
- **Existing bottom-RIGHT overlay already occupies the slot:** `.pdp-look-pill{position:absolute;right:12px;bottom:12px;z-index:1}` — `assets/pdp-vuori.css:284-297`, markup `snippets/pdp-gallery-vuori.liquid:163-169`. Also `.pdp-progress{position:absolute;left:4px;right:4px;bottom:4px;z-index:1}` at `pdp-vuori.css:827-834`. A badge here must stack above/left of the pill.

### D. `gs-gallery.liquid` (gymshark, 170)

- **Frame (tile level):** `<li class="gs-gallery__item[ --full]" data-gs-media-item data-gs-media-id data-gs-index data-gs-type data-gs-colour data-gs-alt>` — `snippets/gs-gallery.liquid:159-170`. `position: relative` at `assets/gs-gallery.css:44-53`.
- Inner: `<a class="gs-gallery__tile">` — `:176-184`; `position: relative` at `gs-gallery.css:57-69`.
- Outer: `<gs-gallery class="gs-gallery">` — `:94-110`; `position: relative` at `gs-gallery.css:17-26`.
- **Existing overlay precedent (top-left):** `<span class="gs-gallery__proof" data-gs-social-proof>` — `snippets/gs-gallery.liquid:193-195`; CSS `gs-gallery.css:94-112` (`position:absolute;top:12px;left:12px;z-index:2`).
- **Collision risk at bottom-right of `.gs-gallery`:** the desktop index rail is `.gs-gallery__rail-col{position:absolute;top:0;right:12px;bottom:0;width:40px;z-index:3}` (`gs-gallery.css:205-215`) — anchor to the `<li>`, not to `<gs-gallery>`, and inset past 52px on ≥990px.

### E. `tc-gallery.liquid` (TC/amz, all DRAFT)

- **Frame:** `<div class="tc-gallery__stage">` — `snippets/tc-gallery.liquid:66`. `position: relative` at `assets/tc-pdp.css:48`.
- Slides `<div class="tc-gallery__slide" data-tc-slide="n">` at `:73` have **no** `position:relative` (`tc-pdp.css:56` is flex/snap only).
- Existing overlays on the stage: `.tc-gallery__arrow--prev/--next` (`tc-pdp.css:58-65`, left/right 12px, vertically centred).

### F. `product-media.liquid` (`.m-media-gallery`, disabled section)

- Frame: `.m-product-media--item` — `snippets/product-media.liquid:126`; `assets/product.css:1` has `.m-product-media--item{position:relative;overflow:hidden}`. Bottom-right on mobile is taken by `.m-product-media--zoom-icon` (`product.css`: `top:auto;bottom:10px` under 767px).

---

## 3. What a colour swatch actually does to each gallery

### A. `shopdev` (live b2g1) — **JS filter of existing slides. NO re-render.**

Chain:
1. Swatch button: `<button class="pdp-color-swatch pdp-option-selector" data-option-position data-option-value data-section-id>` — `shopdev…:1106-1123`.
2. Click handler `shopdev…:2146-2180`: toggles `.active`/`.is-selected`/`aria-pressed`, updates the colour label, calls `findVariant()` then `updateVariant(matchedVariant)`.
3. `updateVariant` → `updateProductMedia(variant)` — `shopdev…:2337`.
4. `updateProductMedia` — `shopdev…:2273-2327`: matches `.pdp-media-item` by `data-media-alt` containing the normalised colour (`:2283-2287`), falls back to the variant's featured media window (`:2288-2295`), then to all media (`:2296-2298`); **the only DOM mutation is `classList.remove('is-visible')` / `classList.add('is-visible')`** on the pre-rendered items (`:2309-2314`), plus the same toggle on `.pdp-mobile-media-thumb` (`:2315-2326`).
5. The only `innerHTML` in the whole flow is `priceDisplay.innerHTML = priceHtml` (`shopdev…:2354`) — **price blocks only, never the media grid**.
6. Independently confirmed in the theme's own docs: `sections/celeste-swatch-expander.liquid:10-12` — *"the buy-box variant JS only toggles .is-selected/.active and re-renders the price — it never rebuilds the grid"*.

**Consequence:** on the live PDP an overlay injected into each `.pdp-media-item` is **never destroyed** by a colour change. It only becomes *hidden* if that particular item loses `is-visible`.

**Correct injection strategy (server-side, no JS needed for survival):**
- Render the badge in Liquid **inside the `for media in selected_product.media` loop**, as a sibling of the image inside `.pdp-media-item`, i.e. right where the shop-look trigger already goes at `shopdev…:311-322` / before the closing `</div>` at `:323`. Every one of the N media items then owns its own badge, so whichever items become `is-visible` for the new colour already carry it. Zero JS, zero MutationObserver, survives every colour change, survives `shopify:section:load` in the editor, and works with JS off.
- If the text must vary **per colour**, pass the value per item from the same source `updateProductMedia` uses (`data-media-alt`'s `" - {Colour}"` tail) and stamp it at render time. Only if the text must change for a colour whose media is *shared* would you need a listener — in that case hook `updateVariant`'s existing side effects, not the grid: add a small script that listens on clicks of `.pdp-option-selector[data-option-position="<colour pos>"]` (the same delegation `snippets/hl-pdp-parity.liquid:194-196` already uses) and rewrites `textContent` on the existing `[data-hl-model-badge]` nodes. Never re-create the node.
- **Do NOT** inject via JS into `.pdp-media-item.is-visible` only: `updateProductMedia` changes which items are visible, so a JS-injected node placed on today's visible set ends up on a hidden tile after a colour switch.

### B. `product-media-gallery` / `main-product` — **JS filter, badge already re-textedon colour change**

- `assets/theme.js:1592-1611` listens for `variant:change` on `[data-product-root]`, calls `filterToVariantColor(variant)` (`:1624-1629`) → `applyColor(color)` (`:1636-1688`).
- `applyColor` sets `slide.hidden` / `thumb.hidden` (`:1652-1666`), hydrates deferred placeholders (`hydrate`, `:1702-1738`), then at `:1687` calls `updateModelNote(this._color)`.
- `updateModelNote` (`theme.js:1752-1771`) reads the JSON map off `note.dataset.modelNotes`, case-insensitively keys it by colour, falls back to `note.dataset.modelNoteDefault`, and sets `note.textContent` / `note.hidden`. **The element itself is never re-created**, because it lives in `.pdp-gallery__main` *outside* the filtered `[data-gallery-slide]` set (`product-media-gallery.liquid:351-375`).
- Size-only changes are deliberately skipped (`theme.js:1642`, `:1607-1609`) so the badge and rail position are not reset.
- **This is the reference architecture to clone onto the shopdev gallery.**

### C. `pdp-vuori` — JS filter, no re-render

`assets/pdp-vuori.js:138-149` `applyColour(colour)` sets `s.hidden = !show` on `[data-pdp-slide]` and writes `wrap.dataset.selectedColour`. Called from the state machine at `:285`. Model note text for the colour is separately pushed at `:334` (`noteEls.forEach(n => { n.textContent = note; n.hidden = !note; })`) — but into the **size picker helper line**, not the gallery (see §4).

### D. `tc-gallery` / TC + amz — **FULL RE-RENDER. A JS-injected badge inside the track IS destroyed.**

`assets/tc-pdp.js:126-156` `showColour(colour)` fetches `/products/{handle}.js` and does `this.track.innerHTML = media.map(...)` at **`:144`** and `this.thumbs.innerHTML = ...` at **`:150`**.
- A badge inside `.tc-gallery__slide` is wiped on every colour change.
- **Correct anchor: `.tc-gallery__stage`** (`snippets/tc-gallery.liquid:66`, `position:relative` at `tc-pdp.css:48`) — a sibling of `[data-tc-track]`, never touched by that `innerHTML`.
- `sections/amz-gallery.liquid` additionally rebuilds slides into `.tc-gallery__slide.amz-g__pair` panes in JS (`:412-471`), another reason to stay outside the track.

---

## 4. `snippets/gs-buybox-model-info.liquid` (779 bytes on disk) — what it renders today

Full contents documented at `snippets/gs-buybox-model-info.liquid:1-18`:

- **Renders:** `<div class="gs-block gs-block--model-info"><p class="gs-model-info" data-gs-model-info>` with an info icon (`gs-icon`, `icon: 'info'`, size 16) and `<span class="gs-model-info__text">{{ text | escape }}</span>`. Guarded by `{%- if text != blank -%}` (`:11`).
- **Where:** in the **BUY BOX, not the gallery.** `sections/gs-main-product.liquid:179-182` injects it immediately *before* the `info_rows` block in the block loop; `:223-225` is the fallback that appends it at the end of `<gs-buybox>` if no `info_rows` block exists. Owner comment says "Owner: BUYBOX".
- **Metafield-driven — yes, three-tier cascade** at `sections/gs-main-product.liquid:68-78`:
  1. `product.metafields.gymshark.model_info.value | strip`
  2. else `product.metafields.custom.model_info.value`
  3. else `section.settings.model_info`
  4. Gated by `section.settings.show_model_info` (schema at `:292` and `:298-300`, default text `Model is 5'8", wearing size S.`).
- **It is gymshark-only in practice** — the only template wiring `gs-main-product` is `templates/product.gs-pdp.json`, and all 170 `gs-pdp` products are gymshark. **It is not on any of the 182 live b2g1 PDPs.** It is also a text row in a column, not an overlay — no `position:absolute` anywhere; it cannot be reused as-is for the bottom-right requirement.

---

## 5. Existing metafields for model height / size worn

### Definitions (Admin API `metafieldDefinitions(ownerType: PRODUCT)`, 115 defs)

| namespace.key | type | name | verdict |
|---|---|---|---|
| **`custom.model_info`** | `single_line_text_field` | "PDP Model Info" | **best existing candidate** — exact format already: `Model is 5'8", wearing: S` |
| `gymshark.model_info` | `multi_line_text_field` | "Gymshark · Model info" | gymshark-only, populated on 170/170 gymshark products, 0/238 non-gymshark |
| `custom.fit` | `single_line_text_field` | "PDP Fit" | fit *descriptor* (`"Regular"`), not model height |
| `gymshark.fit`, `gymshark.size_and_fit`, `gymshark.size_guide`, `gymshark.size_guide_name` | various | gymshark namespace | not model height |
| `custom.filter_fit` | `single_line_text_field` | "Fit" | filter facet only |
| `custom.true_to_size_pct` | `number_integer` | "True-to-size %" | related but different |
| `custom.pdp_size_chart_body_measurements` / `custom.pdp_size_chart_data` | `json` | (unstructured, no definition) | size chart tables, contains per-size waist/hips/inseam |

**No definition exists for:** `custom.model_notes`, `custom.size_worn`, `custom.model_height`. Checked explicitly — `sw` and `mh` returned 0 values across all 408 products.

### Actual data coverage (all 408 products queried)

| metafield | non-gymshark (238) with a value | gymshark (170) |
|---|---|---|
| `custom.model_info` | **3** | 0 |
| `custom.model_notes` (json, **no definition**) | **26** | 0 |
| `gymshark.model_info` | 0 | **170** |
| `custom.size_worn` | 0 | 0 |
| `custom.model_height` | 0 | 0 |

`custom.model_info` coverage by suffix (non-gymshark):
- `buy-2-get-1-free`: **3 / 192** — `lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings`, `seamless-scrunch-legging-image-test`, `ultrasculpt-everyday-legging-b2g1f-49-95`. All three read exactly `Model is 5'8", wearing: S`.
- every other suffix: 0.

`custom.model_notes` (the per-colour JSON map that `product-media-gallery.liquid:82` and `theme.js:1758` consume) exists on 26 products — 24 of them `vuori-with-true-classic` DRAFT, 1 UNLISTED, 1 with no suffix. **Zero on `buy-2-get-1-free`.** Example value (from `…-training-leggings-v1`):

```json
{"Carbon":"Model is 5'8\" | Size S.","Volcanic Ash":"Model is 5'5\" | Size XS.",
 "Hot Fudge":"Model is 5'7\" | Size M.","Deep Woodland Green":"Model is 5'8\" | Size S.",
 "Mood Indigo":"Model is 5'9\" | Size S."}
```
Keys are exact `Color` option values (that product has 18 colours, only 5 keyed) — matching is case-insensitive in both Liquid (`product-media-gallery.liquid:89-94`) and JS (`theme.js:1762-1768`).

### Verdict for the badge

The **schema you want already exists and is already wired end-to-end** — `custom.model_notes` (json, per-colour map) with `custom.model_info` / section setting as the single-value fallback. What does **not** exist:
1. `custom.model_notes` has **no metafield definition** (it is unstructured), so it is invisible in Admin and cannot be bulk-edited via the product editor. Define it as `json` in `custom` if the merchant needs to fill it.
2. **Data is missing for the 182 live products.** 189 of 192 `buy-2-get-1-free` products have neither `model_info` nor `model_notes`. A backfill is required regardless of which metafield is chosen.
3. If the copy must literally read `Model is 5'8" wearing size L`, note the two existing formats differ (`Model is 5'8", wearing: S` vs `Model is 5'8" | Size S.`) — pick one and normalise on backfill, or template it from two new scalar fields (`model_height` + `size_worn`) which do not exist today.

Other consumers of `custom.model_notes` you must not break if you change its shape:
- `snippets/pdp-size-picker.liquid:53-56`, `:90-93` (size-picker helper line, `[data-pdp-model-note]`)
- `snippets/pdp-accordions.liquid:39-42`, `:116-119`
- `snippets/pdp-size-guide.liquid:58-61`, `:124`, `:222-226` (`[data-pdp-model-note-drawer]`)
- `sections/tc-product-details.liquid:42`
- `sections/pdp-vuori.liquid:279-280` (writes the whole map into `<script type="application/json" data-pdp-model-notes>`)
- `snippets/product-media-gallery.liquid:82-96`, `:367-373` + `assets/theme.js:1752-1771`

---

## 6. Zoom / lightbox — does the badge need to go there too?

| gallery | zoom/lightbox | is the frame badge inherited? |
|---|---|---|
| **shopdev (live)** | **`.pdp-zoom-overlay`** — built in JS at `shopdev…:2439-2490`, `document.body.appendChild(overlay)` at `:2456`. Contains only a bare `<img>` + `.pdp-zoom-close`. CSS `celeste-pdp-new-styles.liquid:443-451` (`position:fixed;inset:0;z-index:100050`). Opens from `grid.addEventListener('click', …)` on `.pdp-media-item.is-visible img` (`:2474-2480`), `hiRes()` rewrites `width=` to 1600 (`:2458`). | **NO.** The overlay is a body-level sibling with a fresh `<img>`; nothing from `.pdp-media-item` is cloned. A badge must be added separately: append a node into `overlay` (or a second `<span>` beside `zoomImg`) and set its text in `openZoom()`. This is the one place that needs new JS. |
| `product-media-gallery` | **`.pdp-lightbox`** native `<dialog data-gallery-lightbox>` — markup `product-media-gallery.liquid:499-510`, `[data-lightbox-scroller]` filled by `openLightbox` (`theme.js:1552-1572`), CSS `:811-917`. | NO — the model note lives in `.pdp-gallery__main`, outside the dialog. Currently not shown in the lightbox either. |
| `gs-gallery` | **`<gs-zoom-viewer>` / `<dialog class="gs-zoom" data-gs-zoom-dialog>`** — `snippets/gs-gallery.liquid:242-262`; class `GsZoomViewer` at `assets/gs-gallery.js:540`, `customElements.define` at `:939`. Note `_applyFilter` closes it on every colour change: `gs-gallery.js:205`. | NO — single `[data-gs-zoom-img]` + `.gs-zoom__bar`. |
| `pdp-vuori` | **`<dialog class="pdp-v-lightbox" data-pdp-lightbox>`** — `snippets/pdp-gallery-vuori.liquid:172-178`; track filled via `ltrack.innerHTML = ''` then rebuilt (`assets/pdp-vuori.js:96`, `:126`). | NO. |
| `tc-gallery` | no lightbox; in-place arrows + progress only. | — |

**Zoom trigger note for shopdev:** `.pdp-media-item img{cursor:zoom-in}` is set at `celeste-pdp-new-styles.liquid:441`. The click handler at `shopdev…:2474-2476` explicitly bails on `.pdp-shop-look-trigger` (`:2475`) and only fires for `e.target.closest('.pdp-media-item.is-visible img')` — so a **non-`<img>` badge with `pointer-events:none` will not swallow the zoom click**. Give the badge `pointer-events:none` (as `.pdp-gallery__model-note` does at `product-media-gallery.liquid:558`) and no exclusion is needed.

---

## 7. Mobile vs desktop: same markup or two blocks?

### shopdev (live b2g1) — **ONE set of markup, CSS-switched. Same `.pdp-media-item` nodes on both.**

There is exactly one `.pdp-image-grid` (`shopdev…:270`) and one `<div class="pdp-bg-product pdp-media-item">` per media (`:280`). There is **no separate mobile block** — but there IS a separate mobile thumbnail rail: `<div class="pdp-mobile-media-thumbs" id="pdp-mobile-media-thumbs-{{ section.id }}">` with `<button class="pdp-mobile-media-thumb">` per media (`shopdev…:359-379`), gated by `section.settings.show_nav_media_mobile` (`true` in the live template).

Three CSS bands (`snippets/celeste-pdp-new-styles.liquid`, line 19 is the minified block; `@media` offsets 5708 / 9006 / 14311 / 14976 / 20277 / 23312 / 30013 / 38592 / 44893 / 51304):

- **Desktop `@media (min-width:1024px)`** — `.pdp-media-panel{width:66% !important;max-width:918.72px}`, `.pdp-image-grid{display:grid !important;grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:8px}`, `.pdp-media-item{display:none !important;overflow:hidden !important}` / `.is-visible{display:block !important}`, images `aspect-ratio:455/569;object-fit:cover`. Up to 6 tiles (`max_product_images = 6`) in a 2×3 grid. `.pdp-mobile-media-thumbs{display:none !important}`.
- **Mobile `@media (max-width:768px)`** — `.pdp-media-panel{width:100% !important;padding:0 16px 10px}`, `.pdp-image-grid{display:flex !important;overflow-x:auto;scroll-snap-type:x mandatory;gap:0 !important}`, `.pdp-media-item.is-visible{flex:0 0 100% !important;scroll-snap-align:start;scroll-snap-stop:always}` → one image per view swipe strip. `.pdp-mobile-media-thumbs{display:flex}` (also `celeste-pdp-new-styles.liquid:537-549`, `assets/hl-pdp-parity.css:230-237`).
- **Mobile/tablet `@media (max-width:1023px)` + JS class** — `sections/celeste-swatch-expander.liquid:212-247` `applySwipeStrip()` adds `.clx-gallery-fallback` to every `.pdp-image-grid` that has a visible item, re-applied on `DOMContentLoaded`, +800ms, +2000ms, `orientationchange`, debounced `resize` (150ms) and `shopify:section:load` / `shopify:section:select`. Its CSS (`celeste-swatch-expander.liquid:45-60`) forces the flex swipe strip with `aspect-ratio:455/420 !important`, `position:relative !important`, `overflow:hidden !important` on `.pdp-media-item.is-visible`, and `object-position:center 25% !important` on the img. `celeste-swatch-expander.liquid:64` reserves `aspect-ratio:455/420` on the grid for CLS. `assets/hl-pdp-parity.css:227-229` relaxes that to `aspect-ratio:auto !important;height:auto !important;align-items:flex-start !important`.
- Tablet band `1024-1199px` exists at offset 23312, and `celeste-pdp-new-styles.liquid:567` narrows `.pdp-media-panel` to 58% in one band.

**Badge implications for shopdev:**
- One Liquid insertion inside the media loop covers **both** breakpoints — the badge rides `.pdp-media-item`, which is `position:relative` in all three bands (base at `:385`, mobile `!important` at `celeste-swatch-expander.liquid:54`).
- On **mobile** the item is the full-width hero, so `bottom/right: 12px` reads as the requested bottom-right of the photo. The mobile crop is `object-position:center 25%` on a `455/420` frame — the badge sits over the lower third of the model's legs; check contrast there.
- On **desktop** there are up to 6 tiles side by side. Decide: badge on **every** visible tile (simplest, matches `.pdp-shop-look-trigger--over`'s `shop_look_trigger_scope: 'all_visible_media'`), or only the first — in which case use `{% if forloop.first %}` inside the Liquid loop, but note that the *first* item is not always visible after a colour switch (`updateProductMedia` reorders the matched set by featured media at `:2299-2307` and caps at 6 at `:2308`). The robust choice on desktop is a CSS-only "first visible" selector or every tile.
- Below the grid, `.celeste-lead-video` cells (`shopdev…:339-348`) sit outside `.pdp-image-grid` and outside the gallery JS — they get no badge, which is correct.

### Other galleries, mobile vs desktop

- **`product-media-gallery`** — same markup, CSS-switched. Under 990px everything collapses to a snapping horizontal carousel (`:617-629`) with a horizontal thumb strip (`:639-654`); at `@media screen and (min-width: 990px)` (`:697-730`) `--stacked` becomes a vertical grid, `--grid` a 2-col grid with `:first-child` spanning (`:716-718`), and `--thumbs-left` becomes `grid-template-columns: 68px minmax(0,1fr)` (`:725-728`). The model note anchors to `.pdp-gallery__main`, which exists in both — one element covers both, with desktop offsets bumped at `:569-576`. Phone frame ratio pinned via `--gallery-ratio` (`:956-966`).
- **`pdp-vuori`** — same markup; slides go `flex:0 0 calc(100vw - 19px)` / `calc(100% - 19px)` (`pdp-vuori.css:252`, `:800`) with a desktop override at `:928-938`.
- **`gs-gallery`** — same markup, one breakpoint at 990px: carousel + dots below, 2-col grid + sticky index rail above (`gs-gallery.css:28-53` vs `:188-286`). One badge on the `<li>` covers both; keep it clear of `.gs-gallery__rail-col` (`right:12px`, `width:40px`, `z-index:3`) on desktop.
- **`tc-gallery`** — same markup; `.tc-gallery` is 1-col under 990 and `80px minmax(0,1fr)` above (`tc-pdp.css:46`, `:69`); arrows only appear ≥990 (`:77`), progress bar only below (`:78`).

---

## Bottom line for the build

1. **Target `sections/shopdev-halara-legging-product-page-new.liquid:280-323`** — that is 182 of 182 live non-gymshark PDPs.
2. **Render the badge server-side inside the `for media in selected_product.media` loop**, as the last child of `.pdp-media-item`, in the same slot the shop-look trigger uses (`:311-322`). `.pdp-media-item` is already `position:relative` in every breakpoint. Style it `position:absolute;right:12px;bottom:12px;z-index:25;pointer-events:none` — mirroring `.pdp-shop-look-trigger--over` (`celeste-pdp-new-styles.liquid:385`, `:397`, `:427`) which sits at bottom-left with `z-index:30`.
3. **It survives every colour change for free**, because `updateProductMedia` (`:2273-2327`) only toggles the `is-visible` class and never rebuilds the grid. No MutationObserver, no re-injection, works with JS off.
4. **Copy the data model from `snippets/product-media-gallery.liquid:82-96` + `:367-373` + `assets/theme.js:1752-1771`** — `custom.model_notes` (json, per-colour) with `custom.model_info` then a section setting as fallback. That path is already proven and already has 26 products of real data.
5. **Two gaps to close:** define `custom.model_notes` as a `json` product metafield (it currently has no definition), and backfill — 189 of 192 `buy-2-get-1-free` products have no model data at all.
6. **The zoom overlay needs its own line of code** — `.pdp-zoom-overlay` is built fresh on `document.body` at `shopdev…:2442-2456` and inherits nothing; add a badge node there and set its text inside `openZoom()` (`:2459-2468`).
7. `snippets/gs-buybox-model-info.liquid` is **not** reusable for this: it is a static buy-box text row on the gymshark-only `gs-pdp` template, not an overlay.