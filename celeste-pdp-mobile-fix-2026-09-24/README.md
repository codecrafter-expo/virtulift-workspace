# Celeste PDP mobile fixes — 2026-09-24

Staged on preview theme **145901649971** — "Cross-sell swatch fix - Sep 24 (preview only)".
LIVE theme is **145734172723** ("Copy of GS-style PDP build - Used Sep 17 - 20th"). Nothing here is published.

Preview: https://celestelamour.com/products/<handle>?preview_theme_id=145901649971

## Files changed (3)
| file | why |
|---|---|
| `snippets/celeste-pdp-new-styles.liquid` | mobile hero collapse — dead `.cl-active` gate |
| `sections/celeste-swatch-expander.liquid` | re-apply the swipe-strip class on resize / editor re-render |
| `sections/pdp-cross-sell-tabs.liquid` | cross-sell swatch row overflow + Halara parity |

`_original/` holds the byte-for-byte live versions; `*.diff` are unified diffs.

## 1. Mobile hero collapse
`celeste-pdp-new-styles.liquid:252` (inside `@media (max-width:1023px)`) read:

    .pdp-image-grid .pdp-media-item:not(.cl-active){display:none !important}

Nothing in the theme has set `.cl-active` on a media item since the old carousel was
replaced (see the note at `celeste-swatch-expander.liquid:235`). So on mobile EVERY
gallery item was `display:none !important`. The only thing keeping the hero alive was
the `.clx-gallery-fallback` rule in `celeste-swatch-expander.liquid`, applied by JS that
lives in the theme-global `scripts.js`.

Whenever that JS had not run for the current grid, the hero was 0px while the thumbnail
rail still rendered (it is styled by separate `.is-visible` rules). That is the reported
symptom. Verified in-browser: removing `clx-gallery-fallback` gave gridHeight 0 / 0
visible items; with it, 429px / 6 items.

Two ways the class goes missing:
1. Shopify theme editor re-renders one section via the Section Rendering API — the new
   grid has no class and `scripts.js` does not re-run.
2. A page loaded at desktop width then narrowed to mobile — `applySwipeStrip` listened
   only for `orientationchange`, never `resize`.

Fix: key the rule on `.is-visible` (Liquid-emitted, JS-maintained) so the gallery can
never be empty, keep the one-image-at-a-time look via a sibling rule while the strip
class is absent, and re-apply the strip class on `resize` and `shopify:section:load`.

## 2. Cross-sell swatch row (Halara parity)
Mobile card is 156px. 5 dots x 24px + 4 gaps = 136px, leaving 20px for a `+N` counter
that needed ~26px, so it started at x=158 against a card edge at x=172 and its text
wrapped to two lines ("+2" / "0").

Changes, measured against halara.com's own card component:
- mobile/tablet render 4 dots + a correctly-counted pill; desktop keeps 5 (new
  `swatch_limit_mobile` setting, default 4, capped at the desktop limit)
- one pill element with two numbers inside, swapped by breakpoint — the wrapper cannot
  be hidden by class because `hl-pdp-parity.css` forces `display:inline-flex !important`
  from an `#MainContent` selector that outranks any section-scoped rule
- breakpoint moved to 1023px to match `hl-pdp-parity.css`, which forces the card image
  to 156px up to 1023px while the section kept a 188px card until 768px
- gap 7px (Halara's `mr-1.75`); active dot uses an in-flow border + `inset 0 0 0 3px #fff`
  instead of `outline-offset:2px`, which drew outside the box and collided with the
  neighbouring dot
- row is `flex-wrap:nowrap` + `overflow-x:auto` with a hidden scrollbar, so no future
  settings combination can push content outside the card

Verified across all 35 cross-sell cards at 375 / 800 / 1280px: 0 rows overflow the card
or the product image, 0 rows clip.

## Not changed (needs your decision) — the missing promo pill
Two independent gates, both in `sections/shopdev-halara-legging-product-page-new.liquid`:
1. lines 19-28: `section.settings.offer_collection` is `leggings`; any product outside
   that collection has `mf_promo_text` forced to `''`. 0 of the 23 new drafts are in it.
2. lines 221-229 (mobile) / 936-946 (desktop): the only live pill markup sits INSIDE the
   `compare_at_price > price` branch. 13 of 23 drafts have a compare-at price, so 10
   would still show no pill after being added to `leggings`.

The dedicated `product_promo` block that carries "Buy 2, 10% Off | Buy 3, 20% Off" in
`templates/product.buy-2-get-1-free.json` is wrapped in `{% if false %}` at line 973 and
renders nothing at any breakpoint.

Also note the 23 drafts have `templateSuffix = vuori-with-true-classic`, not
`buy-2-get-1-free`.
