# Desktop banner: RESOLVED 2026-11-10

> Fixed and verified. See `banner-desktop-20261110/NOTES.md` for what shipped.
> The analysis below stands, with one correction: the breakpoint used was
> **1024**, not the 768 proposed here - 1024 is the header's own desktop
> breakpoint, and below it the page uses the signed-off phone layout.
> The fix went into `clx-v10-palette.liquid`, which is section-scoped, so the
> shared snippet was never touched and V3 was never at risk.

Date: 2026-11-10. Written at a usage limit, before any edit was made.

## What is wrong

`snippets/clx-square-pdp-styles.liquid` line 98 styles the promo bar:

    .clx-annc{position:fixed;top:var(--clx-hdr,0px);left:0;right:0;z-index:60;...}

with the section compensating for the lost flow space:

    .clx-sqp{padding-top:var(--clx-annc,44px)}

`position:fixed` applies at EVERY width - there is no media query confining it to phones.
The only width-specific banner rules are cosmetic: `max-width:420px` (font size) and
`min-width:768px` (`.clx-annc__msg{font-size:15px}`).

On a phone this is the intended pattern: the bar rides under the fixed header and stays in
view while the thumb scrolls. On a desktop window the same rule pins a full-VIEWPORT-width
green band at a fixed y and leaves it there while the page scrolls, so it floats over the
gallery and the info column - the band cutting the page in half. The section's padding-top
reserves space at the top of the section, but the bar is positioned against the viewport,
not the section, so the two part company as soon as the page moves.

This is NOT the old `measureHeader` height-vs-bottom bug. V10 already carries the corrected
version (`getBoundingClientRect().bottom`, in `snippets/clx-v10-source-part-2.liquid`), and
`--clx-hdr` is not even consumed by any CSS - only by `assets/clx-v10-gallery.js` for the
sticky gallery offset. The earlier "something is setting --clx-hdr too large" hypothesis was
wrong; the variable is doing its job.

## The fix, not yet applied

    /* desktop and tablet: the bar belongs in the flow, not over the page */
    @media (min-width:768px){
      .clx-annc{position:static;top:auto;z-index:auto}
      .clx-sqp{padding-top:0}
    }

768px is the right edge: the owner said mobile is already good and not to touch it, and the
theme's desktop breakpoint for widths is 768 (Tailwind `lg:` is configured at 768 here).

## Why it was not applied

`snippets/clx-square-pdp-styles.liquid` is rendered by BOTH sections:

  - `sections/clx-square-pdp-v10.liquid`  (V10, the product being worked on)
  - `sections/clx-square-pdp.liquid`      (V3/V2/square-hero - LIVE and signed off)

So the rule above lands on the live V3 PDP as well as V10. Before pushing it, either:

  (a) scope it to V10 only - prefix with the V10 section wrapper, e.g.
      `.clx-v10 .clx-annc` / `.clx-v10.clx-sqp`, the way `snippets/clx-v10-palette.liquid`
      already scopes its override; or
  (b) decide deliberately that V3's desktop banner should change too, and verify V3's
      desktop rendering after the push.

(a) is the safe default. Do not push this blind - the snippet is 57KB of shared live CSS.

## Also still open

  - The free-pair badge (`BUY n, GET n FREE` in red, Remove bundle on every row) is LIVE on
    `assets/sb-cart.js` (md5 27cd04f64d3ccc30d4dcb6636710b224, hash-verified on the theme)
    but was NEVER SEEN RENDERED - all three tiers returned HTTP 429 to the QA bot.
  - The owner's last instruction was cut off mid-sentence: "please keep the Remove Bundle .
    and ensure that" - the rest is unknown.
