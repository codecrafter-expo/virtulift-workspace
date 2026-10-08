## The detailed size chart

**Scope.** One size-chart drawer, one data shape, four products: `STRAIGHT/pack` (7999863226419, XS–XL, Length 7/8+Full), `PLUS` (7988999553075, 1X–4X, Length 7/8+Full), `FLARE` (7847409844275, XS–XL, no Length), `BOOTCUT` (7844806590515, XS–XL, no Length). The drawer shell already exists on live theme `146022301747` and is reused; what changes is the data contract, the fit-guide block, the length-state wiring and the measurement strip.

**The one rule, stated before anything else.** A number that Celeste does not hold is rendered as an em dash (`—`), never as a borrowed number. Three fallbacks must be deleted in the build because each of them invents data today:

1. `assets/pdp-size-chart-v2.js` carries a hard-coded `defaultBody` / `defaultProduct` table (reported at ~L79–91 of the live asset; re-pull before editing). Any product shipped without chart data silently renders *those* numbers. Delete the literals; render the empty state instead.
2. The live strip's bucket resolver falls through `row.measurements[want] || row.measurements['default'] || row.measurements.full` and then to `keys[0]` (verified at `sections/shopdev-halara-legging-product-page-new.liquid:2304–2310`, pulled copy of theme 146022301747). A missing length bucket must render `—`, not the first bucket it finds.
3. `snippets/clx-pack-guide.liquid` L25–31 renders `clx-pack-us-compare-lengths.jpg` with the alt text `"25-inch inseam vs 27-inch inseam. Full Length is 2 inches longer."` baked in, outside the data guard at L32. Correct for the pack (25/27) and wrong for PLUS (25/28). Both labels and the delta must be computed from `garment`, and the whole control gated on the product having ≥2 sellable lengths.

Provenance is recorded per value block, not per file, and the renderer refuses to print a block whose `source.kind` is `unverified` unless `publish: true` is set explicitly by a human.

---

### (a) The data schema

One new product metafield: **`custom.pdp_size_chart_v3`**, type `json`. New key, not an edit of `custom.pdp_size_chart_data`, so the live renderer keeps working until cutover. On cutover, delete both `custom.pdp_size_chart_data` and `custom.pdp_size_chart_body_measurements` (the latter exists only on FLARE and BOOTCUT, holds 2 rows, contradicts the payload on the same product — XS waist `24-26` vs `25.5-26.5` — and is never read because `json_metafield` wins).

#### Skeleton

```jsonc
{
  "schema": 3,
  "product_id": 7999863226419,
  "title": "Size Chart",

  // Which ladder this product sells. Drives nothing cosmetic - it is the
  // assertion key for QA and the gate on the fit-guide block.
  "size_ladder": "xs_xl",            // "xs_xl" | "1x_4x"
  "sizes": ["XS","S","M","L","XL"],  // MUST equal product.options["Size"].values, in sell order

  "default_country": "US",
  "default_unit": "in",              // "in" | "cm"

  // --- LENGTH AXIS -------------------------------------------------------
  // One entry per length the chart can show. `option_value` is the EXACT
  // Shopify Length/Inseam option value, or null when the product has no
  // length axis. Never match on `code`; join variants on `option_value`.
  "lengths": [
    { "code": "l78",  "label": "7/8 Length",  "option_value": "7/8 Length",
      "sellable": true,  "height_band": { "in": null, "cm": null },
      "source": { "kind": "unverified", "ref": "inherited from pdp_size_chart_data", "captured": "2026-10-08" } },
    { "code": "full", "label": "Full Length", "option_value": "Full Length",
      "sellable": true,  "height_band": { "in": null, "cm": null },
      "source": { "kind": "unverified", "ref": "inherited from pdp_size_chart_data", "captured": "2026-10-08" } }
  ],
  "default_length": "l78",           // must be a code in `lengths` with sellable:true

  // --- COUNTRY LADDERS ---------------------------------------------------
  // Per-ladder, NOT per-row, so a ladder we do not hold is an absent object
  // rather than a column of blanks. Only ladders present here are offered
  // in the country select.
  "country_ladders": [
    { "code": "US", "label": "US SIZE",
      "values": { "XS": "0-2", "S": "4-6", "M": "8-10", "L": "12-14", "XL": "16" },
      "source": { "kind": "halara_api", "ref": "pid 303582 / Regular / bodySize[].ladders.US", "captured": "2026-10-08" } },
    { "code": "UK", "label": "UK SIZE", "values": { "...": "..." }, "source": { "...": "..." } }
    // EU, AU, JP, KR, FR - each present only if held
  ],

  // --- BODY (circumference) ---------------------------------------------
  // Length-invariant by design. In every payload observed - Celeste's four
  // products and all six Halara bootcut groups and both Halara plus groups -
  // waist and hip are identical across lengths. Do NOT duplicate rows per
  // length. `by_length` exists only for a product that is actually measured
  // to differ, and QA fails if it is populated without a `measured` source.
  "body": {
    "title": "Body Measurements",
    "note": "These measurements reflect body circumference ranges for each size.",
    "columns": ["waist", "hip"],     // render order; only keys present here are columns
    "rows": {
      "XS": { "waist": { "in": "25.5-26.5", "cm": "65-67.5" },
              "hip":   { "in": "35-36",     "cm": "89-91.5" } }
      // one entry per size in `sizes`
    },
    "by_length": null,
    "source": { "kind": "halara_api", "ref": "pid 303582 / bodySize (invariant across all 6 groups)", "captured": "2026-10-08" }
  },

  // --- GARMENT (flat measurement) ---------------------------------------
  // Keyed size -> length code -> dimension. A length a size does not exist
  // in is ABSENT, not null-filled (PLUS 4X has no Full Length variant).
  // A dimension we do not hold is null and renders an em dash.
  "garment": {
    "title": "Product Measurements",
    "note": "Measurements are taken manually and may vary by up to 0.6 in.",
    "columns": ["inseam", "outseam"],        // extend with thigh | front_rise | leg_opening | waistband once measured
    "rows": {
      "XS": {
        "l78":  { "inseam": { "in": "25", "cm": "63.5" }, "outseam": { "in": "34", "cm": "86" },
                  "thigh": null, "front_rise": null, "leg_opening": null, "waistband": null },
        "full": { "inseam": { "in": "27", "cm": "68.5" }, "outseam": { "in": "36", "cm": "91" },
                  "thigh": null, "front_rise": null, "leg_opening": null, "waistband": null }
      }
    },
    "source": { "kind": "unverified", "ref": "no upstream source located for the straight-leg pack", "captured": "2026-10-08" }
  },

  // --- FIT GUIDE (height x weight -> size) -------------------------------
  // null on every Celeste product today. See the gap list: there is no
  // publishable source for any of the four. Block is hidden when null.
  "fit_guide": null,
  /* shape when held:
  "fit_guide": {
    "title": "Size Guide",
    "axis_y": { "in": "Height (in)", "cm": "Height (cm)" },
    "axis_x": { "in": "Weight (lbs)", "cm": "Weight (kg)" },
    "show_length_column": false,          // true only when rows name lengths WE sell
    "weight_columns": {
      "in": ["99-110","110-121","121-132","132-143","143-154","154-165","165-176","176-187","187-198","198-209","209-220"],
      "cm": ["45-50","50-55","55-60","60-65","65-70","70-75","75-80","80-85","85-90","90-95","95-100"]
    },
    "rows": [
      { "height": { "in": "5'3\"-5'7\"", "cm": "160-170" },
        "length_code": "full",            // null when show_length_column is false
        "cells": ["XS","S","S","S/M","M","M/L","L","XL","XL","XL", null] }
    ],
    "source": { "kind": "measured", "ref": "...", "captured": "..." }
  } */

  // --- MODEL FIT ---------------------------------------------------------
  // ONE shape. Today pack+plus store model_fit.title as {in,cm} and
  // flare+boot store it as a plain string; v3 ends that union. `wearing`
  // is a size code, so the sentence is composed by the renderer, not stored.
  "model_fit": {
    "title": "Model Fit",
    "image": "https://d34re67sqnn6a0.cloudfront.net/3bd9ef2c42774d7a97c31064618c7153.jpg",
    "image_alt": "Model fit",
    "height":  { "in": "5'9\"", "cm": "175.5" },
    "bust":    { "in": "34",    "cm": "86.5" },
    "waist":   { "in": "25",    "cm": "63.5" },
    "hip":     { "in": "38.5",  "cm": "98" },
    "wearing": "S",
    "source": { "kind": "halara_api", "ref": "...", "captured": "2026-10-08" }
  },

  // Additional fit models. flare/boot currently carry three (Yoyo XS, Jing M,
  // Mahi L) from a site-wide template shared by 182 products - they are NOT
  // those products' models and must not ship until re-sourced per product.
  "fit_models": [],

  "how_to_measure": {
    "title": "How To Measure",
    "body_image": "https://mpir.halaracdn.com/...551416316883-342x.jpg",
    "product_image": "https://mpir.halaracdn.com/...382186942707-342x.jpg",
    "body_tips": [
      { "title": "Waist", "copy": "Measure around your natural waist, the narrowest part of your torso." },
      { "title": "Hips",  "copy": "Stand with feet together and measure around the fullest part of your hips, keeping the tape level." }
    ],
    "product_tips": [
      { "title": "Outseam", "copy": "Measure from the top of the waistband down the side seam to the hem." },
      { "title": "Inseam",  "copy": "Measure from the crotch seam to the bottom hem." }
    ]
  },

  "provenance": {
    "captured": "2026-10-08",
    "unverified": ["garment", "lengths[].height_band"],
    "publish_unverified": false        // renderer prints a block with kind:"unverified" only when true
  }
}
```

#### `source.kind` vocabulary

| kind | meaning | allowed to publish |
|---|---|---|
| `halara_api` | pulled from a named Halara `productId` + `groupName`, with `currentChoose` asserted | yes |
| `vendor_spec` | supplier tech pack / DSers listing, file path recorded in `ref` | yes |
| `measured` | someone measured the garment; `ref` names who, when, which sample | yes |
| `derived` | arithmetic on a published block (e.g. cm from in); `ref` names the formula | yes |
| `unverified` | inherited from the old metafield with no traceable origin | **no** (gated on `publish_unverified`) |

#### What differs between the two ladders

Nothing structural. The 1X–4X page uses the **same** schema with `size_ladder: "1x_4x"`, `sizes: ["1X","2X","3X","4X"]`, and two consequences that are data, not code:

- `garment.rows["4X"]` has only the `l78` key. There are 81 PLUS variants: 48 at 7/8 across all four sizes, 33 at Full across 1X–3X only. The absence is correct; the renderer must drop the 4X cell from the Full Length table, not blank it and not invent it.
- `fit_guide` is `null` and stays `null`. Halara's plus source (`productId 187337`, `sizeGuideType 0`) returns `bodySizeGuide`, `inBodySizeGuideSort` and `cmBodySizeGuideSort` all empty — there is no upstream height/weight grid at plus sizes at all.

#### Build-time assertions (`tools/build_size_chart_metafield.py`, fail the build on any)

1. `sizes` == the product's Shopify `Size` option values, same order.
2. Every `lengths[].option_value` that is non-null exists in the product's Length/Inseam option values; every sellable length value on the product appears in `lengths`.
3. If the product has no length axis: `lengths` has exactly one entry with `option_value: null`, `sellable: true`. (This is what fixes FLARE and BOOTCUT, which today declare a two-length toggle for a length they do not sell.)
4. `default_length` ∈ `lengths[].code` where `sellable`.
5. `body.rows` and `garment.rows` key sets == `sizes`.
6. For each size × sellable length, a variant exists, **or** the garment entry is absent (not null-filled).
7. Every `in` value has a matching `cm` value and vice versa. (Catches the pack's existing `XS 34in/86cm` vs `S 34in/87cm` — same inch value, different cm.)
8. `fit_guide.rows[].cells` length == `weight_columns.in` length == `weight_columns.cm` length.
9. No `fit_guide` cell names a size outside `sizes`. (Halara's bootcut matrix contains `XXS` in the Extra Tall row; Celeste sells no XXS.)
10. No two products share a canonical hash of `body` + `garment` unless both carry `source.kind` naming the same upstream row set. (Today FLARE and BOOTCUT share a byte-identical payload, sha256 `8aad16385334e4d2`, which is a site-wide template on 182 products across 20 product types including dresses and tank tops.)
11. `publish_unverified` is `false` unless the commit message names who approved it.

---

### (b) The exact tables and columns the modal must show

One tab. **Do not render a tab bar.** Halara's second tab, "What's My Size?", is a body-measurement capture form backed by `POST /mall-rest/api/v2/rec/sizeRecommend` and `GET /mall-rest/api/v1/userInformation/getUserBodySizeInfo`; it needs a profile store and cannot be ported statically. A tab bar with one tab is a dead control.

Block order, top to bottom:

**Block A — Fit Guide** (`data-size-chart-section="fit"`, new). Rendered only when `fit_guide != null`. Columns: `Height (in|cm)` · `Length` (only when `show_length_column`) · 11 weight-band columns. Cells hold a size code, a slashed pair (`M/L`), or `—` for `null`. **Hidden on all four Celeste products today.**

**Block B — Body Measurements** (`data-size-chart-section="body"`). 4 columns: `Size` · `<CODE> SIZE` (the selected ladder) · `Waist (in|cm)` · `Hip (in|cm)`. No length pills here — body is length-invariant, so the second pill row Halara renders over this table is removed (it changes nothing but an unprinted height band). One row per entry in `sizes`.

**Block C — Product Measurements** (`data-size-chart-section="product"`). 3 columns today: `Size` · `Inseam (in|cm)` · `Outseam (in|cm)`. Extends to `Thigh` · `Front Rise` · `Leg Opening` · `Waistband` as `garment.columns` grows. Length pills sit above this table only. Rows: one per size that exists in the active length.

**Block D — Model Fit** (`data-size-chart-section="model"`). Image + one composed line + three measurements. The line is composed, never stored: `Model is {height[unit]}{unit=="in" ? "" : "cm"}, wearing: {wearing}` then `Bust {bust} · Waist {waist} · Hip {hip}`. Plus `fit_models[]` as rows of `Name · Wearing · Bust · Waist · Hip` when non-empty.

**Block E — How To Measure** (`data-size-chart-section="measure"`). Two image + tip-list columns, body then product.

#### What each block holds today, per product

| Block | STRAIGHT/pack | PLUS | FLARE | BOOTCUT |
|---|---|---|---|---|
| A Fit Guide | none | none | none | none |
| B Body | XS–XL, 7 ladders. Waist/hip verified identical to Halara pid 303582 XS–XL body table | 1X–4X, 7 ladders. Verified byte-for-byte against Halara pid 187337 in **both** units, ladders included | XS–XL, 4 ladders (US UK EU AU). Waist/hip match Halara XS–XL; **EU shifted one full step** | identical string to FLARE |
| C Garment | 7/8 = 25in / outseam 34, 34, 34.5, 35, 35.5; Full = 27in / 36, 36, 36.5, 37, 37.5. **No upstream source found** | 7/8 = 25in / 35.5, 36, 37, 37.5; Full = 28in / 38.5, 39, 40 (1X–3X). Verified against pid 187337 both units | `78` = 25in / 34, 34.5, 35, 35.5, 36 — **matches no Halara group**. `full` = 28in / 37, 37.5, 38, 38, 38.5 — **is Halara bootcut Extra Petite in inches**, cm re-derived from the inches (Celeste M/L = 96.5cm; Halara's own = 96 / 97) | identical string to FLARE. The real bootcut Regular is inseam **31in**, outseam 40, 40.5, 41, 41.5, 42 |
| D Model Fit | 5'9" / 175.5cm, wearing S, 34 / 25 / 38.5 | 5'8" / 172.5cm, wearing 1X, 42 / 36 / 46.5 — matches pid 187337 | 5'8", wearing S, 34 / 24.5 / 36, plus 3 template models | identical string to FLARE |
| E How To Measure | images + 4 tips | images + 4 tips | tips only, all three image fields empty strings | identical string to FLARE |

---

### (c) Layout spec

#### Shell

Keep Celeste's existing right-hand drawer, not Halara's centred card. Live section settings on theme 146022301747 (verified at `sections/shopdev-halara-legging-product-page-new.liquid:2152–2156`):

| token | value |
|---|---|
| `--pdp-size-chart-drawer-width` | `80vw` |
| `--pdp-size-chart-drawer-max-width` | `1080px` |
| `--pdp-size-chart-overlay-opacity` | `0.28` (black) |
| `--pdp-size-chart-accent` | `#244317` |
| `--pdp-size-chart-border` | `#DADADA` |
| drawer scroll body padding | `32px 32px 0` desktop, `16px 16px 0` below 768px |
| z-index | `99999` (as rendered) |

Halara's measured equivalents, for reference only: centred card `1028 × 720` at 1440 (`height: 80vh`, `max-height: 800px`, radius 5px, no shadow); bottom sheet `390 × 675.2` at `top: 168.8` on mobile, radius `5px 5px 0 0`, scroll body `390 × 613.2`.

**Useful consequence of the wider drawer:** desktop content width is `min(80vw, 1080px) − 64px`. The 11-column fit table measures `978.8px`. It therefore fits without horizontal scroll once the content box reaches 979px, i.e. at viewport width ≥ **1304px**. Between 768px and 1304px it scrolls; keep `overflow-x: auto` on `.pdp-size-chart-table-wrap` with a 24px right-edge fade.

#### Table tokens

Halara's measured values, with its near-black remapped to Celeste's live `#333`:

```css
table            { border-collapse: collapse; table-layout: auto;
                   font: 400 12px/1.4 Mukta, sans-serif; }
th               { background:#F6F6F6; color:#333; font-weight:600;
                   padding:0 16px; border-bottom:1px solid #DDD;
                   text-align:center; height:32px; }
td               { background:#FFF;    color:#333; font-weight:400;
                   padding:0 16px; border-bottom:1px solid #DDD;
                   text-align:center; height:32px; }
/* no zebra striping anywhere - rows are separated by the 1px #DDD rule only */
th:first-child,
td:first-child   { width:90px; }       /* Size / Height column, pinned at both breakpoints */
```

Measured column widths to reproduce (Halara, `table-layout:auto` with only col 1 fixed):

- Desktop 1440, 963px wrapper — Body: `90 / 273.6 / 301.8 / 296.6`. Product: `90 / 412.4 / 459.6`. Fit table, 978.8px total: `90 / 94` then `66.9, 67.7, 69.7, 72.5, 72.9, 72.8, 72.3, 71.7, 71.8, 76.3, 78.9`.
- Mobile 390, 357px wrapper — Body: `90 / 83.5 / 92.1 / 90.5`. Product: `90 / 125.8 / 140.2`.

#### Fit table on mobile — do not ship the scroll

978.8px of table in a 357px wrapper is a 2.74× horizontal scroll nested inside an already-scrolling drawer. Below 768px, render Block A as one card per height band instead:

```
.clx-sc-fitcard        { border:1px solid #DDD; border-radius:5px; padding:12px 14px; margin-bottom:8px; }
.clx-sc-fitcard__band  { font:600 12px/1.4 Mukta; color:#333; margin-bottom:6px; }   /* e.g. 5'3"-5'7" */
.clx-sc-fitcard__row   { display:flex; justify-content:space-between;
                         height:32px; align-items:center;
                         border-top:1px solid #EEE; font:400 12px/1.4 Mukta; }
```
One row per weight band whose cell is non-null; null cells are omitted from the card entirely rather than printed as `—`.

#### Length pills

Rendered **once**, above Block C only. Halara's geometry, Celeste's palette:

| property | desktop | mobile (<768px) |
|---|---|---|
| height | 28px | 24px |
| border-radius | 20px | 13px |
| border | `1px solid #ECECEC` | same |
| type | `600 12px/1.4 Mukta` | same |
| padding | `0 16px` | same |
| gap | 8px | 8px |
| inactive | bg `#FFF`, text `#333`, border `#DDD` | same |
| active | bg `#244317`, text `#FFF`, border `#244317` | same |

(Halara fills the active pill white against a tinted ground; Celeste's drawer ground is white, so the fill inverts to the accent.)

#### Unit toggle

Already live in the header (`.pdp-size-chart-unit-btn[data-size-chart-unit]`, `aria-pressed`). Slider `#244317`, radius 13px, buttons 24px tall, labels `600 12px`, active `#FFF`, inactive `#333`. Transition `transform .25s cubic-bezier(.4,0,.2,1), width .25s cubic-bezier(.4,0,.2,1)`.

#### Country select

Already live: `button.pdp-size-chart-country-trigger[aria-haspopup="listbox"]` + `div[role="listbox"]`. Options come from `country_ladders[]`, **not** from the section setting `size_chart_country_options` (whose default is only `US,UK,EU,AU` and would hide the JP/KR/FR columns the pack and plus payloads hold).

#### Open trigger

`button.pdp-size-chart-link` in `.pdp-size-heading-row` (live, line 1362), right-aligned opposite the size label. `14px/21px`, weight 400, `#333`, underlined, `white-space: nowrap`, ruler SVG at `gap: 8px`. The measurement strip `.bsc-size-measure` (line 1410) is a second trigger on the same modal and stays so.

---

### (d) Interaction spec

| behaviour | spec |
|---|---|
| Open | `button.pdp-size-chart-link` or `.bsc-size-measure`; drawer gets `.is-open`, `aria-hidden="false"`, `inert` removed; focus moves to `aside[role="dialog"][tabindex="-1"]` |
| Close | `Escape` (verified closing at both 1440 and 390 on Halara), backdrop click (`[data-size-chart-close]`), the 36×36 close button; `inert` restored; focus returns to the trigger that opened it |
| Card click | `stopPropagation` — clicking inside the drawer never closes it |
| Tabs | none; one view, no tab bar |
| Unit toggle | **Pure presentation, no refetch.** Both units ship in the payload. One click re-labels: fit-table `axis_y` / `axis_x` / all 11 weight headers, Waist/Hip, Inseam/Outseam, and the Model Fit line — simultaneously |
| Country select | **One-column swap.** Only column 2 of Block B changes; waist/hip are identical across every ladder. Nothing else re-renders |
| Length pills | Single state value `state.length`. On open, seed from the shopper's currently selected Length option by matching it against `lengths[].option_value`; fall back to `default_length` only when nothing is selected. Pills are suppressed entirely (no empty row) when fewer than 2 `sellable` lengths exist |
| Remembered across sessions | `unit` and `country` only. `localStorage` keys `celeste_size_unit` (`in`/`cm`) and `celeste_size_country` (ladder code), 1 year, every read and write in `try/catch`, both defaulting from the payload when absent or when the stored ladder is not in `country_ladders`. **Length is never persisted** — it is reseeded from the variant on every open |
| Scroll lock | Desktop: none (body untouched). Mobile: `overflow: hidden` on the page scroll container plus `overscroll-behavior: contain` on the drawer. **Do not** use Halara's `position: fixed; top: -Npx` body freeze — that is the pattern already documented to strand iOS fixed chrome |
| a11y | `role="dialog"`, `aria-modal="true"`, `aria-labelledby` the drawer title, `inert` while closed; country trigger `aria-haspopup="listbox"` + `aria-expanded`; unit buttons `aria-pressed`; pills `role="group"` with `aria-label="Length"` and each pill `aria-pressed` |
| Re-pull tooling | Any script that re-reads Halara must key on `button[aria-haspopup="listbox"]`, `button[aria-pressed]`, real `<table>` and text content. Halara A/B-serves two builds of this component (CSS-module hashes vs Tailwind utilities, and in one arm only one tab), so class-based locators time out intermittently |

#### The measurement strip — three fixes, all required

`.bsc-size-measure` is a hidden button holding `[data-bsc-measure-body]` and `[data-bsc-measure-product]`. Verified on the pulled copy of live theme `146022301747`:

1. **Wrong bucket** — line 2304: `var want = String(cfg.default_length || 'default').trim().replace(/\s+/g,'_').toLowerCase();` reads the metafield's *static* `default_length`, never the shopper's selection. Fix: resolve `want` by matching the active Length button's `data-option-value` against `lengths[].option_value`, with `default_length` as the seed only. Never hard-code a code string.
2. **No refresh path** — the click delegate at 2331–2334 is scoped to `.pdp-size-option-block .pdp-size-btn`, but Length lives in `.pdp-length-option-block` (line 1313), and the `hl:variant-changed` / `variant:change` listeners at 2336–2337 do not fire on a length click. Fix: add `.pdp-length-option-block .pdp-size-btn` to the delegate. Fixing line 2304 alone does not fix the page.
3. **Unit-blind** — `inValue()` reads only `.in` and `cell()` appends the literal `' IN'` (lines 2312–2314, 2322–2327), so the strip ignores the drawer's unit state. Fix: read `state.unit` and emit the matching suffix.

Observed symptom today: PLUS size 1X with Full Length selected (variant 44935950630963) prints `Inseam 25 / Outseam 35.5` — the 7/8 values — where `full_length` holds `28 / 38.5`. The pack page prints `25 / 34` at size S regardless of length, identically at 1440×900 and 390×844. FLARE and BOOTCUT render correctly only because they have no Length option.

#### Files

| path | action |
|---|---|
| `theme/snippets/clx-size-chart.liquid` | new. Drawer shell + the inline `<script type="application/json" id="ClxSizeChart-{{ section.id }}">` payload + the renderer **inline** (no new theme asset — `upload_pack_assets.py` reads back `assets/clx-pack-*` at `first:100` and 51 pack assets already exist) |
| `sections/shopdev-halara-legging-product-page-new.liquid` | edit lines 2280–2343 only (the strip script). Leave the existing drawer in place until the new snippet is QA-green on the dev theme |
| `snippets/clx-pack-guide.liquid` | L19–20 hard-code `'7/8_length'` / `'full_length'`; L22 assumes `model_fit.title.in`; L23 reads `product_measurements.first` (always XS) for the Length card; L25–31 render the compare image outside the data guard; L209 attaches the Compare link to `.pdp-length-option-block`. All five read from `pdp_size_chart_v3` or are deleted |
| `tools/pull_halara_sizechart.py` | new. `GET https://api-proxy.halara.com/mall-goods-rest/api/v1/sizeChart?productId=<spuId>&bodyInseam=<groupName>&productInseam=<groupName>` — public, no auth, double-wrapped at `body.data.data`. Prefer `GET /mall-goods-rest/api/v1/goodsDetail/sizeMeasurements?productId=` which returns every group × size row in both units in one call. `productInseam` needs an **exact, case-sensitive** `sizeGroup[].groupName`; any unmatched value returns the default group with HTTP 200 and `code 0`. Always assert `sizeGroup[].currentChoose` / `productSizeGroup[].currentChoose` landed on the group requested, and enumerate valid group names from an unparameterised call first. No CelesteQAbot tag needed (halara.com is not the Celeste store) |
| `tools/build_size_chart_metafield.py` | new. Normalises a pull into `pdp_size_chart_v3`, runs the 11 assertions, writes provenance |
| `audit/sizechart/qa_sizechart.py` | new. Expectations read **live** from the payload, never typed as constants — `qa_guide.py` L20–21 loads a cached metafield dump and L102 asserts the literal `"7/8 Length 25″ inseam"`, which passes on data that has since changed |

---

### (e) Gap list — every size whose data Celeste does not hold

#### Missing or unpublishable by size

| Product | Size | What is missing | Where it must come from |
|---|---|---|---|
| STRAIGHT/pack | XS, S, M, L, XL | Garment inseam/outseam for **both** lengths has no traceable source. No Halara straight-leg counterpart exists: `/mall-goods-rest/api/v1/product-list?searchKey=...` returned 0 hits and two slug guesses returned soft-404 shells | Measure the sample, or pull the supplier tech pack. Mark `source.kind: "unverified"` until then and keep `publish_unverified: false` |
| STRAIGHT/pack | XS, S, M, L, XL | JP and KR ladder values read `S（Tall）` … `2XL（Tall）` (fullwidth parens, Latin label). Halara's XS–XL standard is `JP-S` … `JP-2XL` / `KR-S` … `KR-2XL` | Confirm against the pack's own source product, or drop the JP and KR ladders. Do not silently replace them with Halara's bootcut values — that would assert a mapping we have not checked for this garment |
| STRAIGHT/pack | XS vs S | `34in` maps to `86cm` at XS and `87cm` at S in the 7/8 bucket (and `36in`→`91`/`92` at Full). One of the four is wrong | Recompute cm from in, or re-measure. Assertion 7 catches it |
| PLUS | 4X | No `full_length` garment or body row — **correct**, zero 4X/Full Length variants exist | Nothing to source. The row is absent, and the renderer must omit the cell, not blank it |
| PLUS | 1X, 2X, 3X, 4X | No fit guide. Halara's plus source (pid 187337, `sizeGuideType 0`) returns `bodySizeGuide`, `inBodySizeGuideSort` and `cmBodySizeGuideSort` all empty | Author from scratch or omit. There is no upstream height/weight grid at plus sizes anywhere in Halara |
| FLARE | XS, S, M, L, XL | Entire garment table. The `full` column is Halara **bootcut Extra Petite** in inches with cm re-derived; the `78` column matches no Halara group at all | Pull the flare source (`pid 190546`, named by the verification pass — its `productSize` was never pulled) or measure. Until then, no flare inseam number is publishable |
| FLARE | XS, S, M, L, XL | EU ladder is one full step high: S `36 - 38`, M `40 - 42`, L `44 - 46`, XL `48` against Halara's `34-36`, `38-40`, `42-44`, `46`. XS `32 - 34` is correct | Replace with the Halara XS–XL EU ladder. This is a data fix, not a template fix |
| FLARE | XS, S, M, L, XL | JP, KR and FR ladders absent (4 ladders vs the pack's 7) | Pull from the flare source, or leave the ladders out — the country select offers only what `country_ladders` holds |
| FLARE | XS, S | Second metafield `custom.pdp_size_chart_body_measurements` asserts waist `24-26` / hips `34-36` / inseam `27` against the payload's `25.5-26.5` / `35-36` / `25`–`28` | Delete the metafield. It is never read (`json_metafield` wins) and exists only to be mistaken for truth |
| BOOTCUT | XS, S, M, L, XL | Everything in Block C. Its payload is byte-identical to FLARE's, which is a site-wide template on **182 of the 275** products carrying the metafield — including 29 dresses, a sports bra, tank tops, shorts and jeans. The real bootcut Regular garment is inseam **31in**, outseam 40 / 40.5 / 41 / 41.5 / 42 | Pull `productId 303582`, `productInseam=Regular` — those numbers are already captured at `audit/data/research/halara_sizechart.json → products.bootcut_ultrasculpt_slight_flare.byLengthGroup.Regular`. Then collapse `lengths` to one entry, because the Celeste bootcut sells a single length |
| BOOTCUT, FLARE | all | A two-length toggle is declared (`full` / `78`, 28in vs 25in) on products whose only options are Color × Size. The live published theme renders that switcher today | Collapse `lengths` to one entry with `option_value: null`. Assertion 3 enforces it |
| All four | all | `lengths[].height_band` is empty. Celeste holds no height band for any length. Halara's plus groups both report `5'3"-5'7"` / `160-170cm`; its bootcut groups span `4'9"-5'0"` through `6'3"-6'7"` — but those are bootcut length groups, not Celeste's 7/8 and Full | Decide per product, or leave null and hide the fit guide. The band is the join key for any future height→length recommender |
| All four | all | **No fit guide is publishable on any Celeste product.** Halara's bootcut matrix (pid 303582) names the length groups Extra Petite / Petite / Regular / Tall / Extra Tall — none of which Celeste sells — and its cells vary by row, so the rows cannot be collapsed into a length-free grid. Its Extra Tall row also recommends `XXS`, a size Celeste does not carry, and 5 of its 55 cells per unit are blank. Ultra Tall has no row at all despite being a selectable group | Author a Celeste matrix against Celeste's own 7/8 / Full axis (owner decision + measurement), or ship Block A hidden. Do **not** relabel Halara's length column to 7/8 / Full — the mapping does not exist and cannot be derived from a 31in-inseam bootcut |
| All four | all | No thigh, front rise, leg opening / hem width, or waistband height anywhere. `garment.columns` supports them; nothing populates them. Halara's `productSize` carries only inseam and outseam, so there is nothing upstream either | Physical measurement. This is the only route. It also means **no silhouette comparison** (straight vs flare vs bootcut) can be stated numerically today — the payloads contain no silhouette-distinguishing dimension at all |
| FLARE, BOOTCUT | all | Three fit models (Yoyo XS, Jing M, Mahi L) ship in `model_fit.models[]` from the shared 182-product template | Re-source per product or ship `fit_models: []`. Halara's plus `realPeopleTable` is empty, so there is nothing for the 1X–4X page either |

#### Reference capture — Halara's bootcut fit matrix, in inches

Recorded so the matrix shape can be implemented without re-reading Halara. **This is Halara's data for a 31-inch-inseam Regular bootcut (pid 303582) and must not be published under any Celeste product.** Rows are height bands × Halara length groups; columns are lbs.

| Height | Length | 99-110 | 110-121 | 121-132 | 132-143 | 143-154 | 154-165 | 165-176 | 176-187 | 187-198 | 198-209 | 209-220 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 4'9"–5'0" | Extra Petite | S | S | S | M | M/L | L | L/XL | XL | XL | – | – |
| 5'0"–5'3" | Petite | XS | S | S | M | M | M/L | L | XL | XL | XL | – |
| 5'3"–5'7" | Regular | XS | S | S | S/M | M | M/L | L | XL | XL | XL | – |
| 5'7"–5'11" | Tall | XS | S | S | S | M | M | L | L | L/XL | XL | – |
| 5'11"–6'3" | Extra Tall | XXS | XS | XS/S | S | S | M | M | L | L | L/XL | XL |

The cm mirror is exact: heights `145-153 / 153-160 / 160-170 / 170-180 / 180-190`, weights `45-50 … 95-100 kg`, same 55 cells, same 5 blanks. The matrix is invariant across all six `bodyInseam` / `productInseam` values — it is a standalone height-to-length recommender the shopper reads to pick a pill, not a table driven by the pill.

#### QA gates before this ships

1. Open the drawer on all four products at 1440×900 and 390×844 and assert **zero** empty cells that are not an intentional `—`. The old failure mode is a chart that looks complete with every measurement missing: size letters and US conversions still render off `row.size` and `row.country_sizes.US` even when every length lookup resolves to nil.
2. Select each sellable Length on STRAIGHT and PLUS and assert both the strip and Block C change. Blank the strip to a sentinel first — the current build's sentinel survives a length switch in both viewports on both products.
3. Assert the fit-guide block is absent (not empty) on all four.
4. Assert `localStorage` unit and country survive a reload and that length resets to the variant's value.
5. Assert no mobile horizontal scroll inside the drawer below 768px.
6. Run every request against `celestelamour.com` / `5k20rb-1r.myshopify.com` through `audit/harness.py` (site keys `pk`, `pk_live`) or `import celeste_qa_ua`, so the run carries the CelesteQAbot token. Stage on the dev theme `146164154419`; never publish.