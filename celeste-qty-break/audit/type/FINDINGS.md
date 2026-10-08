# Typography audit: True Classic pack system vs Celeste `clx-pack` (area: `type`)

(Saved by the lead from the agent's final reply; the agent's own write was blocked.)

Measured 2026-10-06 in headless Chromium via `audit/harness.py`, read-only, no add to cart, no Apply Code clicks.
TC: `tc1`/`tc3`/`tc6` at `m` (390 @2x) and `d` (1440) — 42 states, 1,176 text nodes (incl. Custom Pack, Customize, add/edit
popups with and without a size). Celeste: `us`/`sc` at `m` and `d` — 64 states, 1,756 text nodes. Per node: computed
typography, Range width of the string, and the face actually painted (CDP `getPlatformFontsForNode`). Page loads: TC 17,
Celeste 10 (incl. a full re-run after the harness scroll-lock fix: 0 of 1,756 nodes differ).

## 1. Summary

**Counts:** 0 P1, 8 P2, 11 P3 (19 findings). The family itself (DM Sans standing in for Sk-Modernist) is a known deliberate
difference; TY-06 reports only what the stand-in does to sizes, widths and baselines.

1. **Bold and regular swapped in two places.** TC's pack total is regular, Celeste's bold; TC's selected tier sub-line is bold, Celeste's regular.
2. **Action labels lose TC's Title Case** ("Select a Size" vs "Select A Size"; popup "Select a size" / "Add to Bundle"). Cause: line 388 `button { text-transform: none }`.
3. **The FALLSALE line wraps** on every Celeste mobile tier (358px row vs TC's 370px; exact-cent prices and DM Sans Bold are wider).
4. **The stand-in runs wide and sits high.** DM Sans (9pt optical size) Bold is 3.5% wider than Sk-Modernist on average ("Customize" +7.6%, "Heather Gray" +5.9%, "Apply Code" +5.2%); baseline 1px off in 5 of 18 line boxes.
5. **Delivery row and popup button.** "Add $25.10 for Free Shipping" (TC never shows it) wraps the date on Singles; popup button 51px vs 56px (line-height 1.2 vs 24px).

**Font verdict.** Sk-Modernist's licence is not unclear: the designer, Sean Kane, sells a web licence for **$25–$50+ per
domain** (§6). Best open-licence match: **Figtree**, #1 of 91 Google faces, already in Celeste's design system; set up as in
§3.1 it gets TC's x-height (0.500 em) and TC's baseline in 18/18 line boxes, with 41% of TC's strings within ±1.5% width
(DM Sans today: 22%). No open font reaches ±1.5% on every string, even with `size-adjust` + per-element tracking (§5.4).

## 2. Findings

Line numbers refer to `theme/snippets/clx-pack.liquid` (1,448 lines, md5 `cd30ff7b…`).

| ID | vp | state | element | property | TC value | Celeste value | sev | fix |
|---|---|---|---|---|---|---|---|---|
| TY-01 | both | button showing | `.clx-pk__atc` | text-transform | `capitalize`: "Select A Size", "Add To Cart" | `none`: "Select a Size" (L388 (0,1,1) beats L647 (0,1,0)) | P2 | §3.3 A |
| TY-02 | both | popup add/edit | `.clx-pk-sheet__confirm` | text-transform | `capitalize`: "Select A Size", "Add To Bundle", "Update" | `none` (L388 beats L711) | P2 | §3.3 A |
| TY-03 | both | Singles, 3, 6 | `[data-pk-total]` | font-weight | 400 ($39.99, $99.99, $159.99) | 700 (L582) | P2 | §3.3 B |
| TY-04 | both | selected tier | `.clx-pk__tier small` | font-weight | 700 when selected; 400 otherwise | always 400 (L418) | P2 | §3.3 C |
| TY-05 | m | every tier | `.clx-pk__dc-offer` | lines | 1 line (row 370, details 218; "$128" 44.5 + 6 + 161.8 fits) | 2 lines (row 358, details 206; ~166px of DM Sans Bold; "$79.84" leaves 134px) | P2 | §3.3 D (owner) |
| TY-06 | both | all | stand-in metrics | width, baseline | Sk-Modernist | DM Sans 9pt: Bold +3.5%, regular +0.6% wider; 22% of 93 strings within ±1.5%, worst 10.7%; baseline 1px high in 5/18 boxes | P2 | §3.1 / §3.2 |
| TY-07 | m (also d) | Singles; 3-Pack | `.clx-pk__ship-free` | content | Singles/3-Pack hidden (opacity 0) in every state; 6-Pack "Ships Free" fades in; never "Add $x…" | Singles "Add $25.10 / $35.05 for Free Shipping" (wraps the date at 390); 3-Pack "Ships Free" | P2 | §3.3 E |
| TY-08 | both | popup | `__opt-label`, `__colorhead` + `<strong>` | letter-spacing | .42px (.03em) | normal (L695) | P3 | §3.3 F |
| TY-09 | both | popup | popup CTA | line-height | 24px; button 56px | 19.2px (L711); 51.2px | P2 | §3.3 G |
| TY-10 | both | popup | `.clx-pk-sheet__guide` | line-height | 14px | 23.1px (theme body 1.65 via `button{line-height:inherit}`) | P3 | §3.3 H |
| TY-11 | both | popup | `.clx-pk-sheet__chip` | line-height | 21px | 23.1px (inherited) | P3 | §3.3 I |
| TY-12 | both | all | `.clx-pk__ship-text` | line-height | 21px | 19.6px (L623) | P3 | §3.3 J |
| TY-13 | both | all | `.clx-pk__ship-free` | line-height | 21px | 23.1px (inherits theme 1.65) | P3 | §3.3 K |
| TY-14 | both | 3/6 | `.clx-pk__toggle` | text-underline-offset | auto | 2.8px (theme `a{text-underline-offset:.2em}`) | P3 | §3.3 L |
| TY-15 | both | 3/6 | `.clx-pk__custom-label` | weight, colour | Bold near-black (baked into TC's tile image, ~57px at 390) | 9px/400/#2b2b2b (L491) | P3 | §3.3 M |
| TY-16 | both | price row | `.clx-pk__dc-btn` | text-transform | capitalize | none | P3 | no visible change on "Apply Code" |
| TY-17 | both | all | `.clx-pk`, `.clx-pk-sheet` | text-rendering | optimizeSpeed | optimizeLegibility (theme body) | P3 | optional parity (no effect in Chromium; WebKit may drop kerning) |
| TY-18 | both | 3/6 | Customize pencil | glyph | "✎" U+270E 14px/600, system symbol font | 11px outline SVG (L908) | P3 | tiles area |
| TY-19 | both | popup, no size | size value | copy | "Size: **Choose a size.**" (TC never updates it — bug) | "Size:" + nothing | P3 | L1221 `sh.size \|\| 'Choose a size.'` |

**Matches TC at both viewports:** "Quantity:" label/value; tier names 15/16px (selected Bold); tier sub 12/13px and colours
(red 6-Pack, #626262); BEST DEAL 9px Bold uppercase; "Colors:" line/value, "+N More" size/weight; swatch "More" pill; Top
Seller 12/15px; Customize 12/13px; tiles "+"; Your Bundle header/divider/cta/count; slot "+" 32px #dbdbdb; slot labels 14/12px
Bold; per-unit 23px Bold #45851e; "/noun" 17px #667085; compare-at; code price 20px Bold .16px; offer and Apply Code 14 (390) /
15 (1440); date weight; quantity select. `font-feature-settings` / `font-variant-numeric` normal everywhere on both.

## 3. Fixes

### 3.1 Recommended open-licence font: Figtree carrying Sk-Modernist's vertical metrics (TY-06)

Figtree is SIL OFL 1.1; one variable file serves 400 and 700 (latin 19 KB, latin-ext 10 KB). The ascent/descent overrides
are Sk-Modernist's own hhea values (Regular 1974/441, Bold 2048/591, upm 2048): baselines land on TC's pixel in **18/18**
measured line boxes (plain Figtree 9/18, DM Sans today 13/18). Verified in Chromium (`data/type/verify_compensation.json`).

Replace line 351 (DM Sans stylesheet) with:
```html
<link rel="preload" href="https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4S9DQ.woff2" as="font" type="font/woff2" crossorigin>
```
First rules inside `<style>`:
```css
  /* Figtree (SIL OFL 1.1) with Sk-Modernist's vertical metrics: TC's x-height (0.500em) and TC's baseline in every line box */
  @font-face { font-family: 'Clx Pk Sans'; font-style: normal; font-weight: 400; font-display: swap;
    src: url(https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4S9DQ.woff2) format('woff2');
    unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;
    ascent-override: 96.39%; descent-override: 21.53%; line-gap-override: 0%; }
  @font-face { font-family: 'Clx Pk Sans'; font-style: normal; font-weight: 700; font-display: swap;
    src: url(https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4S9DQ.woff2) format('woff2');
    unicode-range: (same latin range);
    ascent-override: 100%; descent-override: 28.86%; line-gap-override: 0%; }
  /* + the same two for latin-ext: .../_Xms-HUzqDCFdgfMm4q9DbZs.woff2 */
```
`--clx-pk-font: 'Clx Pk Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;`

Caveats: don't add `'Figtree'` to the stack (the theme loads only Figtree 700/800, so regular text would flash Bold during
the swap). Keep 400/700 (TC computes 600 but has no 600 face, so it paints Bold; a 600 here would render a real semibold).
No `size-adjust` needed (Figtree's average width is −1.4% from TC's); if one is ever added, divide both overrides by it.
OFL also allows uploading the woff2 files to theme assets.

### 3.2 Exact option: licence Sk-Modernist (§6)
Buy "Complete Family Web" for celestelamour.com, upload the **WOFF files the designer delivers**, then point
`--clx-pk-font` at them via `@font-face` with `{{ 'sk-modernist-regular.woff' | asset_url }}` (file names per the download).
Never copy TC's `sk-modernist-*-webfont.woff2` or "free download" copies.

### 3.3 Per-element fixes (independent of the font)
- **A (TY-01/02):** after L388 `.clx-pk .clx-pk__atc, .clx-pk-sheet .clx-pk-sheet__confirm { text-transform: capitalize; }` (TC's DOM strings are lowercase too; CSS capitalises).
- **B (TY-03):** L582 `font-weight: 400`; delete L584.
- **C (TY-04):** after L419 `.clx-pk__tier:has(input:checked) small { font-weight: 700; }`
- **D (TY-05, owner):** one line needs TC's 370px row (10px gutters) plus `white-space: nowrap` on the offer and a flexible Apply Code (`flex: 0 1 140px; width: auto; min-width: 104px`).
- **E (TY-07, owner):** match TC by not showing the "add" state, or keep it with `white-space: nowrap` on the date.
- **F (TY-08):** L695 add `letter-spacing: .03em;`
- **G (TY-09):** L711 `line-height: 24px`.
- **H (TY-10):** L697 add `line-height: 1;`
- **I (TY-11):** `.clx-pk-sheet__chip` add `line-height: 1.5;`
- **J (TY-12):** L623 `line-height: 1.5`.
- **K (TY-13):** `.clx-pk__ship-free` add `line-height: 1.5;`
- **L (TY-14):** L432 add `text-underline-offset: auto;`
- **M (TY-15):** L491 `font-weight: 700; color: var(--clx-ink);`

### 3.4 Optional width tracking, only if Figtree is adopted

| element | selector | add | worst error over TC's strings, before → after |
|---|---|---|---|
| per-unit price | `[data-pk-per-val]` | `letter-spacing: .035em` | 8.0% → 1.7% |
| code price | `.clx-pk__dc-price` | `letter-spacing: .035em` | 7.5% → 3.4% |
| tier names | `.clx-pk__tier-name` | `letter-spacing: .02em` | 7.2% → 4.0% |
| total | `[data-pk-total]` | `letter-spacing: .015em` | 4.1% → 1.5% |
| delivery date | `.clx-pk__ship-date` | `letter-spacing: -.0175em` | 3.6% → 0.2% |

## 4. Missing components (type)
None. TC's "Custom Pack" label is part of its tile image (Celeste draws live text, TY-15). TC's popup has no title text
(Celeste matches). TC renders no "Add $x for Free Shipping" in any of its 42 states.

## 5. Font study

### 5.1 What TC loads
`Modernist` 400 (`sk-modernist-regular-webfont.woff2`) and 700 (`sk-modernist-bold-webfont.woff2`) loaded; 300 declared,
never loaded; `Mono` loaded, unused by the pack system; `SKModernist`, `SKModernistMono`, `Sk-Modernist-Bold2` unloaded
leftovers. Every pack-system node paints "Sk-Modernist" / "Sk-Modernist Bold" except 🔥 (system emoji) and ✎ (system symbol).

### 5.2 Sk-Modernist metrics (measured on TC's page)

| metric | Regular 400 | Bold 700 |
|---|---|---|
| x / H / Hg ascent / Hg descent @100px | 50 / 69 / 69 / 20 px | 50 / 69 / 69 / 20 px |
| x-height / cap / ascender / descender | 0.500 / 0.686 / 0.686 / 0.186 em | same |
| font ascent / descent (hhea, upm 2048) | 96 / 22 px (1974 / 441) | 100 / 29 px (2048 / 591) |
| average advance @100px, widget reference string | 46.02 px | 47.63 px |
| average advance @100px, pangram | 47.76 px | 49.36 px |
| figures | 0, 2–9 = 0.600 em; **1 = 0.408 em** | 0.612; 1 = 0.407 em |
| space / hyphen / colon | 0.238 / **0.466** / 0.230 em | 0.250 / 0.476 / 0.240 em |

OS/2 xHeight 1024, capHeight 1405; GSUB `aalt frac liga ordn sups`; GPOS `kern` (TC kerns in Chromium).

### 5.3 Ranking of open-licence candidates (90 Google families + DM Sans opsz; 93 TC strings; shape IoU over 70 glyphs)

| # | font | score | width mean / p90 % | within ±1.5% | worst % | x-height Δ | cap Δ | shape IoU | ink Δ 400/700 | on Celeste now |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | **Figtree** | **22.9** | 3.1 / 7.2 | **41%** | 8.7 | **+0.0%** | +2.0% | 0.839 | −2.6 / +2.4% | 700/800 only |
| 2 | Albert Sans | 24.1 | 2.7 / 5.6 | 37% | 12.1 | +0.0% | +2.0% | 0.820 | −8.1 / +0.2% | — |
| 3 | DM Sans (current; 9pt) | 24.4 | 4.0 / 7.6 | 22% | 10.7 | +0.8% | +2.0% | 0.838 | −1.4 / +2.8% | 400–700 |
| 4 | Overpass | 24.4 | 2.3 / 4.9 | 42% | 6.5 | +2.2% | +2.0% | 0.830 | −1.1 / −3.1% | — |
| 5 | Funnel Sans | 25.1 | 4.1 / 9.1 | 27% | 11.3 | +0.0% | −1.6% | 0.826 | +1.4 / −0.6% | — |
| 6 | DM Sans (opsz auto) | 25.4 | 4.0 / 7.8 | 22% | 10.0 | −0.8% | +2.0% | 0.829 | −2.2 / +2.1% | — |
| 7 | Rethink Sans | 25.7 | 5.4 / 7.3 | 18% | 40.1 | −0.8% | +2.0% | 0.830 | −1.6 / −2.2% | — |
| 8 | Instrument Sans | 26.8 | 2.8 / 5.5 | 34% | 9.7 | +2.0% | +5.0% | 0.840 | −1.8 / +15.5% | — |
| 10 | Red Hat Display | 27.6 | 2.5 / 5.1 | 47% | 15.5 | +0.2% | +2.0% | 0.797 | −11.8 / −6.7% | — |
| 22 | Urbanist | 31.4 | 5.3 / 9.7 | 12% | 18.4 | +0.4% | +2.0% | 0.799 | −14.6 / −4.5% | — |
| 42 | Outfit | 34.0 | 3.3 / 5.5 | 22% | 9.4 | −5.0% | +1.2% | 0.779 | +3.8 / +12.0% | — |
| 44 | Karla | 34.8 | 3.1 / 5.6 | 26% | 8.2 | −4.2% | −8.5% | 0.813 | −14.8 / −12.3% | 400/700 |
| 46 | Manrope | 35.3 | 3.8 / 7.8 | 25% | 12.6 | +8.0% | +5.0% | 0.820 | −6.8 / −1.3% | — |
| 53 | Plus Jakarta Sans | 36.6 | 5.2 / 7.6 | 6% | 16.5 | +7.2% | +8.6% | 0.826 | +0.4 / +10.2% | — |
| 73 | Montserrat | 44.5 | 8.0 / 14.1 | 12% | 19.4 | +5.0% | +2.0% | 0.768 | −11.6 / +22.1% | — |
| 75 | Poppins | 44.7 | 8.1 / 12.3 | 4% | 14.2 | +9.6% | +1.6% | 0.808 | +8.8 / +30.5% | — |
| 82 | Mukta | 47.2 | 9.2 / 15.9 | 2% | 19.8 | −6.0% | −8.2% | 0.780 | −10.1 / −11.3% | 300–700 |
| 85 | Sora | 49.8 | 10.5 / 15.3 | 2% | 22.4 | +6.8% | +6.4% | 0.792 | +18.9 / +29.8% | — |

(Full table: `data/type/font_ranking.json`.)

Per-string, TC → DM Sans now → Figtree with §3.1: Customize 12/700 58.1px +7.6% → +1.2%; Apply Code 14/700 76.3 +5.2% → −0.3%;
Heather Gray 14/700 86.6 +5.9% → +0.2%; Top Seller 12/700 54.1 +5.5% → +0.3%; Select A Size 16/700 96.5 +3.9% → −0.5%;
20% OFF with FALLSALE 14/700 161.8 +3.0% → +1.6%; 3-Pack 15/700 51.2 +3.5% → −6.9%; $33.33 23/700 75.7 −0.7% → −8.0% (see §3.4).

Comparison sheet: `audit/type/font_comparison_sheet.png`.

### 5.4 Can CSS compensation reach ±1.5% on every string? No, for any open font tested.

| setup | worst string | within ±1.5% |
|---|---|---|
| Figtree as-is | 8.7% | 41% |
| Figtree + best per-face `size-adjust` | 8.0% | 32–33% |
| Figtree + `size-adjust` + per-element letter-spacing | 6.6% | 46% |
| Best of all 91 after the same compensation (Familjen Grotesk, shape rank 28th) | 3.6% | 74% |

Sk-Modernist's figures are tabular-width (0.600 em) except a narrow "1", its hyphen is unusually wide, colon and space narrow;
per-face scaling and per-element tracking can't correct per-glyph differences. Only Sk-Modernist itself gives 0%.

### 5.5 Fonts the Celeste theme already loads (`us`)
DM Sans 400/500/600/700 (#3), Figtree **700/800 only** (#1), Karla 400/700 (#44), Jost 400/500/700 (#81), Mukta 300–700 (#82).

## 6. Licence verdict: Sk-Modernist

**Self-hosting it as a webfont on a commercial store is permitted only with the paid Web licence for that domain; the free
tier does not cover web use.**
- Designer: Sean Kane ("Sk"), 2015 — confirmed by the font's own name table (copyright "Sean Kane 2015", designer URL
  `http://seankanedesign.com`); fsType 4; no licence fields in the name table.
- Primary source: <https://seankanedesign.gumroad.com/l/sk-modernist> (rendered 2026-10-06; screenshot
  `audit/shots/type/licence_gumroad.png`; text in `data/type/licence_pages.json`): "Web License: Allows use of the webfont on
  your website. The License Agreement is for 1 domain, up to the listed number of unique monthly visitors."

| tier | price | covers |
|---|---|---|
| Regular Weight Desktop | $0+ | one weight, desktop only — not web |
| Complete Family Web (≤10k monthly visitors) | $25+ | Light, Regular, Bold, Mono; 1 domain |
| … ≤25k | $37.50+ | 1 domain |
| … ≤100k | $50+ | 1 domain |

Above 100k: contact the designer. Delivery: OTF (desktop) + WOFF (web) + EULA (EULA ships with the purchase; not read).
The README's "personal use only" / "no redistribution" came from third-party download sites, not the designer.
**Owner decision:** buy the Complete Family Web tier for celestelamour.com's monthly unique visitors, then apply §3.2.

## 7. TC text-style inventory (computed; widths from Range rects)

| element | mobile 390 | desktop 1440 where different | strings (px) |
|---|---|---|---|
| qty label | 14px / 400 / 19.6px / .42px / #595959 | same | Quantity: 64.4 |
| qty value | 14px / 600→700 / 19.6px / .42px / #0c0a09 | same | Single 42.3, 3 9.0 |
| tier name | 15px / 400 (700 selected) / 15px / #0c0a09 | 16px | 6-Pack 49.6, 3-Pack 49.6, Singles 49.9 |
| tier sub | 12px / 400 (700 selected) / 15px / #626262; #971b1b on 6-Pack | 13px | Save 30.2, $111 20.4, $39 21.3, 28 colors 51.0 |
| BEST DEAL | 9px / 700 / 9px / uppercase / #fff | same | 46.7 |
| colours label | 14px / 400 / 19.6px / .42px / #595959 | same | Color: 37.6, Colors: 45.9 |
| colours value | 14px / 600→700 / 19.6px / .42px | same | Black, Navy 85.2, Custom Colors 100.1 |
| +N More / Hide | 14px / 600→700 / 19.6px / .42px / underline | same | +1 More 54.1, +4 More 57.0, Hide 31.5 |
| swatch More pill | 14px / 700 / 14px / #fff | same | More 33.4 |
| Top Seller | 12px / 700 / 12px / #fff | 15px / 15px | 54.1 |
| Customize | 12px / 600→700 / 12px / #000 | 13px | 58.1 |
| tiles + | 20px / 700 / 20px / #fff | same | 12.2 |
| Your Bundle | 14px / 600→700 / 14px | same | 80.9 |
| bundle divider / cta / count | 14px / 400 / 14px / #474747 | same | \| 2.8; tap to customize 107.3; click to customize 113.8; 0 / 3 29.1 |
| empty slot + | 32px / 400 / 32px / #dbdbdb | same | 19.2 |
| slot labels | 14px / 700 / 14px / #000 | 12px | Black 36.8, M 12.5, Carbon 49.0 |
| popup "Size:" / value | 14px / 400, 600→700 / 19.6px / .42px | same | Size: 31.1, Choose a size. 98.5 |
| popup Size Guide | 14px / 400 / 14px / underline | same | 66.6 |
| popup size chips | 14px / 400 (700 white selected) / 21px | same | M 12.2, XL 17.3, 2XL 25.8 |
| popup CTA | 16px / 700 / 24px / capitalize / #fff | same | Select A Size 96.5, Add To Bundle 106.5, Update 56.0 |
| per-unit price | 23px / 700 / 32.2px / #45851e | same | $33.33 75.7, $26.66 75.7 |
| /shirt | 17px / 400 / 23.8px / #667085 | same | 40.9 |
| compare-at | 17px / 400 / 23.8px / line-through / #667085 | same | $119.97 55.2, $239.94 63.6 |
| price | 17px / **400** / 23.8px / #0c0a09 | same | $39.99 53.4, $99.99 53.4, $159.99 59.7 |
| code price | 20px / 700 / 20px / .16px / #971b1b | same | $32 37.0, $80 37.0, $128 44.5 |
| offer | 14px / 700 / 16.8px / .16px | 15px / 18px | 161.8 |
| Apply Code | 14px / 700 / 16.8px / capitalize / #fff | 15px / 18px | 76.3 |
| Arrives / date | 14px / 400, 700 / 21px | same | Arrives 43.2, 10/07 - 10/12 82.3 |
| Ships Free | 14px / 700 / 21px / #45851e (6-Pack only) | same | 68.2 |
| main button | 16px / 700 / 24px / capitalize / #fff | same | Select A Size 96.5, Add To Cart 87.8, Choose Shirt Sizes 137.4 |

## 8. The `<pk-t>` workaround and README §0 theme traps
None of 1,756 Celeste nodes computes to 11.5px; every node paints the widget font (CDP platform fonts); `.clx-pk-sheet` is on
`<body>` with the same tokens. What still leaks is inheritance: `body{line-height:var(--line-height-body)}` (1.65) on three
nodes without their own line-height (TY-10/11/13), `a{text-underline-offset:.2em}` on "+1 More" (TY-14), and
`body{text-rendering:optimizelegibility}` (TY-17).

## 9-10. Images, data, limits
`audit/type/font_comparison_sheet.png`, `audit/type/sbs_{singles,3pack,6pack,bundle-M,popup-edit-M}_{m,d}.png`,
`audit/shots/type/blocks/*.png`, `audit/shots/type/specimen_*.png`, `audit/shots/type/licence_gumroad.png`. Data in
`audit/data/type/` (`tc_inv_*`, `cl_inv_*`, `tc_specs.json`, `tc_font_metrics.json`, `tc_glyph_advances.json`,
`cand_metrics.json`, `font_ranking.json`, `verify_compensation.json`, `compare.json`, `probe_coderow_and_sources.json`).
Scripts in `audit/type/scripts/`. Not measured: Safari/WebKit (TY-17), 375px/tablet, TC's applied-FALLSALE state, TC's
expanded swatch ("Less") state.
