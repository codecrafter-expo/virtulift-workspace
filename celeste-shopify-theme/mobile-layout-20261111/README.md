# Celeste mobile product layout — November 11, 2026

**Superseded and rolled back November 11:** the user corrected the reference URL and requested a separate v2.0 product. This draft's original layout and product template have been restored byte-for-byte from MAIN. Four new files remain inactive because the Shopify connector blocked deletion. Use `../packs-v2-20261111/` for the current isolated draft; the historical build below is not the current deployment.

Review theme: **Celeste Mobile Layout - Nov 11 DRAFT**, ID `147191726131`, UNPUBLISHED.

[Preview the product](https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=147191726131)

Scope: the mobile layout of `ultrasculpt-high-rise-pocket-legging-packs` below 768px. The new theme is a fresh duplicate of MAIN `146022301747`. No product assignment, price, inventory, live theme, or other draft was changed.

The layout follows the inspected True Classic long-sleeve pack page: announcement/header, category/style rail, gallery before title, length dropdown, size and quantity choices, preset buttons, visible six-item grid, price/offer/CTA/delivery, cross-sells, compact reassurance, editorial image and introduction, large accordions, style comparison, horizontal recommendations, and reviews. Celeste products, images, branding, offers and 30-day returns are retained. No competitor media, customer counts, membership offer, or 100-day guarantee is copied.

## Implementation

`before/` is the live snapshot read through Shopify Admin; `src/` contains the new Liquid/CSS/JS. Run `python celeste-shopify-theme/mobile-layout-20261111/build.py` from Desktop to reproduce `after/` and `build-manifest.json`.

Six theme files are deployed. The product template references an isolated `clx-pack-mobile-review` snippet. Presets retain their native pricing/form logic; their contents are visible on mobile. Editing a slot converts that preset into the existing custom-bundle state. No custom cart implementation was added. The layout script moves existing nodes and restores their original positions across the mobile breakpoint. All visual overrides are product-scoped and mobile-only.

Shopify Admin theme-file upload must explicitly target `147191726131` after checking role UNPUBLISHED. Do not upload this folder to MAIN. Publishing is not authorized. Rollback: stop using this preview, or restore `before/layout/theme.liquid` and `before/templates/product.tc-pack.json` to this draft only; new assets then become unreferenced.

## Verification

- Responsive browser inspection at 320, 375, 390 and 430px: no horizontal page overflow, title below gallery, 24px title, all six slots visible. At 1440px the original desktop preset layout returns; returning to mobile restores the six-slot grid.
- `qa-browser.js` was executed in the bot-labelled draft Chrome tab through `evaluate_script`. `qa-interactions.json` records all 14 checks passing: tier switching, All Black, editor save/Escape, length synchronization, shared size, six-variant form payload, Liquid rendering, overflow, accordion opening, and draft identity.
- The cart request was intercepted in-page and answered with a synthetic 422; it did not reach Shopify. Checkout and discount application were not tested.
- Screenshots were visually inspected for opening, bundle, editor, reassurance, story and accordion views. Every Celeste test request uses the CelesteQAbot UA marker.
- `deployment-verification.json` confirms the theme is unpublished, deployed hashes match the build manifest, and all six sampled live source files match their pre-build hashes.
- No errors were observed in the new layout code. One third-party `clarity.js` error about `sequence` was observed during QA; it did not prevent the tested interactions.

The Python browser-launch attempt did not start successfully in this environment; the recorded verification uses the connected Chrome browser instead. Existing review content and data remain in their native component; no review data was invented to reproduce the competitor's histogram.
