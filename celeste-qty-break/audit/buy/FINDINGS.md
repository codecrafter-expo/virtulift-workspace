# Buy area: True Classic vs Celeste `clx-pack`

(Saved by the lead from the agent's final reply; the agent's own write was blocked.)

**Scope.** Everything below the colour/tiles block to the end of TC's buy box: the price row; the FALLSALE code row
(unapplied, loading, applied); the delivery row; the Singles quantity select; the main button in every state; Insiders
Club and whatever follows the buy box; the sticky add-to-cart bar.

**Method.** 2026-10-06, read-only, own headless Chromium through `audit/harness.py`; 28 page loads (TC 17, Celeste 11).
TC `tc1`/`tc3`/`tc6` at 390 and 1440 (+ `tc3` at 375): no size, size M, Custom Pack 0/N, Apply Code loading/applied.
Celeste `us`/`sc` in Singles/3/6 at 390 and 1440 (+ `us` at 375): no size, size M, Custom 0/3 and 0/6, Apply Code in
custom-3, preset-3, 6-Pack and Singles, Singles at qty 2/3/6. Apply Code clicked only in throwaway contexts; hover/active/
focus CDP-forced; nothing added to any cart; sticky bar never tapped; no Shopify writes. Capture-popup leftovers cleared
before every Celeste measurement; sticky checks re-captured and confirmed with the fixed `H.sweep()`.

**Data:** `audit/data/buy/*.json`. **Shots:** `audit/shots/buy/`. **Composites:** `audit/buy/sbs_*.png`.

---

## 1. Summary

| P1 | P2 | P3 | Missing (owner decision) |
|---|---|---|---|
| 4 | 6 | 7 | 4 |

1. **No-size button.** Celeste's main button is solid black and clickable with no size; TC's is greyed (50%) and inert.
   Celeste reads "Select **a** Size", TC "Select **A** Size".
2. **Sticky bar on phones.** TC: plain white bar with one full-width black **Add To Cart**. Celeste: the theme's floating
   dark pill (thumbnail, price, green **+ ADD TO BAG**) showing the *single* price ($49.90 / $39.95) while a pack is selected.
3. **Free-shipping text.** Below the threshold Celeste prints "Add $25.10 for Free Shipping"; TC shows nothing there (badge
   only appears as "✓ Ships Free" once the order qualifies). At 390 the extra text pushes "Arrives 10/13 - 10/19" onto 2 lines.
4. **Singles quantity.** Choosing 3 makes Celeste show **$149.70** ("$119.76" with the code) while the cart charges
   $99.80 / $79.84 (Buy 2 Get 1). TC never multiplies: the row stays at the unit price at any quantity.
5. **Price-row details.** Total ($99.80) **bold** on Celeste, regular on TC; Singles price on the **right** vs TC's **left**;
   at 390 the code row wraps to two lines (TC fits one, but wraps the same way at 375); an **88px empty band** under the
   button where TC puts its next module 12px below.

**Already matches TC:** price row geometry ($/legging 23px/700 #45851e; /legging 17px/400 #667085; struck 17px/400
#667085; top row 39.2px, 6px padding, 1px #dbdbdb divider; per-item baseline 2.8px below the total's). Code row tokens
(code price 20px/700 #971b1b; offer 14px/700, 15px at a ≥420px container; button 140×32, radius 5, #c65e30, white
14px/700; hover/active change nothing on either site). Loading (opacity .5, 16px .8s spinner). Applied row (36px,
transparent, price + "Getting 20% OFF with FALLSALE", 22px #45851e tick). Block rhythm 12/12/12px. Main button enabled
44px, radius 5, #0c0a09, 16px/700, lh 24px; hover #323232; "Choose … Sizes" disabled at .5. Quantity select 50×44,
padding 9px 8px, 1px #dbdbdb, radius 5, 16px, 10px gap. Desktop: neither site has a sticky bar.

---

## 2. Findings

| ID | vp | state | element | property | TC value | Celeste value | sev | fix |
|---|---|---|---|---|---|---|---|---|
| B-01 | both | no size (Singles/3/6) | main button | state | `disabled`, opacity .5, pointer-events none; grey | enabled, opacity 1, black, clickable (falls through to the theme's size gate) | **P1** | F-01 |
| B-02 | both | Singles, qty 2-15 | price row, code row, ship badge | follows qty? | No: `$39.99` / "$32" at qty 1, 2, 3 | Multiplies by qty, ignores BXGY / 6-Pack Bundle. us ×3: $149.70, "$119.76" (cart $99.80 / $79.84). us ×6: $299.40, "$239.52" (cart $159.99 / $128.00). sc ×3: $119.85, "$95.88" (cart $79.90 / $63.92) | **P1** | F-02 |
| B-03 | m (<1024) | pack or custom selected, scrolled past | sticky bar | price shown | no price on the bar | "$49.90" (us) / "$39.95" (sc) while the pack is $99.80 / $159.99 / $79.90 / $159.80 | **P1** | F-03 |
| B-04 | m P1, d P2 | below threshold (Singles; sc 3-Pack after FALLSALE) | delivery row, right | copy / visibility | badge kept but `opacity:0` (`expected-shipping__ships-free--hidden`); 1 line, 26px | "Add $25.10 / $35.05 / $11.08 for Free Shipping", 14px/700; at 390 the date wraps, row 39.2px | **P1** | F-04 |
| B-05 | both | every state | total ($99.80) | font-weight | **400** (`.pdp-product-price-wrapper--manual-discount-active .pdp-product-price-inner{font-weight:400}`, present from first paint) | **700** (drops to 400 only after Apply, `.is-code-on`) | P2 | F-05 |
| B-06 | both | no size | main button label | case | "Select A Size" (`text-transform:capitalize`) | "Select a Size" (L388 `(0,1,1)` beats L647 `(0,1,0)`) | P2 | F-01 |
| B-07 | both | Singles | price + struck price | horizontal position | left (top row `space-between`, `/shirt` hidden) | right (`margin-left:auto`, L582) | P2 | F-05 |
| B-08 | m 390 | every tier, code unapplied | code row | wrap / height | one line: 36px row, button 140×32 (at 375 TC wraps too: 49.6 / 45.6) | offer wraps "20% OFF with / FALLSALE"; row 49.6px, button 140×45.6 | P2 | F-08 (optional) |
| B-09 | m | all | below the main button | gap to the next block | 12px to Insiders Club, then 20px to Style It With | 88px blank: 12 widget + 14 theme block margin + 16 hidden Add-to-Bag padding + 46 cross-sell `margin-top` | P2 | F-09 |
| B-10 | m / tablet | scrolled past the buy box | sticky bar | design | fixed bar bottom 0, 390×65, white, border-top 1px #dbdbdb, padding 8px 10px; button 370×48, #0b0b0b, radius 5, 16px/700 "Add To Cart"; .5s fade; hidden ≥768 | floating pill 366×46, inset 12px, bottom 10px, radius 6, #121212 + shadow; 34×40 thumb + price white 14px/800; button #244317 Figtree 15px/800 uppercase "+ ADD TO BAG"; hidden only ≥1024 | P2 | F-03 |
| B-11 | both | all | delivery row | height, lh, icon | 26px row (26×26 icon box); text lh 21px; truck with 3 trailing speed lines, ~1px round stroke | 23.1px (26×18 icon); lh 19.6px; plain box truck, 1.4px stroke | P3 | F-11 |
| B-12 | both | all | "Arrives" → date | gap | space + `margin-right:2px` = 5.3px | space only = 3.8px | P3 | F-11 |
| B-13 | both | at/above threshold | Ships Free tick | glyph | filled tick 12×8.7 (viewBox 11×8) | stroked tick 12×12 | P3 | F-04 |
| B-14 | both | Singles | struck price | basis | none (TC singles have no compare-at; pack "was" = N× the single's shown price) | strikes compare-at ($54.95 / $44.95) while packs strike N× the *sale* price — two bases | P3 | F-14 (owner) |
| B-15 | both | Apply loading | spinner / button | margin, aria | `margin-inline-start:.2rem`; `aria-busy="true"` | margin 0; no `aria-busy` | P3 | F-15 |
| B-16 | both | Apply click | behaviour | clipboard | copies "FALLSALE" (`navigator.clipboard.writeText`) | no copy | P3 | F-15 |
| B-17 | both | code applied | applied button | disabled | `disabled`, opacity forced to 1 | enabled + `aria-disabled="true"` | P3 | F-15 |

**Kept on purpose:** Celeste's 2px #1a73e8 focus ring on the main button (TC removes all outlines); Celeste's failed-Apply
message (TC shows nothing); "$79.84" vs "$80" is TC's own formula (4c).

---

## 3. Fixes (paste-ready; line numbers = md5 `cd30ff7b…`)

Preview: F-01–F-05, F-08, F-09, F-11 injected into a throwaway headless page — Singles no size: code row 36px one line,
delivery 26px one line, grey "Select A Size", band 26px; 3-Pack: code row 36px, total 400; sticky 390×65 with a 370×48
black "Add To Cart" (TC: 390×65 / 370×48). See `sbs_fixpreview-single_m.png`, `sbs_fixpreview-sticky_m.png`.

### F-01: disabled "Select A Size" (B-01, B-06)
L1069 → `else if (!mainSize() && S.mode !== 'bundle') { label = 'Select A Size'; disabled = true; }   /* TC: disabled, opacity .5 */`
Root cause: raise L644 to `.clx-pk .clx-pk__atc {` (L388 `.clx-pk button{text-transform:none}` outranked it). L649-650
`:hover`/`:disabled` still win. L711 (`.clx-pk-sheet__confirm`) loses capitalize the same way (popup area).

### F-02: Singles price row ignores the quantity select, as TC's does (B-02)
L1018 → `if (q === 1) total = unit;   /* TC: the quantity select feeds the form only */`
L1031-1032 → `if (t.cmp > t.unit) { was.textContent = money(t.cmp); was.hidden = false; } else was.hidden = true;`
Alternative (not TC; verify 4, 5, 7+ on a real cart first):
```js
    if (q === 1) { var n = parseInt($('[data-pk-qtyselect]').value, 10) || 1;
      total = unit * (n - Math.floor(n / 3));                                    /* BXGY: every 3rd unit free */
      if (SIX > 0 && SIX < unit * 4 && n >= 6) total = Math.min(total, unit * n - (unit * 6 - SIX)); }  /* 6-Pack Bundle, once */
```

### F-03: TC's sticky bar (B-03, B-10)
After L1437 inside the hide IIFE, before `document.head.appendChild(css);` (ids outrank the theme's
`body.hl-pdp-page #MainContent .pp-sticky-atc…!important`). TC authored: `.liquid-pdp__sticky-add-to-cart{padding:8px 10px;
border-top:1px solid #dbdbdb}`, `button{background:#0b0b0b;font-size:16px;font-weight:700;border-radius:5px;padding:12px 18px}`,
`@media (min-width:768px){display:none}`.
```js
    var SB = 'body.hl-pdp-page #MainContent #pp-sticky-atc-' + CSS.escape(SID);
    css.textContent +=
      SB + '.pp-sticky-atc{left:0!important;right:0!important;bottom:0!important;width:100%!important;height:auto!important;padding:8px 10px calc(8px + env(safe-area-inset-bottom,0px))!important;border-radius:0!important;border-top:1px solid #dbdbdb!important;background:#fff!important;box-shadow:none!important}' +
      SB + ' .pp-sticky-product-info{display:none!important}' +
      SB + ' .pp-sticky-btn{flex:1 1 auto;height:48px!important;padding:12px 18px!important;border-radius:5px!important;background:#0b0b0b!important;color:#fff!important;font:700 16px/24px "DM Sans",system-ui,sans-serif!important;letter-spacing:normal!important;text-transform:capitalize!important}' +
      '@media (min-width:768px){' + SB + '.pp-sticky-atc{display:none!important}}';
```
End of `renderAtc()`: `var sb = document.getElementById('pp-sticky-atc-btn-' + SID); if (sb && sb.textContent !== 'Add to Cart') sb.textContent = 'Add to Cart';`
The theme bar's IO on the hidden `#pdp-add-to-bag` is close to TC's trigger (`product-form` fully above the viewport). The
capture handler (L1418-1425) still blocks an unfinished pack. TC's .5s fade not reproduced (P3).

### F-04: TC's ships-free badge (B-04, B-13)
After L909: `var TICK = '<svg viewBox="0 0 11 8" fill="currentColor" aria-hidden="true"><path d="M0.5 4.1L1.7 2.9L4 5.2L9.3 0L10.5 1.2L4 7.7Z"/></svg>';` (own artwork)
L1051-1053 →
```js
    var basis = S.promo ? t.code : t.total, sf = $('[data-pk-shipfree]');
    sf.innerHTML = TICK + '<pk-t>Ships Free</pk-t>';
    sf.setAttribute('data-state', basis >= SHIP_MIN ? 'free' : '');
    sf.classList.toggle('is-hidden', basis < SHIP_MIN);
```
L625 → `.clx-pk__ship-date { font-weight: 700; white-space: nowrap; }`
L631 → `.clx-pk__ship-free { transition: opacity .3s ease-in-out; } .clx-pk__ship-free.is-hidden { opacity: 0; animation: none; pointer-events: none; }`
L271 → `<pk-t class="clx-pk__ship-free is-hidden" data-pk-shipfree data-state=""></pk-t>`
Owner alternative: keep "Add $x" (TC doesn't have it) but add `white-space:nowrap` on the date.

### F-05: total weight and Singles alignment (B-05, B-07)
L582: drop `margin-left: auto;` (`.clx-pk__pd-top` is `space-between`: packs keep the price right, Singles go left as TC).
L584 → `.clx-pk__pd:has(.clx-pk__dc) .clx-pk__pi { font-weight: 400; }` ; L1028 (`is-code-on` toggle) becomes dead code.

### F-08 (optional): one-line code row at 390 (B-08)
After L619: `@container clxpk (max-width: 369px) { .clx-pk__dc-content { gap: 8px; } .clx-pk__dc-btn { flex: 0 0 auto; width: auto; } }`
Button becomes 106×32; row 36px for $79.84 / $39.92 / $128; "$127.84" still wraps; at 375 all wrap (as TC). Owner's call.

### F-09: close the 88px band (B-09)
L1437 loses to `hl-pdp-parity.css`: `body.hl-pdp-page #MainContent .shopdev [data-hl-block="add_to_bag"]{padding:16px 0 0!important}`
and `@media (max-width:1023px){ body.hl-pdp-page #MainContent .pdp-cross-sell-tabs-section.hl-moved{margin:46px 0 0!important} }`. Replace L1437 with:
```js
      'body.hl-pdp-page #MainContent .shopdev [data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + '){height:0!important;min-height:0!important;margin:0!important;padding:0!important;border:0!important;overflow:visible!important;visibility:hidden!important;pointer-events:none!important}' +
      '@media (max-width:1023px){body.hl-pdp-page #MainContent [data-hl-block="add_to_bag"]:has(#pdp-add-to-bag-' + CSS.escape(SID) + ') + .pdp-cross-sell-tabs-section.hl-moved{margin-top:0!important}}';
```
Band drops to 26px (12 widget + 14 theme block); hidden button stays in flow so the sticky IO keeps working.

### F-11: delivery row metrics (B-11, B-12)
```css
  .clx-pk__ship-text { display: flex; align-items: center; justify-content: center; font-size: 14px; line-height: 1.5; color: var(--clx-ink); }
  .clx-pk__ship-text svg { width: 26px; min-width: 20px; height: 26px; margin-right: 8px; }
  .clx-pk__ship-text > pk-t > pk-t:first-child { margin-right: 2px; }
```
Optional: redraw the truck (own artwork, square viewBox): right-facing box truck, open rear edge, three trailing speed lines, ~1px round stroke.

### F-14 (owner): Singles struck price (B-14)
TC parity: in `renderPrice()` `q === 1` set `was.hidden = true;`. Otherwise keep the compare-at and accept two bases.

### F-15: Apply Code details (B-15, B-16, B-17)
L600: add `margin-inline-start: .2rem;` and `border: 2px solid currentColor;` to the spinner.
L1326: add `b.setAttribute('aria-busy', 'true');` and `if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(CODE).catch(function () {});`
L1304: `b.disabled = !!on; b.classList.remove('is-loading'); b.removeAttribute('aria-busy');` (applied rule keeps opacity 1). L1332: also remove `aria-busy`.

---

## 4. Price math

### 4a. Every number Celeste displays vs PACK-README 2b (identical at 390 and 1440)

| product | tier | struck | total | /legging | code price | /legging with code | tier Save | badge (before / after code) | vs 2b |
|---|---|---|---|---|---|---|---|---|---|
| UltraSculpt | Singles | $54.95 (cmp) | $49.90 | – | $39.92 | – | – | Add $25.10 / Add $35.08 | ✓ |
| UltraSculpt | 3-Pack | $149.70 | $99.80 | $33.26 | $79.84 | $26.61 | Save $69 | Ships Free / Ships Free | ✓ |
| UltraSculpt | 6-Pack | $299.40 | $159.99 | $26.66 | $128 | $21.33 | Save $171 | Ships Free / Ships Free | ✓ |
| Scrunch | Singles | $44.95 (cmp) | $39.95 | – | $31.96 | – | – | Add $35.05 / Add $43.04 | ✓ |
| Scrunch | 3-Pack | $119.85 | $79.90 | $26.63 | $63.92 | $21.30 | Save $55 | Ships Free / **Add $11.08** | ✓ (note 4) |
| Scrunch | 6-Pack | $239.70 | $159.80 | $26.63 | $127.84 | $21.30 | Save $111 | Ships Free / Ships Free | ✓ |

### 4b. Wrong or inconsistent numbers
1. Singles qty ≥ 3 (B-02) — unit × qty with no BXGY / 6-Pack Bundle; contradicts the 3-Pack tier's $99.80 for the same three leggings.
2. Sticky bar (B-03) — "$49.90" / "$39.95" in pack and custom states.
3. Two "was" bases (B-14).
4. Owner note (correct): Scrunch's 3-Pack loses free shipping once FALLSALE is applied ($63.92 < $75; Shopify tests the discounted subtotal).
5. Known: Scrunch 3- and 6-Pack share a per-legging price ($26.63 / $21.30 with the code).

### 4c. TC's display formulas (read from TC's live JS: `product-info`, `manual-discount-code`)
- **Code price:** `p − floor(p × 0.20)`, then strip trailing ".00". $99.99 → 8000 → "$80"; $159.99 → "$128"; $39.99 → "$32".
  **TC does not round** — its .99 prices floor to whole dollars. Celeste's `afterCode` + `moneyTrim` is the same formula.
- **Per-item:** `floor(priceCents / packSize)`; before code $33.33 / $26.66, after $26.66 / $21.33. Celeste matches.
- **After Apply:** total and struck stay; only per-item and the code row change. Celeste matches.
- **Tier Save:** `floor((compareAt − discounted)/100) × 100`, code-inclusive. Celeste matches.
- **Insiders price:** `round(discounted × 0.9)` with the code price as its compare-at ($80 → $72).
- **Ships Free:** shown when `country === 'US' && price >= data-free-shipping-threshold` (124.00).
- **Singles quantity select:** read by no price UI at all.

---

## 5. Missing components (owner decision; none can be dropped in)

### M-1: Insiders Club upsell (Celeste has no membership)
```
div.liquid-pdp__insider-wrapper.js-insider-club-upsell   [data-insider-discount-percentage=10][data-membership-discount-multiplier=0.9]
  label.liquid-pdp__insider          flex row, space-between; padding 9px 5px; border 1px #dbdbdb; radius 5px; bg #f9f9f9;
                                     cursor pointer; transition border-color .25s; :has(input:checked) -> border #0c0a09
    div.liquid-pdp__insider-info     flex row, gap 6px
      div.__check-wrapper            20px wide
        input[type=checkbox]         20x20, border 1px #bcbcbc, radius 5px, padding 2px, inset shadow; :checked bg+border #971b1b
        svg (check, 70%, white)
      div.__info-caption             flex column, justify center
        strong "Join Insiders Club for an extra 10% off"   16px/700 (14px <=500px), lh 1, nowrap, max-width 254px
        span   "+Free Shipping, 10% credit back, $1.00 USD/mo."   14px (12px <=500px), lh 1.5
    div.liquid-pdp__insider-prices   flex column, align end, #971b1b, lh 1
      p      "$80" = FALLSALE price; 14px (12px <=500), #0c0a09, line-through
      strong "$72" = round(code price × 0.9); 16px/700 (14px <=500), #971b1b
```
390: 370×52; 1440: 588×57. 12px under the main button, 20px above the next module. Ticking adds a $1.00/mo membership.

### M-2: "Style It With" cross-sell
`pdp-style-it-with` directly under the buy box: h2 "Style It With" 20px/600 + 46px arrows; swiper cards (4:5 image with
quick-add "+", title, struck/sale price, red "25% OFF"); 370×239 mobile, 588×304 desktop. Celeste's nearest equivalent is
the theme's "More To Love / Buy 2, Get 1 Free / Similar Styles" tabs (88px under the button now, 26px after F-09).

### M-3: trust row below the button (`.below-a2c-modals`)
Accordion triggers "Product Details" / "Reviews" (370×44.7, padding 12px 16px, 18px/700 #3b3b3b on #fcfcfc, 1px #ebebeb,
radius 5, chevron). Icon-button row: "100-Day Guarantee / Easy Returns & Exchanges", "Buy Now Pay Later / with Afterpay".
**Celeste can't copy this as-is:** no free exchanges (real line: "Ships from Celeste L'Amour. 30-day easy returns."); a BNPL
line only if checkout offers it.

### M-4: state-only extras
Back-in-stock "Notify me when available" (`klaviyo-notify-me`) for sold-out variants; "This item is FINAL SALE…" for clearance.

---

## 6. Images (`audit/buy/`, TC left, Celeste right)

`sbs_single-nosize_{m,d}`, `sbs_single-M_{m,d}`, `sbs_3pack-nosize_{m,d,m375}`, `sbs_3pack-M_{m,d,m375}`,
`sbs_6pack-nosize_{m,d}`, `sbs_6pack-M_{m,d}`, `sbs_3pack-custom_{m,d}`, `sbs_6pack-custom_{m,d}`, `sbs_custom-bundle_{m,d}`,
`sbs_applied-{3pack,6pack,single}_{m,d}`, `sbs_loading_{m,d}`, `sbs_atc-{hover,active}_{m,d}`, `sbs_sticky_m`, `sbs_qty_d`,
`sbs_below-atc_m`, `sbs_fixpreview-single_m`, `sbs_fixpreview-sticky_m`. Raw captures in `audit/shots/buy/`; data in
`audit/data/buy/` (`<site>_<vp>.json`, `x4_*` theme rules + sticky, `x6_*` cross-sell margin, `x7_*` fix preview).
