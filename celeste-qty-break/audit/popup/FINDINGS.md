# Area: popup — "Your Bundle" builder + customize popup (design)

TC `<t-custom-pack>` (`.t-custom-pack__inner`, `.t-custom-pack__fs-overlay`) vs Celeste `.clx-pk__bundle` + `.clx-pk-sheet`.
Measured 2026-10-06 in the agent's own headless Chromium (`audit/harness.py`), live DOM + TC's authored CSS read through the
browser's CSSOM. Pages: `tc3`, `tc6` vs `us`, `sc` (3-Pack and 6-Pack switched in-page) at `m` 390, `m375` 375, `d` 1440.
Line numbers refer to `theme/snippets/clx-pack.liquid` as it was during the audit (85,051 bytes, md5 `cd30ff7b826cf084afa0a757391eb8b9`).

(Saved by the lead from the agent's final reply; the agent's own write was blocked.)

## 1. Summary

**22 findings: P1 = 1, P2 = 8, P3 = 13.** The authored CSS was copied closely, and most of the popup's skeleton matches
TC to the pixel (see §6). The differences sit in the gallery, the footer button, two copy details and the desktop grid.

1. **Desktop gallery has no arrows (P1).** TC puts prev/next arrow buttons on the photo strip. Celeste has none and hides
   the scrollbar, so a shopper with a plain mouse cannot reach photos 3–8. Celeste also shows a progress bar under the photos
   on desktop, which TC hides above 500px.
2. **The popup button is wrong-cased and shorter.** "Select a size" / "Add to Bundle" vs TC's "Select A Size" /
   "Add To Bundle"; 51px tall instead of 56px. The reset on line 388 out-ranks the button's own `text-transform`.
3. **Copy and preselection in the add popup.** With no size picked TC says **"Size: Choose a size."**; Celeste shows a bare
   "Size:". On the first add TC preselects no colour and shows the pack's own photos; Celeste preselects the page colour.
4. **The desktop 6-Pack bundle is nearly three times taller.** TC: one row of six 91px slots (171px). Celeste: two rows of
   three 144px slots (457px), pushing the price row and Add To Cart about 286px lower.
5. **Gallery geometry and option spacing.** TC's photos are a 2.25-up swiper that scales with the screen (171×214 at 390,
   228×286 on desktop, 4px/8px gaps). Celeste's are fixed at 206px/280px tall with 2px gaps. Each option label sits 8px from
   its buttons; TC uses 16px.

## 2. Findings

| ID | vp | state | element | property | TC value | Celeste value | sev | fix |
|---|---|---|---|---|---|---|---|---|
| F01 | both | every popup state | footer CTA `.clx-pk-sheet__confirm` | text-transform | `capitalize` → "Select A Size", "Add To Bundle", "Update" | computed `none` → "Select a size", "Add to Bundle" (L388 `(0,1,1)` beats L711 `(0,1,0)`) | P2 | §3 F01 |
| F02 | both | every popup state | footer CTA | height / line-height | 56px (16 + **24px** + 16); footer 86px | 51.2px (line-height `1.2`, L711); footer 81.2px | P2 | §3 F02 |
| F03 | both | add, no size | Size value `<strong>` | copy | "Size: **Choose a size.**" (14px, 600, #0c0a09) | "Size:" + empty strong (L1221) | P2 | §3 F03 |
| F04 | both | every popup state | Size (and Length) label → buttons | gap | 16px (`variant-selects{gap:var(--pdp-variant-selector-gap)}`) | 8px (`.clx-pk-sheet__opt-head` margin-bottom, L694) | P2 | §3 F04 |
| F05 | both | every popup state | "Size Guide" link | box | `line-height:1; position:relative; top:1px; white-space:nowrap` → 14px tall | no line-height → 23.1px tall; option header 23.1px vs 19.6px (L697) | P3 | §3 F05 |
| F06 | both | every popup state | "Size:", "Color:", "Length:" labels | letter-spacing | `.03em` (0.42px) | `normal` (L695) | P3 | §3 F06 |
| F07 | both | builder + popup | "Your Bundle", label `<strong>`s | font-weight | 600 (renders with the 700 face) | 700 | P3 | none needed |
| F08 | m, m375, d | every popup state | gallery slides | size / gap | swiper, 2.25 per view, 4:5: **171.1×213.9** @390, 164.4×205.5 @375, **228.4×285.5** @1440; gap **4px** (≤767) / **8px** (≥768) | fixed height: **164.8×206** at every phone width, **224×280** desktop; gap **2px** (L684–690) | P2 | §3 F08 |
| F09 | all | every popup state | gallery progress bar | placement / colour / logic / visibility | overlaid on the images' bottom 4px; track `#dbdbdb`, fill `#000`; fill = (index+1)/N; **hidden ≥500px** | separate 4px row under the strip; track `rgba(12,10,9,.12)`, fill ink; fill = visible fraction; **shown on desktop** (L691–692, L1200–1205) | P2 | §3 F09 |
| F10 | d | every popup state | gallery prev/next arrows | presence | 20×60 arrow pills, 8px from each edge, vertically centred; hidden ≤500px | **none**; scrollbar hidden too, so photos 3–8 are unreachable with a plain mouse wheel | **P1** | §3 F10, §4 |
| F11 | d | popup | gallery image hover | zoom | `.zoomable-container.zoomed .zoomable-img{transform:scale(3)}` follows the pointer (≥768) | none | P3 | §4 (owner decision) |
| F12 | all | popup (loading) | image placeholder | colour / skeleton | container `#dbdbdb` + `.skeleton-image` shimmer (`#e0e0e0→#f5f5f5`, 1.5s, radius 5px) | flat `#dfdddb` (L689) | P3 | §3 F12 |
| F13 | m, d | first add-mode open | colour preselection + gallery | behaviour (visual) | no colour selected, no ring; gallery shows the **pack product's** photos | PDP colour preselected (ring, "Color: Black"), that colour's photos (L1235) | P3 | §3 F13 (owner decision) |
| F14 | both | every popup state | close-button X | stroke | 24-unit icon, stroke 2 → **1.17px** at 14px, butt caps, X spans 67% | 14-unit icon, stroke **1.6px**, round caps, spans 71% (L291) | P3 | §3 F14 |
| F15 | both | builder (all) | "tap/click to customize" arrow | glyph | 18-unit box: quarter-curve `M2 3 Q14 3 14 14` + chevron pointing **down**, stroke 1.5 | 24-unit arch + chevron reading as "↷", stroke 1.6 (L221) | P2 | §3 F15 |
| F16 | both | bundle appears | `.t-custom-pack__inner.anim-slide-up` | entrance | opacity 0→1 + `translateY(40px)`→0, `.6s ease` (none under reduced motion) | appears instantly | P3 | §3 F16 |
| F17 | both | filled slot | `.clx-pk__slot-text` | padding | `0 0 4px` (6px bottom ≤767) | `0 2px 4px` (L561) | P3 | §3 F17 |
| F18 | both | filled slot | `.clx-pk__slot-img` | framing | `object-position:50% 50%`, garment centred | `50% 40%` on model photos (L552) | P3 | §3 F18 (photography) |
| F19 | d | hover, filled slot | edit icon in the white 30% circle | glyph | solid filled pencil | outline pencil (`PENCIL`, L908 → L1001) | P3 | §3 F19 |
| F20 | d | builder, 3- and 6-Pack | `.clx-pk__slots` | columns / structure | 588px column, ≥581px rules: 3-Pack = **5 cols × 111px** (3 filled, 2 blank), 6-Pack = **1 row × 6 × 91px**; bundle 196 / **171px** | 449px column, ≤580px rule: **3 cols × 144px**; 6-Pack = 2 rows; bundle 237.5 / **457px**; price row 286px lower | P2 | §3 F20 (owner decision) |
| F21 | tablet | builder | slot grid | container rule | `@media(min-width:768px){@container(520px–580px){6 cols}}` | missing (L538–540) | P3 | §3 F21 |
| F22 | m, d | 6-Pack, Customize | pre-filled colours | data | Top Seller 6-Pack = 6 distinct colours (Black, Navy, Carbon, Military Green, Heather Gray, White) | 3-colour preset cycled twice (`cycle(p.colours, S.qty)`, L1148) | P3 | §3 F22 |

## 3. Fixes (paste-ready)

**F01 — CTA case.** Line 388 resets theme button styles with `(0,1,1)` specificity. Add after L715:
```css
.clx-pk-sheet .clx-pk-sheet__confirm { text-transform: capitalize; }
```
Keep L388. The same trap removes `text-transform: capitalize` from `.clx-pk__atc` (L647): fix with
`.clx-pk .clx-pk__atc { text-transform: capitalize; }`.

**F02 — CTA height.** L711: `line-height: 1.2;` → `line-height: 24px;` (56px button, 86px footer).

**F03 — Size placeholder.** L1221: `$o('[data-pk-size-display]').textContent = sh.size || 'Choose a size.';`
Keep the live value once a size is picked (TC never updates it — a TC bug, §5).

**F04 — Label-to-buttons gap.** L694 `.clx-pk-sheet__opt-head` `margin-bottom: 8px` → `16px` (covers Length too).

**F05 — Size Guide link.** L697: add `position: relative; top: 1px; line-height: 1; white-space: nowrap;` (TC's `.liquid-pdp__size-chart-button`).

**F06 — Label tracking.** L695: add `letter-spacing: .03em;`.

**F08 + F12 — Gallery geometry.** Replace L684–690 (TC swiper: slidesPerView 2.25, spaceBetween 4 / 8):
```css
.clx-pk-sheet__strip {
  display: flex; gap: 4px; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none;
  background: #fff;
}
.clx-pk-sheet__strip::-webkit-scrollbar { display: none; }
.clx-pk-sheet__strip img {
  flex: none; width: calc((100% - 5px) / 2.25); height: auto; aspect-ratio: 4 / 5;
  object-fit: cover; scroll-snap-align: start; background: #dbdbdb;
}
@media (min-width: 768px) {
  .clx-pk-sheet__strip { gap: 8px; }
  .clx-pk-sheet__strip img { width: calc((100% - 10px) / 2.25); border-radius: 8px; }
}
```
Check: 390 → 171.1×213.9; 375 → 164.4×205.5; 524px desktop body → 228.4×285.5. Optional skeleton (F12): shimmer
`linear-gradient(90deg,#e0e0e0 25%,#f5f5f5,#e0e0e0 75%)`, `background-size:200% 100%`, `animation: shimmer 1.5s infinite linear`.

**F09 — Progress bar.** Replace L691–692:
```css
.clx-pk-sheet__progress { position: absolute; left: 0; right: 0; bottom: 0; z-index: 1; height: 4px; background: #dbdbdb; pointer-events: none; }
.clx-pk-sheet__progress pk-t { display: block; height: 100%; width: 0; background: #000; transition: width .3s; }
@media (min-width: 500px) { .clx-pk-sheet__progress { display: none; } }
```
Replace `progress()` (L1200–1205) with Swiper's progress-bar logic, fill = (index+1)/N:
```js
var progress = function () {
  var strip = $o('[data-pk-strip]'), bar = $o('[data-pk-progress]'), im = strip.children, n = im.length;
  if (!n) { bar.style.width = '0'; return; }
  var step = n > 1 ? (im[1].offsetLeft - im[0].offsetLeft) : strip.clientWidth;
  var i = Math.min(n - 1, Math.round(strip.scrollLeft / Math.max(step, 1)));
  bar.style.width = ((i + 1) / n * 100) + '%';
};
```

**F10 — Desktop arrows** (TC's `.liquid-pdp__gallery-arrows` / `.js-swiper-button-*`). After L292:
```html
<div class="clx-pk-sheet__arrows">
  <button type="button" class="clx-pk-sheet__arrow" data-pk-arrow="-1" aria-label="Previous image"><svg viewBox="0 0 8 14" aria-hidden="true"><path d="M7 1L1 7l6 6"/></svg></button>
  <button type="button" class="clx-pk-sheet__arrow" data-pk-arrow="1" aria-label="Next image"><svg viewBox="0 0 8 14" aria-hidden="true"><path d="M1 1l6 6-6 6"/></svg></button>
</div>
```
```css
.clx-pk-sheet__arrows { position: absolute; top: 0; bottom: 0; left: 0; right: 0; margin: auto; height: 60px; display: flex; justify-content: space-between; padding: 0 8px; pointer-events: none; z-index: 2; }
.clx-pk-sheet__arrow { pointer-events: auto; width: 20px; height: 100%; padding: 1px 6px; display: flex; align-items: center; justify-content: center; border: 1px solid #dbdbdb; border-radius: 6px; background: rgba(255,255,255,.6); color: #000; cursor: pointer; }
.clx-pk-sheet__arrow svg { width: 6px; height: 11px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
@media (max-width: 500px) { .clx-pk-sheet__arrows { display: none; } }
```
JS in the `OV` click handler after L1269 (TC's swiper loops, arrows never dim, wrap at either end):
```js
var arw = t.closest('[data-pk-arrow]');
if (arw) {
  var st = $o('[data-pk-strip]'), im = st.children, max = st.scrollWidth - st.clientWidth;
  var step = im.length > 1 ? im[1].offsetLeft - im[0].offsetLeft : st.clientWidth;
  var to = st.scrollLeft + step * parseInt(arw.getAttribute('data-pk-arrow'), 10);
  st.scrollTo({ left: to > max + 1 ? 0 : (to < -1 ? max : to), behavior: 'smooth' });
  return;
}
```

**F13 — First add, no preselected colour (owner decision).** To match TC: L1235 `(sh.colour || mainColour())` → `(sh.colour || null)`;
in `renderGallery()` show `CFG.fallbackImage` when there is no colour; the CTA stays "Select A Size" until colour + size are chosen.

**F14 — Close icon.** L291 svg → `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 4l16 16M20 4L4 20"/></svg>`

**F15 — CTA arrow.** L221 `.clx-pk__cta-arrow` svg →
`<svg viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3Q14 3 14 14"/><path d="M11 11l3 3.5 3-3.5"/></svg>` (rotation on L531 stays).

**F16 — Bundle entrance.** After L518:
```css
@keyframes clx-slide-up { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }
.clx-pk__bundle:not([hidden]) .clx-pk__bundle-inner { animation: clx-slide-up .6s ease both; }
@media (prefers-reduced-motion: reduce) { .clx-pk__bundle-inner { animation: none; } }
```

**F17 — Slot text padding.** L561 `padding: 0 2px 4px;` → `padding: 0 0 4px;`.

**F18 — Slot framing.** When garment-only slot images exist, L552 `object-position: 50% 40%` → `50% 50%`.

**F19 — Hover pencil.** Add `PENCIL_SOLID` (Material "edit", Apache-2.0) next to `PENCIL` (L908) and use it in L1001:
```js
var PENCIL_SOLID = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg>';
```

**F20 — Desktop grid (owner decision).** After L540:
```css
@media screen and (min-width: 768px) {
  .clx-pk__slots { grid-template-columns: repeat(6, 1fr); --colw: calc((100cqw - 40px) / 6); }
  .clx-pk__slots[data-count="3"] { grid-template-columns: repeat(5, 1fr); --colw: calc((100cqw - 32px) / 5); }
}
```
In a 449px column: 68px slots for the 6-Pack (bundle ≈146px vs TC's 171) and 83px for the 3-Pack. Long names such as
"Deep Woodland Green" wrap to 2–3 lines at 12px. If adopted, F21 is unnecessary.

**F21 — Missing container rule.** After L540:
`@media screen and (min-width: 768px) { @container clxslots (min-width: 520px) and (max-width: 580px) { .clx-pk__slots { grid-template-columns: repeat(6, 1fr); --colw: calc((100cqw - 40px) / 6); } } }`

**F22 — 6-Pack pre-fill.** `customizePreset()` (L1148) cycles a 3-colour preset to 6; TC's 6-Pack tiles carry 6 distinct
colours. Give 6-Pack presets 6 colours, or top up from the colour order:
`p.colours.concat(COLOURS.map(c => c.name).filter(n => p.colours.indexOf(n) < 0)).slice(0, S.qty)`.

## 4. Missing components

**TC has, Celeste lacks**
- **Gallery arrows** (desktop, F10): `.liquid-pdp__gallery-arrows` absolute, `height:60px; width:100%; display:flex;
  justify-content:space-between; padding:0 8px`, `display:none` ≤500px. Buttons 20×60, `padding:1px 6px`,
  `border:1px solid #dbdbdb`, `border-radius:6px`, `background:#fff9`. Swiper chevron 12px/700/#000. Loop mode.
- **Hover-zoom** (≥768, F11): `.zoomable-container{overflow:hidden}`, `.zoomable-img{transform-origin:var(--zoom-pos-x,50%) var(--zoom-pos-y,50%); transition:transform .1s ease-out}`, `.zoomed .zoomable-img{transform:scale(3)}` + pointer-tracking JS. Owner decision.
- **Loading skeleton** (F12), **bundle entrance** (F16), **"Choose a size." placeholder** (F03), **pack photos** on a first add with no colour (F13).
- **Shirt-silhouette fallback** `.t-custom-pack__slot-shirt` (only when a colour has no image). Celeste's 4:5 swatch fallback is fine.
- *Not missing:* TC's slot remove button is commented out in TC's own markup; neither site renders it.

**Celeste has, TC lacks:** the Length row (deliberate); a progress bar on desktop / outside the images (F09); a colour
preselected on first add (F13); a live Size value (better than TC; keep); `overscroll-behavior: contain`; the "size · length" slot line.

## 5. Deliberately not matched (TC bugs or intended differences)

- **"Color::"** — a double-colon typo in TC's popup heading. Keep "Color:".
- **TC's popup Size value never updates** ("Choose a size." with M selected). Keep Celeste's live value; add only the placeholder (F03).
- **Overlay z-index** TC 1000 vs Celeste 2147483000 — intended, no visible effect.

## 6. Verified identical (do not touch)

Backdrop `rgba(0,0,0,.6)`, no blur; backdrop `background-color 280ms ease`; sheet `transform 340ms cubic-bezier(.32,0,.2,1)`
(+ `opacity 240ms` ≥768). Mobile sheet radius `22px 22px 0 0`, `max-height:100vh`; desktop modal 560px, `max-height:95vh`,
radius 16px, shadow `0 24px 60px rgba(0,0,0,.35)`. Body padding `0 12px 12px` ≤767 / `14px 18px 12px` ≥768; footer
`12px 18px calc(18px + env(safe-area-inset-bottom))`; no internal scrolling needed at 375/390/1440. Close 36×36 at 12/12.
CTA colours, 16px/700, radius 5, padding 16px 12px, .5 opacity disabled, #323232 hover. Size chips min-height 40, padding 6,
1px #dbdbdb, radius 5, 14px/400; selected ink/white/700; off .5 + line-through. Swatches 28/32px, ring 2px #b54708, off .4 +
bar; "More" pill. Builder header 14px/1/#474747; count 14px; margin-bottom 10px; CTA copy switch at 767px; bounce `.5s
ease-in-out 1.5s ×2`; shake 300ms. Slots 3 cols, 8px gap, 4:5, 2px dashed #dbdbdb on #f9f9f9, radius 5; "+" 2rem #dbdbdb;
filled solid on #dfdddb with masked edges; slot text 14px (≤767) / 12px, 700, #000. Hover overlay rgba(0,0,0,.45) with white
30% circle (desktop, hover:hover). Tiles → bundle 20px; bundle → price row 12px. Page scroll lock works on both and restores on close.

## 7. Images (`audit/popup/`, TC left, Celeste right, same scale)

`sbs_popup_{add_nosize,add_picked,edit,add_sized,edit_6pack}_{m,m375,d}.png`, `sbs_sheet_{add_nosize,add_picked,edit}_{m,m375,d}.png`,
`sbs_builder_{empty,filled}_{3pack,6pack}_{m,m375,d}.png`, `sbs_hover_filled{,_6pack}_d.png`, `sbs_popup_add_picked_scrunch_m.png`,
`sbs_builder_filled_scrunch_m.png`. Raw shots in `audit/shots/popup/`.

## 8. Method, data, caveats

Scripts `audit/popup/p10_measure.py <site> <vp> [tiers]`, `run_matrix.py`, `build_sbs.py`, `summarise.py`. Data in
`audit/data/popup/` (`m_<site>_<vp>.json`, `tc_cssom_popup_rules.txt`, `tc_css_custom_pack.txt`, `tc3_m_overlay_add_nosize.html`).
`/cart/add*` and `/checkout` aborted at the network layer; popup never confirmed; 22 page loads. Every Celeste dataset was
re-run with the scroll-lock fix (30/30 real clicks hit the slot). Note for behaviour: Celeste's IntersectionObserver re-bounces
the CTA every time it re-enters the viewport (L1390–1399); TC bounces "the first time it is seen".
