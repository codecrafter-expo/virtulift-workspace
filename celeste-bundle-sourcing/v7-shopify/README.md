# UltraSculpt V7 — V3 plus bundle offers

Created through authenticated Shopify Admin API on November 5, 2026.

- Product: `8055876124723`, **DRAFT**, `ultrasculpt-high-waisted-tummy-control-leggings-v7-0`.
- Template: `product.square-hero-v7.json`.
- Theme: `147038044211`, **UNPUBLISHED**, `ULTRASCULPT V7 - V3 plus offers - DRAFT`.
- Source product: `8021469331507`, template `square-hero-v3`, live theme `146022301747`.

[Open draft product](https://admin.shopify.com/store/5k20rb-1r/products/8055876124723)

[Open V7 theme editor](https://admin.shopify.com/store/5k20rb-1r/themes/147038044211/editor?previewPath=%2Fproducts%2Fultrasculpt-high-waisted-tummy-control-leggings-v7-0)

The private product preview URL is stored locally in `access.private.json` and is excluded from Git. For the shared draft product preview, use the `products_preview` path and preview key on **celestelamour.com**, with `preview_theme_id=147038044211`. The API's shopifypreview.com host ignored the theme parameter during QA and displayed the live theme's default template. Do not mistake that for the V7 design.

## Preserved from V3

The product description, option values, all 96 variants (including SKUs, prices and inventory policies), and all 62 media items in their existing order match V3. Product duplication is complete, not just queued. All 11 template sections stay in their original order. The 10 sections other than the main purchase section are exactly unchanged. Within the main section, gallery, top colour browser, rating, title, promise, body, benefits, fit/length controls and guides, delivery controls, lower content and styling are retained.

Live V3 section/template MD5 checksums were reread and matched the original snapshot after deployment. No V3 or MAIN theme writes occurred. No product publication, theme publication, inventory-policy edits, AutoDS edits, order creation or discount activation occurred.

## Isolated additions

| Offer | Total leggings | Displayed price | Comparison basis |
| --- | ---: | ---: | --- |
| Buy 1, Get 1 FREE | 2 | $109.99 | None |
| Buy 2, Get 2 FREE | 4 | $159 | $219.98 = two baseline offers |
| Buy 3, Get 3 FREE | 6 | $189 | $329.97 = three baseline offers |

Comparisons are explicitly against multiple $109.99 two-pair offers, not invented historical retail prices. Savings are $60.98 / 28% and $140.97 / 43% (rounded).

The module adds compact Resilia-style cards, a Fall & Holiday bundle header, transparent walking-legging artwork, selected-tier details, and three gift slots with blur and lock overlays. V3's existing two-card colour/gallery component repeats to accommodate 2, 4 or 6 independently coloured pairs. Size and length remain shared, just as in V3. All six original V3 colours and existing fit options remain unchanged; this build does not substitute the separate supplier palette from the local mockup.

Only competing purchase paths are disabled: old quantity-break snippet, duplicate buy button, express checkout and sticky purchase controls. The old $12.49 installment statement is removed because it does not describe these prices. V3's copied oversized section is split into V7-only include snippets to comply with Shopify's 256 KB limit. `include` deliberately preserves the source Liquid scope and output. A stale copied expanded variant matrix pointing at another product is omitted in V7; its own complete 96-variant ProductJson is authoritative.

## Draft checkout boundary

**This is a Shopify draft design, not a launched checkout offer.** The V7 variant prices still match V3 at $49.95. No active discount rule has been created for the proposed tier totals. The V7 purchase handler opens a clearly labelled bundle-review dialog and cannot post the bundle to the cart. Alternate main-product purchase paths are disabled. Do not publish this template with the current gate removed.

Before launch, implement and validate a server-side bundle discount scoped only to the V7 product. Required totals: 2 / 4 / 6 selected variants = $109.99 / $159 / $189 before shipping/tax. Validate mixed colours, same variants repeated, independent bundle IDs, quantity edits, incomplete sets, multiple sets, other products, currency/Markets handling, inventory/fulfillment mappings, refund handling and competing discounts. Client line-item properties must not grant arbitrary free merchandise. The existing live BOGO rule must remain unaffected. Then connect the reviewed variant IDs to a single cart-add request and verify cart + checkout totals before requesting publishing approval.

## Files and verification

- `before/`: current V3 source captured directly from Admin.
- `src/`: new isolated module files.
- `build.py`: deterministic source-preserving transformations and parity assertions.
- `after/`: the exact generated V7 deployment files. The PNG remains local/CDN under the repository's standing raster exclusion rule.
- `build-manifest.json`: hashes and section-preservation evidence.
- `shopify-audit.json`: IDs, status, parity checks and original checksums.
- `qa_preview.py`: bot-labelled, read-only interactive preview QA. Existing marketing overlays are suppressed only in the QA browser for screenshots, not in theme files.
- `check_routes.py`: preview routing investigation.

Run `python celeste-bundle-sourcing/v7-shopify/build.py` from the Desktop repo. Obtain fresh source from Admin before applying this to a changed V3. The cutout source is the previously approved `offer-v3-bundles/assets/leggings-model-cutout.png`; the deployed copy is `assets/clx-v7-leggings-cutout.png` in the V7 theme.

Rollback: leave V7 unpublished/draft. No live rollback is necessary. Do not delete or alter the original V3 assets.
