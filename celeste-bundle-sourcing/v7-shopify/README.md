# UltraSculpt V7 — V3 plus bundle offers

Created through authenticated Shopify Admin API on November 5, 2026. Portrait-source and pricing revision verified November 6, 2026.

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

| Offer | Total leggings | Displayed price | Proposed bundle value |
| --- | ---: | ---: | --- |
| Buy 1, Get 1 FREE | 2 | $64.95 | $129.90 |
| Buy 2, Get 2 FREE | 4 | $119.95 | $259.80 |
| Buy 3, Get 3 FREE | 6 | $169.95 | $389.70 |

The user approved this lower price ladder. Proposed bundle values use $64.95 per pair and are explicitly labelled as proposed values, not previous selling prices. Do not present them as verified historical discounts. The larger bundles save $9.95 and $24.90 compared with buying two or three $64.95 two-pair offers.

Estimated contribution at the approved assumptions is -$15.55 / $7.05 / $26.05, respectively: $25 / $50 / $75 product cost, $50 CAC, 3% + $0.30 payment fees, a 5% revenue return allowance, and $0 / $3 / $5 handling allowances. These are planning estimates, not guaranteed net profits; the user accepted the lower-priced ladder despite the earlier profit target.

The module adds compact Resilia-style cards, a Fall & Holiday bundle header, transparent walking-legging artwork, selected-tier details, and gift slots with blur and lock overlays. V3's existing two-card colour/gallery component repeats to accommodate 2, 4 or 6 independently coloured pairs. Size and length remain shared, just as in V3. All six original V3 colours and existing fit options remain unchanged; this build does not substitute the separate supplier palette from the local mockup.

The final November 6 revision uses the user-requested Resilia palette: dark teal `#095946`, bright teal `#009370`, mint `rgba(15,174,135,.15)` and red `#e22929` free-item labels. These overrides are scoped to the main product section above cross-sell. Product swatches and all non-main sections remain unchanged. The reference was inspected at mobile and desktop sizes: https://resilia.shop/products/oregano-otp . The store's existing DM Sans is used with the reference's compact type hierarchy; Resilia's Satoshi font is not copied.

Offer cards omit paid/free artwork captions and total-pair captions. Current and comparison prices have matching sizes but bold versus regular weights. Buy 2 expands to a compact free-gift row; Buy 3 expands to a paid-item summary, PLUS FREE GIFTS divider, free leggings and standard shipping. The one-row Fall Sale header labels the comparison as **bundle value**, with a title explaining the $64.95-per-pair basis. The long proposed-value paragraph and visible V7 draft notice are removed; the purchase review dialog still clearly explains the draft checkout restriction.

Gifts Unlocked has four compact slots in one row: permanently unlocked FREE Shipping, then free pairs 1, 2 and 3. Additional pairs retain the blurred content and lock overlay until their tier is selected. Shipping displays a $0.00 charge; each pair displays the proposed $64.95 value. Expanded offer details total the proposed free-pair value ($129.90 / $194.85). No unverified former shipping fee is invented. The delivery row uses dashed separators, a teal dot and a dynamic weekday/month/day from the existing shipping-delay settings. Add To Cart uses the selected offer total and comparison value in a rounded capsule, plus an arrow.

The separate V6 draft also received scoped offer typography, tier-3 summary styling, a compact sale header, and the delivery/CTA treatment. Its $109.99 / $159 / $189 prices, 2/3/4 leggings and shorts/flared gift composition are preserved. No invented comparison prices were added to V6. Its existing `pricingLive: false` gate and cart implementation are unchanged. See `v6-reference-update/` for exact original and revised files and rollback checksums.

Only competing purchase paths are disabled: old quantity-break snippet, duplicate buy button, express checkout and sticky purchase controls. The old $12.49 installment statement is removed because it does not describe these prices. V3's copied oversized section is split into V7-only include snippets to comply with Shopify's 256 KB limit. `include` deliberately preserves the source Liquid scope and output. A stale copied expanded variant matrix pointing at another product is omitted in V7; its own complete 96-variant ProductJson is authoritative.

## Draft checkout boundary

**This is a Shopify draft design, not a launched checkout offer.** The V7 variant prices still match V3 at $49.95. No active discount rule has been created for the proposed tier totals. The V7 purchase handler opens a clearly labelled bundle-review dialog and cannot post the bundle to the cart. Alternate main-product purchase paths are disabled. Do not publish this template with the current gate removed.

Free standard shipping is displayed for all three V7 offers as requested. Before launch, validate an actual shipping rule that covers the $64.95 tier too; inherited general-store content mentions a $75 threshold. This gift-module revision does not change shipping profiles, live rules, or other original V3 sections.

Before launch, implement and validate server-side bundle pricing scoped only to the V7 product. Required totals: 2 / 4 / 6 selected variants = $64.95 / $119.95 / $169.95 before shipping/tax. Validate mixed colours, same variants repeated, independent bundle IDs, quantity edits, incomplete sets, multiple sets, other products, currency/Markets handling, inventory/fulfillment mappings, refund handling and competing discounts. Client line-item properties must not grant arbitrary free merchandise. The existing live BOGO rule must remain unaffected. Then connect the reviewed variant IDs to a single cart-add request and verify cart + checkout totals before requesting publishing approval.

## Portrait images and original layout

The final revision preserves V3's original two-column desktop image grid. It does not add a single-image carousel or a vertical thumbnail sidebar. Only the desktop image sources and natural portrait sizing are replaced. The existing media panel uses bottom-aware sticky positioning so its final rows remain visible beside the longer purchase form. Mobile restores the original V3 image sources and native gallery controls.

All 62 desktop images across all six colours reuse existing Shopify-hosted portraits without image editing. `native-gallery.json` records the exact URLs, matching media alt text, dimensions and downloaded SHA-256 hashes. These were reconciled with the established `celeste-black-recreate/gallery-complete-20261014/gallery-manifest.json`, including the original black references, feature callouts, poses and ordering. The deployed configuration contains no newly generated portrait assets. The original native gallery's visible-item limit is retained.

Verification passed 12 offer/viewport combinations at 320, 390, 768 and 1440 pixels, all six colour galleries, all 62 source mappings, and desktop scrolling at 1024, 1440 and 1920 pixels. The purchase button opens the $119.95 draft review with no cart writes. No JavaScript page errors were observed. See `verification.json` and the API readback in `deployment-checksums.json`.

## Files and verification

- `before/`: current V3 source captured directly from Admin.
- `src/`: new isolated module files.
- `build.py`: deterministic source-preserving transformations and parity assertions.
- `after/`: the exact generated V7 deployment files. The PNG remains local/CDN under the repository's standing raster exclusion rule.
- `build-manifest.json`: hashes and section-preservation evidence.
- `shopify-audit.json`: IDs, status, parity checks and original checksums.
- `native-gallery.json`: all 62 existing portrait sources and file hashes; `download_gallery.py` can retrieve them for source verification.
- `qa_preview.py`: bot-labelled, read-only interactive preview QA. Existing marketing overlays are suppressed only in the QA browser for screenshots, not in theme files.
- `qa_finish.py`: mobile/desktop V6 and V7 presentation checks, including V6's fully configured entry-tier pricing gate, without cart writes.
- `capture_comparison.py` and `capture_final.py`: reference and finished-draft captures. Private preview URLs stay in ignored local configuration files.
- `completion-report.md`: final scope, checks, local screenshots and remaining launch dependencies.
- `check_routes.py`: preview routing investigation.

Run `python celeste-bundle-sourcing/v7-shopify/build.py` from the Desktop repo. Obtain fresh source from Admin before applying this to a changed V3. The cutout source is the previously approved `offer-v3-bundles/assets/leggings-model-cutout.png`; the deployed copy is `assets/clx-v7-leggings-cutout.png` in the V7 theme.

Rollback: leave V7 unpublished/draft. No live rollback is necessary. Do not delete or alter the original V3 assets.
