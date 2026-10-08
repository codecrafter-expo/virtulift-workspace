# Behaviour audit: True Classic pack system vs Celeste `clx-pack`

(Saved by the lead from the agent's final reply; the agent's own write was blocked. Lightly condensed: every finding,
matrix row and fix is kept; prose trimmed.)

Area: **behaviour** — functional parity across tiers, tiles, bundle, popup and buy button. Run 2026-10-06 in our own
headless Chromium through `audit/harness.py`, at `m` (390×844) and `d` (1440×900). TC `tc1`/`tc3`/`tc6`; Celeste `us`/`sc`
(dev theme 146164154419); 27 page loads.

**Safety.** TC: every `/cart/add` aborted at the network level; TC's `/discount/` request answered locally. Celeste: 3
add-to-carts, each in a throwaway context, each cleared to 0 with `/cart/clear.js`, checkout URLs blocked.

**Evidence.** TC sources read in full: `audit/behaviour/tc-src/` (`pretty/asset__custom-pack.pretty.js` = `TCustomPack`;
`pretty/asset__liquid-pdp.pretty.js` = `ProductInfo`, `ProductPackSelector`, `ManualDiscountCode`;
`ctor__product-colors`, `ctor__product-form`; `css__pack-rules.css` = authored CSS). Step logs `audit/data/behaviour/<site>_<vp>.json`
(`python audit/behaviour/show.py <name>`). Scripts `t_tc3.py`, `t_tc6.py`, `t_tc1.py`, `t_cl.py`, `t_extra.py`, `t_cart.py`, helpers `bt.py`.

## 1. Summary

**Counts:** P1 = 1, P2 = 8, P3 = 12 (21 findings).

Already matches TC: tier swaps keep the size and keep/trim the bundle; Customize pre-fills, Custom Pack starts empty,
neither opens the popup; empty slot → add, filled → edit; confirm closes, no auto-advance, picks append; main-size change
overwrites every slot; X/backdrop/Escape close; focus to X on open and back to the slot on close; body scroll lock and
position hold; neither traps focus; neither adds history entries; Size Guide over the popup, one Escape closes both; "+"
one-way; "+N More"/"Hide" set `aria-expanded`; bundle mode shows "Custom Colors" and outlines Custom Pack; double-click
confirm adds once; rapid tier clicks settle; every animation timing identical; cart lines match the bundle in 3 of 3.

1. **No size yet.** TC's "Select A Size" is disabled at 50%; clicking it only shakes the size picker. Celeste's is solid and
   live, and fires the theme's toast, inline error and scroll.
2. **"Mixed Sizes".** When slots differ (or some are unsized), TC's picker reads "Size: Mixed Sizes" with nothing selected.
3. **Customize / Custom Pack scroll the bundle to the middle of the screen on TC.** Celeste doesn't (desktop: bundle ends at 905 px in 900).
4. **Singles quantity.** At qty 2 Celeste doubles the price row; TC stays per item.
5. **Colour line counts repeats on TC** ("3x White", "3x Black, 3x White").

## 2. Findings

| ID | vp | state | element | property | TC value | Celeste value | sev | fix |
|---|---|---|---|---|---|---|---|---|
| BH-01 | both | Singles/preset, no size | Add To Cart | disabled / opacity | `disabled`, .5 | enabled, 1 | **P1** | F1 |
| BH-02 | both | same, clicked | click | feedback | `variant-selects.highlight-me` 500 ms (.3s ±5px `horizontal-shake`); nothing else | theme gate: inline "Please Select Size", 1.8 s toast, smooth scroll, focus on XS after 380 ms, .4s shake | P2 | F1 |
| BH-03 | both | bundle with mixed / partly unsized slots | main size picker | selection + label | `syncMainSizeFromBundle`: all unchecked, label "Mixed Sizes"; one shared size → checked | keeps its size highlighted | P2 | F2 |
| BH-04 | both | Customize / Custom Pack | bundle | scroll | `scrollIntoView({behavior:'smooth', block:'center'})` | none (d: bundle ends at 905 px of 900) | P2 | F3 |
| BH-05 | both | Singles, qty 2 | price row | × qty | no | yes | P2 | F4 |
| BH-06 | both | preset with repeats | "Colors:" line | counts | "3x White", "3x Black, 3x White" | names only | P2 | F5 |
| BH-07 | both | bundle with a sold-out slot (source) | Add To Cart | label | "1 Item Is Out of Stock" / "N Items Are Out of Stock" (even unfinished) | "Sold Out" only when complete | P2 | F1 |
| BH-08 | both | pack sold out at the size (source) | tile + mode | unavailable state | image .5, white X over the middle 50%, Customize .5 + inert; a selected sold-out pack switches to the editor | none | P2 (missing) | F10 |
| BH-09 | both | bundle mode | main gallery | follows the bundle | `updateBundleGalleryFromSelections` | unchanged | P2 (owner decision) | §5 |
| BH-10 | both | Customize a 2nd tile with the bundle open (M,L,M) | slots | per-slot sizes | kept by index (M, **L**, M) | reset to the main size | P3 | F3 |
| BH-11 | both | after "+"/"+N More"/"More", then tier swap | expanders | state | collapsed (re-rendered) | stay expanded | P3 | F6 |
| BH-12 | both | non-default pack, then 3↔6 | tiles | selected pack | the new tier's Top Seller | same preset index kept | P3 | F6 |
| BH-13 | both | colours on "Hide", then another tile (source) | toggle | state | stays "Hide" | collapses (`choosePreset` sets `colorsOpen=false`) | P3 | F6 |
| BH-14 | both | buttons | text case | capitalize | "Select A Size", "Add To Bundle" | lower case (L388 beats L647/L711) | P3 | F7 |
| BH-15 | both | unfinished bundle, no main size | click on disabled button | feedback | shakes the size picker | nothing (`pointer-events:none`) | P3 | F1 |
| BH-16 | both | keyboard | tiles, swatches, popup chips | arrow keys | native radio groups: arrows move + select, one tab stop per group | `role="radio"`: arrows do nothing, every option a tab stop | P3 | F8 |
| BH-17 | both | a11y | swatch "More"; swatch rows | `aria-expanded`; radiogroup | present | missing | P3 | F8 |
| BH-18 | both | Apply Code | button | clipboard, busy, retry | copies FALLSALE, `aria-busy`, 3 attempts 1 s apart | none | P3 | F9 |
| BH-19 | both | popup open | focus order | Shift+Tab from X | back into the bundle area (overlay inside `<t-custom-pack>`) | to the footer (overlay moved to `<body>`) | P3 | F11 (optional) |
| BH-20 | both | tier/pack | URL | state | `replaceState` to the tier's product path + `?variant=` | `?variant=` only; shared link opens Singles | P3 (owner) | F12 |
| BH-21 | m | unfinished pack, sticky tapped | sticky | action | scrolls to the product header, "Add To Cart", no shake | scrolls to the pack and shakes | P3 | keep Celeste |

## 3. Behaviour matrix (condensed; every row run on both sites)

TC refs: **cp** `asset__custom-pack.pretty.js`, **lp** `asset__liquid-pdp.pretty.js`, **pc** `ctor__product-colors`,
**pf** `ctor__product-form`, **css** `css__pack-rules.css`. Celeste refs: `clx-pack.liquid` lines (md5 `cd30ff7b…`).

| # | Behaviour | TC | Celeste | Match |
|---|---|---|---|---|
| 1 | size kept across tier swap | lp 1414-1421 | untouched | yes |
| 2 | 3→6 with bundle | stays, gains empty slots (lp 2119-2145) | keeps `S.sel` | yes |
| 3 | 6→3 with bundle | trims to 3 | `slice(0,q)` | yes |
| 4 | Singles from a bundle | cleared, size kept | single mode | yes |
| 5 | pack from Singles / other tier | tier's Top Seller | last `S.preset` | partly (BH-12) |
| 6 | expand state after swap | collapses | persists | **no** (BH-11) |
| 7 | qty select across swaps | hidden in packs, value kept | same | yes |
| 8 | qty select vs price row | per item | multiplied | **no** (BH-05) |
| 9 | focus after swap | lost to body | stays on the radio | Celeste better |
| 10-11 | Customize pre-fills, no popup; sizeless if no size | lp 2021/2041 | `customizePreset` | yes |
| 12 | Customize scrolls to the bundle | smooth, centre (lp 2025-2028) | no | **no** (BH-04) |
| 13 | Customize while a bundle is open | keeps slot sizes by index (lp 2078) | resets | **no** (BH-10) |
| 14 | Custom Pack | empty, no popup, scrolls | empty, no popup, no scroll | partly |
| 15 | tiles in bundle mode | unchecked, Custom Pack outlined, "Custom Colors", toggle removed | same | yes |
| 16-19 | slot add/edit, append, confirm closes, no auto-advance | cp 156-165, 272-284 | same | yes |
| 20 | remove a slot | commented out (cp 396-405) | none | yes |
| 21 | another tile after Customize | leaves bundle, size kept | same | yes |
| 22 | add mode preselected colour | last pick; none after a tier re-render | last or main colour | Celeste better |
| 23 | bundle sold-out slot | struck; "N Item(s) Out of Stock" | slot X; "Sold Out" | **no** (BH-07) |
| 24 | pack sold out at the size | struck tile, Customize inert; auto-switch to editor | none | **missing** (BH-08) |
| 25 | header click shakes slots | cp 63-65, .3s | L1366-1371, .3s | yes |
| 26 | bounce | .5s ease-in-out, 1.5s delay, ×2, **re-added every time it scrolls back in** (cp 50-62) | identical (L534, L1390-1399) | yes — PACK-README's "first time" wording is inaccurate on both |
| 27 | header element | `<span>` | `<button>` | Celeste better |
| 28 | main size change in bundle | overwrites every slot (cp 285-309) | same | yes |
| 29 | main picker mirrors bundle | "Mixed Sizes" or the shared size (lp 2309-2331) | never | **no** (BH-03) |
| 30 | popup pick with no main size | shown only if every filled slot agrees | pushed on the first pick | partly |
| 31 | popup size preselect | slot's size, else main | same | yes |
| 32-33 | no size: label, disabled, click | disabled .5; click → `highlight-me` shake | enabled; theme gate | **no** (BH-01/02/14) |
| 34-35 | size chosen / bundle unfinished | "Add To Cart" / "Choose Shirt Sizes" disabled .5 | same ("Legging") | yes |
| 36 | click while unfinished | shakes size picker if none checked | nothing | partly (BH-15) |
| 37 | what the button sends | one bundle product + `_bundleInfo` | N lines — **3/3 checked** (US 3-Pack mixed $99.80; US 6-Pack S $159.99; Scrunch Custom $79.90) | yes (deliberate model) |
| 38-45 | close X/backdrop/Escape, back, focus, no trap, scroll lock, transitions, Size Guide over popup, aria | — | same | yes |
| 46 | tier radios | native, arrows | native, arrows (+ focus ring) | yes |
| 47-48 | tiles, swatches | native radio groups | `role=radio`, no arrows, no radiogroup, "More" no `aria-expanded` | **no** (BH-16/17) |
| 49-50 | slots, live regions | buttons; `aria-live` | same | yes |
| 51 | URL | `replaceState` path + `?variant=` | `?variant=` only | partly (BH-20) |
| 52-53 | "+" / "+N More" | one-way; counts | one-way; no counts | partly (BH-06) |
| 54 | Apply Code | `aria-busy`, clipboard, 3 tries, silent on failure | error message on failure | partly (BH-18); Celeste's message better |
| 55 | sticky (m) | scrolls to header | blocks unfinished pack, scrolls + shakes | keep Celeste |
| 56 | console | TC's own `TypeError` "reading 'sequence'" | **0 errors** | Celeste clean |
| 57-58 | double-click confirm, rapid tiers | once; settles | same | yes |

## 4. Fixes (as proposed; see the lead's merge notes in `audit/MERGE-NOTES.md` for what was applied and how)

- **F1 (BH-01/02/07/15):** `renderAtc` → out-of-stock count label in bundle mode ("N Items Are Out of Stock" wins over
  "Choose … Sizes"); no-size "Select A Size" as a *soft* disabled button (`aria-disabled`, opacity .5) whose click shakes the
  size picker (`.pdp-size-option-block` + 500 ms `highlight` class, .3s ±5px shake); a click on a hard-disabled button
  (pointer-events none falls through to `.clx-pk__buy`) also shakes when no size is checked; never submits.
- **F2 (BH-03):** `syncMainFromBundle()` after `renderAtc()` in `render()`: one shared size across all filled slots → that
  size in the picker; mixed or partly unsized → label "Mixed Sizes" and the active size button un-highlighted (cosmetic).
- **F3 (BH-04/10):** `revealBundle()` = `scrollIntoView({behavior:'smooth', block:'center'})` after Customize / Custom Pack;
  `customizePreset` keeps each open slot's own size/length by index.
- **F4 (BH-05):** the price row stays per item; the free-shipping basis counts the units (`units × total`, code applied after).
- **F5 (BH-06):** counts in the colours line (same as the tiles area's T-01).
- **F6 (BH-11/12/13):** collapse expanders and select the tier's own first pack on a tier change; keep "Hide" across tile changes.
- **F7 (BH-14):** `.clx-pk .clx-pk__atc, .clx-pk-sheet .clx-pk-sheet__confirm { text-transform: capitalize; }`
- **F8 (BH-16/17):** arrow-key navigation for tiles / swatches / chips (move + select, refocus after re-render);
  `role="radiogroup"` on swatch containers; `aria-expanded` on "More"; optional roving `tabindex`.
- **F9 (BH-18):** `aria-busy` + clipboard copy on Apply Code; clear `aria-busy` on success and failure.
- **F10 (BH-08):** `.is-off` tiles (image .5, white X over the middle 50%, Customize .5 + inert) when any pack colour is
  unbuyable at the chosen size/length; a selected sold-out pack switches to the editor, pre-filled (TC `updateFormState`).
- **F11 (optional):** focus wrap inside the popup (TC has none).
- **F12 (owner):** `?pack=3|6` via `replaceState`, read at boot.

## 5. Missing components
- **BH-09 main gallery follows the bundle** (owner decision): TC shows one image per bundle colour (or the custom-pack image
  when empty) and restores the pack gallery on exit. Celeste's theme gallery is filtered to one colour; approximation:
  `pushMain(CA + 1, S.sel[0].colour)` when the first slot changes.
- **BH-08 unavailable tile**, **"Mixed Sizes"**, **"N Item(s) Out of Stock"** — covered by F10, F2, F1.

## 6. Images
`audit/behaviour/`: `sbs_buy_nosize_{m,d}`, `sbs_nosize_click_m`, `sbs_mainsize_mixed_{m,d}`, `sbs_customize_nosize_{m,d}`,
`sbs_popup_edit_{m,d}`, `sbs_tier3to6_bundle_m`, `sbs_custompack_m`, `sbs_sizeguide_over_popup_{m,d}`. Raw crops in `audit/shots/behaviour/`.

## Notes for the lead (outside the widget)
- **After every Celeste pack add, a second `POST /cart/add.js` adds a $0 line** `{"items":[{"id":44925205282867,"quantity":1}]}`
  titled "Black" — not from `clx-pack` (it only posts FormData); looks like the cart's free-gift logic.
- **After an add the theme's bag router navigates to `/cart?view=halara`**; TC stays on the PDP and opens a drawer.
- **Applying FALLSALE can flip the free-shipping line** (Scrunch Singles ×2: "Ships Free" → "Add $11.08…"): the threshold is
  measured after the code; correct, but visible.
- **Harness artifact:** Celeste's capture modal keeps its Escape handler armed after `sweep()` hides it, so Escape runs
  `scrollTo(0, 0)`. Load Celeste pages with `&no_popup=1` (the capture suite's own opt-out) for keyboard tests.
