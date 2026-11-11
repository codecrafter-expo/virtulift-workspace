# The V10 promo bar floated over the desktop page - fixed 2026-11-10

## What was wrong

`.clx-annc` is `position:fixed;top:var(--clx-hdr)` at EVERY width
(`snippets/clx-square-pdp-styles.liquid`), with `.clx-sqp{padding-top:var(--clx-annc)}`
making room for it. On a phone that is the intended pattern - the bar rides under the
fixed header and stays in view - and the owner signed it off.

From 1024px up the theme header changes shape. `.hl-ann`, the theme's own green ticker,
moves to `top:0` (0-40) and `.hl-hdr--ann` moves to `top:40px`, so the header occupies
40-154 and `body` is padded 154. `measureHeader()` reports `--clx-hdr = 154`, and the bar
is pinned there: a full-VIEWPORT-width green band hanging over the gallery and the info
column for the whole scroll - and jumping to 94 whenever the header collapses by 60px
(`.hl-hdr.is-up{transform:translateY(-60px)}`).

So the page carried two green bars, the theme's ticker (#244317) and V10's (#095946), and
the second one never went away.

This was NOT the `measureHeader` height-vs-bottom bug. V10 already carries the corrected
bottom-edge version; `--clx-hdr` was reporting 154 correctly. The bar simply should not
have been fixed at that width.

## The fix

In `snippets/clx-v10-palette.liquid`, whose selectors pin every rule to
`#shopify-section-{{ section.id }}.clx-v10.clx-sqp`:

    @media (min-width:1024px){
      <section-scoped> .clx-annc{position:static!important;top:auto!important;z-index:auto!important}
      <section-scoped>{padding-top:0!important}
    }

1024 is the header's own desktop breakpoint and what `clx-v10-gallery.js` already calls
`desktop`. Below it the page uses the phone layout, which is signed off - so tablet is
deliberately untouched.

Scoping matters here: `.clx-annc` and `.clx-sqp` are shared with
`sections/clx-square-pdp.liquid`, which dresses the LIVE V3/V2/square-hero PDPs. A bare
rule would have moved their banners too.

`clx-v10-gallery.js` is corrected with it. `measure()` reserved `--clx-hdr + --clx-annc`
for a bar that was floating there; now it asks whether the bar is actually fixed rather
than assuming it, so the sticky column does not start ~44px low, and it stays right if the
breakpoint ever moves.

## Verified - and actually observed this time

`verify_banner.py` scrolls the page and checks the bar MOVES, not just its computed style:

    desktop 1440 : position static, top 124 -> -776 (travelled 900px with the page),
                   section padding-top 0           => PASS
    phone 390    : position fixed, top 42 -> 42 (did not move),
                   section padding-top 31px        => PASS, phone unchanged

`desktop-after.png` is the top of the page at 1440: header, then the green bar in the flow
on one line, then the breadcrumb and the gallery.

Hashes: clx-v10-palette.liquid cefbfba4 -> 4f6df025, clx-v10-gallery.js 79f75247 -> 79ab8d28.

Note: product-page GETs return 200 for the QA bot. Only CART WRITES are being 429'd, so
page-level checks like this one can still be run.
