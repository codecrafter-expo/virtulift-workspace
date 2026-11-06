# UltraSculpt V10 — V7 clone without the offer comparison section

Created November 6, 2026 at the owner's request. Shopify product `8057659490355` is a DRAFT named **UltraSculpt High-Waisted Tummy Control Leggings V10.0**, handle `ultrasculpt-high-waisted-tummy-control-leggings-v10-0`, assigned template `square-hero-v10`.

The product and template live in the same unpublished theme as V7/V8: `147038044211`. No existing product, V7/V8 file, or live theme was changed.

## Change

The entire pictured section is absent from the V10 DOM: Bundle & Save header, all three comparison cards, their expanded contents, and Gifts Unlocked. This is a structural removal, not a CSS hide.

The remainder of V7 is preserved: header and opening, gallery, product copy, colour instruction box, premade colour choices, individual pair cards, native shared size/length controls, delivery, CTA, four detail accordions, service/payment sections and cross-sell.

With no replacement bundle chosen by the owner, V10 retains V7's initial selection: **Buy 2, Get 2 Free — four leggings for $114.95**. `config.json.fixed_tier` controls this fixed selection. Removing the tier chooser does not silently change the bundle to two or six pairs.

The existing draft-only review behaviour is preserved. No purchase, checkout, subscription or fulfillment integration was enabled.

## Build and isolation

`before/` contains the 22 V7 text files copied only after verifying their checksums against the Shopify Admin theme. `build.py` produces independent V10-named files in `after/`. V10 has its own section, template, styles, scripts and snippets. Shared theme components and existing image URLs remain shared, as in a normal Shopify template duplicate.

The V10 controller initializes the fixed bundle without an offer host. Palette/opening styles and portrait configuration remain available outside the removed section, allowing the original galleries and presets to keep working.

Rebuild: `python celeste-bundle-sourcing/v10-shopify/build.py`. Browser QA: `python celeste-bundle-sourcing/v10-shopify/qa_v10.py`, with the private preview URL in ignored `access.private.json`.

## Verification evidence

- `product-verification.json`: duplicate operation COMPLETE; all 96 variant definitions, 62 media items, options, description, vendor, product type and tags preserved.
- `v7-preservation.json` and `deployment-verification.json`: V7 pre/post hashes unchanged; all 22 V10 files match the local build; theme remains UNPUBLISHED.
- `qa-summary.json`: bot-labelled browser checks and responsive evidence; screenshots are local in ignored `qa/`.

All cart/checkout writes are blocked during QA. No publication or AutoDS changes are authorized by this build.

## Rollback

V7 remains the untouched fallback. V10's files and product are isolated; do not restore V10 files over V7. If a V10 revision is needed, rebuild only this directory and update only filenames containing `v10` in the existing unpublished theme.
