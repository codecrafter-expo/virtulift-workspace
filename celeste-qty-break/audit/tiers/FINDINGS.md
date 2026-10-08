# Tiers audit: "Quantity: N" line + 6-Pack / 3-Pack / Singles row

TC `<product-pack-selector>` (tc1 / tc3 / tc6) vs Celeste `.clx-pk__qty` (us / sc, each tier switched in-page) at 390 (`m`) and 1440 (`d`), with a 375 (`m375`) spot-check. Read-only, measured 2026-10-06. Line numbers refer to `theme/snippets/clx-pack.liquid` (1448 lines).

(Saved by the lead from the agent's final reply; the agent's own write was blocked.)

## 1. Summary

**Counts:** P1 0, P2 2, P3 8, info 2.

Card geometry, borders, radius, gap, padding, every font size, the colours, the badge, hover and the selected border all match TC's authored CSS to the pixel.

**Five most visible differences:**
1. **The selected tier's sub-line isn't bold.** TC bolds both "3-Pack" and "Save $39"; Celeste bolds only the name (T-01, P2).
2. **"Quantity:" sits 16px below the size buttons.** TC uses its standard 20px between every block (T-02, P2).
3. **Cards are 4px narrower on phones:** 114 vs 118px at 390, and 109 vs 113px at 375. The cause is the theme's 16px gutter versus TC's 10px. The widget is flush with its column, so don't fix it here (T-03).
4. **No loading spinner on tap.** TC turns the tapped card selected, blanks its text and spins an 18px ring until the next pack loads (about 0.5-1s). Celeste switches instantly, which is correct (T-08).
5. **No entrance animation.** TC slides the block up 40px and fades it in on first scroll (0.6s, plus 500ms on desktop). Celeste is static (T-09; needs an owner decision).

"Save $X" uses TC's formula and is correct on both products (section 5). "N colors" is real on both products (section 5). The default tier is Singles on both, as on tc1.

**Harness caveat (now fixed in harness.py by the lead).** After the sweep, Celeste's capture popup left the page locked: `<body>` stayed `position:fixed`, `<html>` kept `clc-modal-open`, and `<main>` and every top-level section stayed `inert`.

## 2. Findings

| ID | vp | state | element | property | TC value | Celeste value | sev | fix |
|---|---|---|---|---|---|---|---|---|
| T-01 | both | any selected tier | selected card `small` ("Save $X" / "N colors") | font-weight | **700**, inherited from `label:has(input:checked){font-weight:700}`; TC's `label small` sets no weight | **400**, forced at line 418 | **P2** | F-01 |
| T-02 | both | all | last picker row, then "Quantity:" line | vertical gap | **20px** (`.liquid-pdp__ui > :not(:last-child){margin-bottom:var(--pdp-ui-gap)}`, gap token 20px) | **16px** (`.clx-pk` margin-top, line 378) | **P2** | F-02 |
| T-03 | m, m375 | all | tier card | width | 118px @390, 113px @375 (column 370/355, 10px gutters) | 114px / 109px (column 358/343, theme 16px gutters) | P3 | None in widget (flush with column, 0px off); theme gutter change |
| T-04 | both | all | "Quantity:" value `strong` | font-weight | 600 authored; renders with the 700 face because TC loads only Modernist 400/700 | 700 (line 403) | P3 | F-04, parity only |
| T-05 | both | all | tier text + Quantity line | text-rendering | `optimizeSpeed` computed (no kerning or ligatures) | `optimizeLegibility`, inherited from theme | P3 | F-05, optional |
| T-06 | both | all | text ink inside card | vertical position | @390: name ink 11.0–21.5px from card top, sub-line 26.0–36.5px | 9.5–20.5px and 25.0–35.5px, about 1–1.5px higher (about 1px @1440). Line boxes identical (+8 / +23px); caused by DM Sans metrics | P3 | F-06, optional, stand-in font only |
| T-07 | both | keyboard focus | focused tier | focus-visible | Nothing beyond selected border and outline (Tab lands on the checked radio) | 2px ink outline, 2px offset (line 417) | P3 | Keep (WCAG 2.4.7) |
| T-08 | both | tier tap | tapped card | loading state | Selected at once; text `color: transparent`; centred 18px three-quarter ring (2px, ink, `spin` .8s ease-in-out infinite) until the section swap. "Quantity:" keeps old value until then; URL updates via history (no reload) | Instant in-page switch | P3 | None (nothing to load) |
| T-09 | both | first scroll into view | whole tier block | entrance animation | `opacity:0; translateY(40px)` to `.is-visible{opacity:1; translateY(0)}`, `transition: opacity .6s, transform .6s`; desktop `data-animate-delay="500"`; off under reduced motion | Static (theme blocks above are static too) | P3 | Missing, owner decision (M-2) |
| T-10 | both | all | Singles `<label>` | `translate` attribute | `translate="no"` | absent (line 198) | P3 | F-10 |
| I-1 | both | page load | default tier | — | tc1 lands on Singles (tc3/tc6 land on their own pack) | Singles on us and sc (line 199 `checked`, line 887 `qty: 1`) | info | none |
| I-2 | both | all | picker directly above | block order | Size, Length, Quantity (2-button Length toggle above) | Length, Size, Quantity (size grid, 2–4 rows, above) | info | theme template, outside snippet |

## 3. Fixes (paste-ready; no JS changes needed)

**F-01 (T-01).** Line 418, current:
```css
  .clx-pk__tier small { font-size: 13px; color: var(--clx-sub); text-align: center; line-height: 15px; font-weight: 400; }
```
Replace with:
```css
  .clx-pk__tier small { font-size: 13px; color: var(--clx-sub); text-align: center; line-height: 15px; font-weight: inherit; }
```
TC's authored rule is `.liquid-pdp__pack-selector-buttons label small { font-size: 13px; color: rgb(98,98,98); text-align: center; }`. It sets no weight, so the sub-line inherits 400 unselected and 700 selected. Leave line 419 as it is: the 6-Pack sub-line stays #971B1B in both states, as on TC (tc6 measured red and bold while selected).

**F-02 (T-02).** Line 378, current:
```css
  .clx-pk { container: clxpk / inline-size; margin: 16px 0 0; color: var(--clx-ink); }
```
Replace with:
```css
  .clx-pk { container: clxpk / inline-size; margin: 20px 0 0; color: var(--clx-ink); }
```
The 20px comes from TC's authored CSS (`--pdp-ui-gap: 20px`). The measured 16px gap equals this margin exactly, because the size block has 0 margin-bottom and 0 padding-bottom.

**F-04 (T-04, optional).** Add after line 403:
```css
  .clx-pk__qty .clx-pk__label strong { font-weight: 600; } /* TC authored; renders as 700 with the 400;700 load on line 351, as TC's does */
```

**F-05 (T-05, optional).** Add after line 406:
```css
  .clx-pk__qty { text-rendering: optimizeSpeed; }
```

**F-06 (T-06, optional, only while DM Sans stands in).** Line 409: `padding: 7px 5px;` -> `padding: 8px 5px 6px;` (card stays 46px tall).

**F-10 (T-10).** Line 198: add `translate="no"` to the Singles `<label>`.

## 4. Missing components

**M-1: tier loading spinner. Documented only; don't build it.** TC markup inside each tier label:
```html
<div class="loading__spinner hidden" aria-hidden="true">
  <svg class="spinner" viewBox="0 0 66 66"><circle stroke-width="6" cx="33" cy="33" r="30" fill="none" class="path"></circle></svg>
</div>
```
Authored CSS:
```css
.liquid-pdp__pack-selector-buttons label.loading { color: transparent !important; position: relative; }
.liquid-pdp__pack-selector-buttons label.loading > small, .liquid-pdp__pack-selector-buttons label.loading .liquid-pdp__pack-selector-buttons__saving-amount { color: transparent !important; }
.liquid-pdp__pack-selector-buttons label.loading > .loading__spinner { position: absolute; display: flex; color: rgb(12,10,9); width: 18px; height: 18px; }
.spinner { display: inline-block; position: absolute; width: 18px; height: 18px; border: 2px solid; border-color: transparent currentcolor currentcolor; border-radius: 50%; animation: .8s ease-in-out infinite spin; }
```
`ProductPackSelector` listens for `change`, adds `.loading`, un-hides the spinner and publishes `onPackSizeChange`; `product-info` fetches `/products/<pack>?section_id=<pdp section>`, swaps the PDP and updates the URL with the history API. Celeste's switch is synchronous, so a spinner would only add latency.

**M-2: entrance animation. Needs an owner decision; TC applies it to every buy-box block, so it would need to be page-wide.**
```css
@media (prefers-reduced-motion: no-preference) {
  .clx-pk__block.clx-pk-anim { opacity: 0; transform: translateY(40px); transition: opacity .6s, transform .6s; }
  .clx-pk__block.clx-pk-anim.is-visible { opacity: 1; transform: translateY(0); }
}
```
```js
(function () {
  if (typeof IntersectionObserver === 'undefined' || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var delay = matchMedia('(min-width: 769px)').matches ? 500 : 0;
  var io = new IntersectionObserver(function (es) { es.forEach(function (en) { if (!en.isIntersecting) return; io.unobserve(en.target);
    setTimeout(function () { en.target.classList.add('is-visible'); }, delay); }); });
  $$('.clx-pk__block').forEach(function (b) { b.classList.add('clx-pk-anim'); io.observe(b); });
}());
```

**M-3: not rendered on these pages, so nothing to build:** `.liquid-pdp__shop-singles-btn` "Shop Single" link and `.liquid-pdp__shop-singles-label--bundle` (bg #F4EFE8, text #2E2520).

## 5. "Save $X" and "N colors"

TC: the single is $39.99 and its compare-at is also $39.99, so pack compare-at = N × single.

| tier | price | compare-at | after 20% FALLSALE (cents floored) | difference | shown |
|---|---|---|---|---|---|
| 6-Pack | $159.99 | $239.94 | $128.00 | $111.94 | Save $111 |
| 3-Pack | $99.99 | $119.97 | $80.00 | $39.97 | Save $39 |

The code is included (without it: $79 / $19), it is floored to whole dollars, and it is shown before the code is applied. Same on tc1, tc3 and tc6.

Celeste (`renderPrice`, lines 1039–1044) computes the same formula; every value matches PACK-README §2b:

| product | tier | N × unit | pack | after code | difference | shown |
|---|---|---|---|---|---|---|
| UltraSculpt | 3 | $149.70 | $99.80 | $79.84 | $69.86 | Save $69 ✓ |
| UltraSculpt | 6 | $299.40 | $159.99 | $128.00 | $171.40 | Save $171 ✓ |
| Scrunch | 3 | $119.85 | $79.90 | $63.92 | $55.93 | Save $55 ✓ |
| Scrunch | 6 | $239.70 | $159.80 | $127.84 | $111.86 | Save $111 ✓ |

Celeste bases the saving on N × the current price, not the singles' compare-at ($54.95 / $44.95) - the honest reading. Keep it.

"N colors": TC 28 = 28 colour radios. UltraSculpt 29 (all 29 have stock somewhere across all 270 variants; `/products/<handle>.js` caps at 250 variants, don't use it for this). Sculpt Scrunch 22, all in stock.

## 6. Accessibility (markup only)

Same structure on both: `div role="radiogroup" aria-label="Quantity:"` with native radios inside `<label for>`. Accessible name includes the badge. Arrow keys follow native radio behaviour (TC: loading + section swap; Celeste: in-page switch). Selected card has `pointer-events: none` on both. Neither announces the Quantity value change.

## 7. Verified identical (don't touch)

Cards 46px tall, min-height 40, padding 7px 5px, 1px #DBDBDB, radius 5, white, no shadow, flex 1 1 0%, 8px gap. Selected: 1px ink border + 1px ink outline, 700, pointer-events none. Hover border ink under (hover:hover). Sizes 16/13 above 399px, 15/12 at and below; line-height 15px. Colours: name #0C0A09, sub rgb(98,98,98), 6-Pack sub #971B1B both states. Badge 9px/700/uppercase, padding 3px 5px, 1px white border, 100px radius, #45851E, 9px above the card edge, centred. "Quantity:" 14px/400/#595959/19.6px/.42px tracking; value ink; "Single" for Singles. 16px Quantity line → tiers; 20px tiers → Colors heading; order 6/3/Singles; edges flush at 390/375/1440.

## 8. Images and data

Composites in `audit/tiers/` (`sbs_t1_m.png`, `sbs_t3_m.png`, `sbs_t6_m.png`, `sbs_t*_d.png`, `sbs_t3_m375.png`, `sbs_context_*`, `sbs_selected_zoom_m.png`, `sbs_interaction_d.png`, `sbs_loading_m.png`). Raw shots in `audit/shots/tiers/`; data in `audit/data/tiers/` (incl. TC's authored rules and the `ProductPackSelector` source); scripts in `audit/tiers/scripts/`.
