# UltraSculpt V8 — compact preset packs

Latest details update: both drafts now replace Our Offerings with the four product-detail accordions, correct free-shipping copy, consolidate fabric details and add cross-sell spacing. Mobile accordions directly follow the CTA, followed by V8's optional Circle card. See `../pdp-details-refresh/README.md` for this later approved scope and snapshots; earlier preservation audits describe their original phases.

V8 duplicates the current leggings-only V7 draft and replaces its repeated colour/fit pickers with a compact preset-pack builder. **V7 keeps its original gallery and per-pair selector. Later owner requests also update its prices, opening copy, benefit layout and offer/gift styling.** Both versions are in the same unpublished Shopify theme; switching product preview links does not require switching themes.

| Resource | Preserved V7 | New V8 |
|---|---|---|
| Product | 8055876124723 | 8056644894771 |
| Template | product.square-hero-v7.json | product.square-hero-v8.json |
| Handle | ultrasculpt-high-waisted-tummy-control-leggings-v7-0 | ultrasculpt-high-waisted-tummy-control-leggings-v8-0 |
| Product status | DRAFT | DRAFT |
| Shared theme | 147038044211 — UNPUBLISHED | 147038044211 — UNPUBLISHED |

Preview URLs are in ignored `access.private.json`. No live theme, V3 product, V6, fulfillment mapping or inventory setting is changed. The subsequent V7 refinement is confined to its main product opening, offers and gift styling; source and theme backups are in `v7-refinement-before/`. Theme name retains its original V7 label.

## What changed

- Twelve presets: four actual supplier pack compositions per tier, mapped to existing Shopify colour families. Editorial pack names do not imply best-seller sales evidence.
- Default colours already fill the bundle. The section starts with preset chips and the bundle grid. Choose Legging Sizes reveals shared fit controls; choosing another preset retains fit choices.
- Two pairs in one row; four in one evenly spaced row on mobile and desktop; six in two rows of three. Paid pairs precede free pairs internally; cards display only the side-walking image, colour, and size when selected. Pair headings, FREE badges and pencil icons were removed at the owner's request.
- Tap any photo to open a mobile bottom sheet or centered desktop dialog. It uses the existing colour-specific Shopify gallery, size, length, and staged colour edits.
- More/Less reveals the secondary swatches. Close/Escape/backdrop cancels; Save changes updates one pair. Apply to all confirms the colour, size and length before replacing all pairs.
- Independent selections survive switching offers. New tiers inherit the current shared fit. Customized assortments are labelled Custom colours.
- One price row, concise bundle-deal row, primary CTA, and delivery line follow the grid. The primary CTA reveals sizing first, then opens the draft bundle review after all pairs have valid fit selections. Existing delivery choices remain in a compact expandable panel; the ETA follows the original shipping calculation.

V7 and V8 offer pricing is **$64.95 / $114.95 / $159.95**, reflecting the owner's latest price revision for both versions. Gift unlocks, main desktop gallery structure, 62 product media, 96 product variants, original section ordering and non-main sections are inherited from V7. The approved existing black walking image is uploaded unchanged for V8 cards; no new product image is generated.

## Celeste Circle — V8 only

The owner requested an optional, unchecked-by-default membership row directly below the primary CTA, modelled on the supplied True Classic screenshot. Celeste Circle offers 15% off the selected bundle, free shipping/returns and 15% purchase credit back. Membership costs $0 today, with at least a 14-day trial; the first $14.95 monthly charge falls on the first calendar 6th on or after the trial ends. Every monthly payment becomes $14.95 store credit. Turning membership off restores every displayed bundle price and preserves colours and sizes. V7 has no membership UI or discount.

| Offer | Base bundle | Member bundle | Membership today | Subtotal today | Store credit earned |
|---|---:|---:|---:|---:|---:|
| Buy 1, Get 1 | $64.95 | $55.21 | $0 | $55.21 | $8.28 |
| Buy 2, Get 2 | $114.95 | $97.71 | $0 | $97.71 | $14.66 |
| Buy 3, Get 3 | $159.95 | $135.96 | $0 | $135.96 | $20.39 |

Amounts are rounded to cents; credit is calculated on the discounted leggings subtotal and is not deducted from today's payment. Billing uses New York calendar dates. A November 6 signup first bills December 6; a November 25 signup first bills January 6. Trial, first billing date, monthly amount, 1:1 monthly wallet funding, and cancellation terms are shown next to the selector and in the review. The previously requested 15% purchase credit and current-order discount remain separate from monthly wallet funding; the reference screenshot's different 20% future discount is not silently substituted. No subscription is created and no charge, credit issuance, or customer enrollment happens in this draft. Actual subscription billing, express enrollment consent, cancellation management, credit rules, returns policy and server-side bundle pricing need implementation before launch.

## Supplier verification limits

This is a **design preview**, not a ready-to-fulfill supplier integration. The product's inherited options remain in the draft to preserve the V7 comparison. Being available as a Shopify draft variant does not prove supplier inventory or fit equivalence.

- SINOPHANT two-pack is the plain-sided Basics model; the singles fallback is a different pocket model. Sizes are S–M, L–XL and XXL, with gaps by colour. No supplier-backed XS or 7/8 option is established.
- CHRLEISURE four-pack runs S–XXL; LZYVOO six-pack S–3XL. Neither has a length selector or 4XL.
- All supplier packs share one size. Custom colours/mixed fits need a separately verified singles route. Most single colours stop at XXL; 3XL/4XL were exposed only for Full Length Black.
- Wine/Burgundy in larger presets has no verified Wine single fallback. Red is not silently substituted.
- Carbon→Navy, Volcanic Ash→Grey, Hot Fudge→Brown, Evening Red→Wine/Burgundy and Grass Grey Green→Army Green are colour-family candidates. Photos, shades, fabric, pockets and fit have not been established as interchangeable across these brands.
- The supplied six-pack ASIN B0F1D3NGD9 selects 3 Black + Gray + Brown + Cassis despite its URL slug. The actual six-colour XL child is B0DHGBBJSZ.
- Stock checks are dated snapshots at Amazon's default delivery location, not a promise for every size/address.

Read `research/two-and-singles.json`, `research/four-and-six.json`, and `research/trueclassic-spec.md` for exact source labels, child ASINs and observed UI behavior. No pack is automatically routed to a supplier. Checkout remains V7's non-purchasing review gate until real bundle pricing and exact sourcing are validated.

## Rebuild and review

1. `python make_presets.py` normalizes observed supplier compositions.
2. `python build.py` rebuilds only V8 files under `after/` from the frozen V7 `before/` snapshot and `src/`.
3. Upload only filenames in `build-manifest.json` to theme 147038044211. Do not push an entire theme or modify the main theme.
4. Run `python qa_interactions.py` with the ignored preview access file. Store traffic must use CelesteQAbot. The QA routes block all cart writes.
5. Compare remote V7 checksums to `v7-preservation-checksums.json`, using the approved price and subsequent V7 refinement scopes documented in `price-and-preservation-audit.json` and `v7-refinement-audit.json`, and V8 checksums to `build-manifest.json`.

`before/` is the byte-exact V7 baseline before the latest price-only update. Switch to V7 to review its original per-pair selector with the updated opening and offer formatting. V8 remains based on the frozen source and does not inherit later V7 styles. Removing V8 is optional; it is isolated and unpublished.
