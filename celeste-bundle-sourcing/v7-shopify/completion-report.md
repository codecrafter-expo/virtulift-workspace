# November 6 draft presentation completion

The unfinished presentation refinements are implemented in the unpublished V7 and V6 themes. No live theme, product, inventory, discount, shipping rule or order was changed.

## V7

- Preserved all 62 original Shopify portrait references and the V3 two-column desktop grid with bottom-aware sticky positioning.
- Kept $64.95 / $119.95 / $169.95 for 2 / 4 / 6 pairs.
- Applied Resilia teal/mint above cross-sell, with scoped selectors that also override inherited theme button colours.
- Removed redundant paid/free and total-pair captions.
- Aligned current/comparison prices and bold/regular type hierarchy.
- Compact Buy 2 expansion; fuller Buy 3 summary with PLUS FREE GIFTS and shipping.
- One-row Fall Sale header with concise bundle-value identification.
- Four Gifts Unlocked slots: always-free shipping plus three individually unlocking free pairs.
- Dashed delivery row with dynamic date; Add To Cart with price capsule and arrow.
- Removed the visible V7 draft paragraph. Review dialog and no-cart guard remain.

## V6

- Scoped changes to three V6-only module files; shared V3 section and V6 template unchanged.
- Preserved existing prices, gifts, images, variants and fulfillment selections.
- Removed redundant offer artwork/quantity captions, refined typography and teal offer styling.
- Kept compact gift-only middle-tier details and fuller third-tier PLUS FREE GIFTS structure.
- Added a compact sale header and dynamic delivery row from the host's existing delay/cutoff settings.
- Restyled Add To Cart with the selected price capsule; no unsupported comparison price added.
- Original cart handler is byte-preserved, including the `pricingLive` gate.

## Validation and evidence

See `verification.json`, `presentation-verification.json` and both `deployment-checksums.json` files for actual test and API-readback results. Live V3 section/template checksums match the original snapshot. Every automated store request is labelled CelesteQAbot.

Local screenshots (excluded from Git by the standing raster rule):

- `qa/comparison/resilia-mobile-section.png`, `resilia-desktop-section.png`
- `qa/comparison/v6-mobile-section.png`, `v6-desktop-section.png` (before)
- `qa/comparison/v7-mobile-final.png`, `v7-desktop-final.png`
- `qa/comparison/v6-mobile-final.png`, `v6-desktop-final.png`
- `qa/comparison/v6-mobile-delivery-final.png`, `v7-mobile-delivery-final.png`

## Launch boundary

This completes presentation work, not a checkout launch. Both products remain DRAFT and themes UNPUBLISHED. The server-side bundle-price mechanism, real shipping eligibility and checkout totals still need implementation/validation before launch. Existing safeguards intentionally prevent incorrect cart pricing. Nothing here authorizes publication or removes those safeguards.

Rollback V6 by restoring only the three corresponding files from `v6-reference-update/before/` to theme 146906644531. V7 remains isolated in theme 147038044211; prior commits contain its earlier presentation. Never restore these files to the live V3 theme.
