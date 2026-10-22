# Desktop drawer — the bag renders as a right-hand drawer above 990px

**Built 2026-10-22. Nothing is published. The live theme was not written to.**

| | |
|---|---|
| Base (live, MAIN) | `146022301747` — "Sep 29 - wallet button in place of PLACE ORDER" |
| Staged on | `146566709299` — **"COPY FIXES from live Oct 21 (DO NOT PUBLISH)"** |
| Preview | https://celestelamour.com/cart?view=halara&preview_theme_id=146566709299 |
| Files changed | `assets/hl-bag.css`, `assets/hl-quick.css` — **CSS only**, both desktop-only |

Add something to the bag first or you land on the empty state:
`https://celestelamour.com/cart/44936958115891:2,44369658052659:1` then open the preview URL.

Staged on the Oct-21 sandbox because the shop is at the **20-theme cap**, so there was no slot to
duplicate live into. That sandbox's copies of both files were byte-identical to live before this
push, so the preview is live plus these two changes and nothing else. Say the word and it moves.

## Why one page is every product's cart

`snippets/hl-bag-router.liquid` sets `BAG_URL = /cart?view=halara` and intercepts every cart link
and bag toggle on the site **in the capture phase**, ahead of `gs-cart-drawer` and the theme header
script. Checked on three PDPs at 1440: every one navigates to `/cart?view=halara`, and no overlay
drawer exists in the DOM on any of them. So this page is the cart for all of them — styling it as a
drawer is what makes the drawer the cart everywhere, and there is no second surface to keep in step.

## What was wrong

The desktop block in `hl-bag.css` was a 1400px two-column page — items left, a 414px sticky summary
card right — written before the True Classic rebuild. Measured on live at 1440:

| | live | after |
|---|---|---|
| bag width | **1440px**, full bleed | **440px**, pinned right |
| Complete Your Fit card | **698 × 952px** | **198 × 327px** |
| quick-add sheet | **1440px**, images 720 × 900 | **440px**, images 220 × 275 |
| dead space below the rail | **329px** (footer reserve under a sticky footer) | 0 |
| footer | 414px sticky card, totals laid out twice | the TC bar, 440px, fixed |

Three separate faults, one cause:

1. **The summary-card rules re-ordered and re-styled a footer that is now the TC totals block**, so
   Total / Show Details / PROTECTED CHECKOUT were being laid out twice over.
2. **`.hl-bag .hl-cyf__item` is `flex: 0 0 calc((100% - 8px) / 2)`** — two cards across the rail at
   any width, which is the owner's call from Phase 27. On a 1404px rail that is a 698px card. The
   blown-up photographs were that rule meeting a full-page layout, not a broken image.
3. **The rail rules in the desktop block still named `.hl-rec*`**, which the rebuild renamed to
   `.hl-cyf__*`. Zero elements matched them, so none of them had done anything since.

## Why the fix is 40 lines

The whole TC build in `hl-bag.css` (from ~line 655) carries **no media query** — it *is* the design
at every width — and the only phone-only block is the 989px tightening pass at line 610. So the
drawer needs no reproduction of any of it: pin the shell to the right of the viewport at drawer
width and the bag renders exactly as it does on a phone, with 65px more room. The desktop block now
holds the shell, the two tightening rules restated, and the pre-existing modal/toast sizing.

**Z-index**: the scrim takes 1 and the panel 9, both below every layer the bag already stacks
(`.hl-mask` 10, `.hl-foot` 11, `.hl-hdr` 60, `.hl-sheet` 70, `.hl-confirm` 80, `.hl-toast` 90).
Show Details still dims the items behind its panel exactly as on a phone. **No existing z-index moved.**

**Specificity**: `hl-header.liquid`'s `<style>` and `hl-bag.liquid`'s trailing `<style>` both render
*after* `hl-bag.css`, so a tie goes to them. Every contended rule is qualified with
`body:has(hl-bag)` — the theme's own qualifier for this page — and carries enough weight to win
whatever the source order: `.hl-hdr.is-up` (0,2,0) < `body:has(hl-bag) .hl-hdr.hl-hdr--bag` (0,2,2);
`#MainContent:has(hl-bag)` (1,0,1) < `body:has(hl-bag) #MainContent` (1,0,2).

## The quick-add sheet — pre-existing, fixed in the same pass

The `+` on a Complete Your Fit card is only reachable from the bag, and it was opening at the full
width of the window. `.hl-qk[open] { inset: 0; width: 100% }` is the TC bottom-sheet spec, measured
at 375px and written with **no media query**, so it also overrode the centred `max-width: 560px`
modal already in that file at line 33, at every screen size. On a 1440px window each paired gallery
image came out 720 × 900.

**Verified pre-existing**: live renders it the same way today. The sheet now opens *inside* the
drawer — 440px, under the header bar — which is where True Classic open theirs. Only the sheet's box
moves; every measured number inside it is untouched.

## Verified on the staged theme

`Shopify.theme.id` asserted in the same call as every measurement. All traffic tagged `CelesteQAbot`.

| | 1024 | 1440 | 1920 | 390 (phone) |
|---|---|---|---|---|
| panel | 440 × 754, fixed right | 440 × 854 | 440 × 1034 | **static, 390 — unchanged** |
| header seam | 0px | 0px | 0px | unchanged |
| footer | fixed, 440 | fixed, 440 | fixed, 440 | fixed, 390 — unchanged |
| CYF card | 198 × 327 | 198 × 327 | 198 × 327 | **173 × 296 — unchanged** |
| page scroll | 0 | 0 | 0 | 66 — unchanged |
| JS errors | none | none | none | none |

States checked at 1440: **empty** (renders in the panel, no footer, as designed), **two products /
three lines** (panel scrolls 191px, footer fixed), **Show Details** (footer grows 216 → 272 in
place, no mask — matches the phone), **rail arrows** (one card per press, 0 → 206), **quick-add**
(opens at 440px, does not navigate, path stays `/cart`).

The `.hl-sheet` change-variant modal keeps its existing centred desktop sizing. Nothing in the TC row
renders a trigger for it any more, so it is unreachable either way — left alone rather than deleted.

## Known limit, deliberately not changed

**768–989px still gets the old full-width page**, Complete Your Fit cards and all (473 × 671 at
989px). 990px is the theme's own breakpoint, not one introduced here, and lowering it would change
the tablet layout — outside what was asked for. Changing `990` to `768` in both files is the whole
job if you want that band to match.

The scrim is **not clickable to close** — that would be JS, and this pass is CSS only. The X in the
drawer header closes as it always did.

## Rollback

```bash
python push_desktop_drawer.py 146566709299 --restore   # writes live's copy of both files back
```

`push_desktop_drawer.py` refuses any theme whose role is not `unpublished`, and refuses a target
whose copy of either file is not live's, not this build's, and carries no desktop-drawer marker —
so it cannot quietly bury someone else's edit. Publishing is the owner's action, by hand, in the
Shopify admin.
