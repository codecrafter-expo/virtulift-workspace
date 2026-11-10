# V10 file transfer - 10 November 2026

The mobile cross-sell carousel now has 16px side padding and matching scroll padding. Its first product card stays inset when customers swipe back. This change is already installed in the existing unpublished theme.

## Current status

- Draft theme: `147038044211` (UNPUBLISHED).
- Existing live theme: `146022301747` (MAIN).
- V10 product: `8057659490355`, currently DRAFT.
- Product template suffix is already `square-hero-v10`.
- Live theme has no V10 files. No live files or publication settings were changed.
- Shopify's connector refused `themeFilesUpsert` targeting MAIN under its live-theme safety policy. It was not retried through another route.

## Package contents

`v10-files-only.zip` contains the 26 V10-specific files in `theme-files/`, plus the checksum manifest and these instructions. This is a partial file-transfer package, not a complete Shopify theme ZIP. Do not use Upload theme or publish the draft theme.

All 26 local files match the draft theme's current MD5 checksums. The 28 shared dependencies checked (including `layout/theme.liquid` and the cross-sell section) have identical hashes in draft and live. They are intentionally excluded from the package. Images use the existing Shopify CDN references in the files.

## Manual Shopify Admin steps

1. Open Online Store > Themes and choose Edit code for the existing current theme, ID `146022301747`. Confirm the ID before editing. Download a backup of that theme first.
2. Extract the ZIP locally. Add the files from `theme-files/assets/` and `theme-files/snippets/` at their exact relative paths. Then add `sections/clx-square-pdp-v10.liquid`, followed by `templates/product.square-hero-v10.json`. Keep all existing shared files, settings, layout, and V7/V8 templates unchanged.
3. Check the files against `manifest.json`. If another V10 file appeared after this audit, compare it before overwriting.
4. Open product `8057659490355`. Confirm the template is `square-hero-v10`. Only after the template and all dependencies exist in the live theme, change this product to Active and publish it to Online Store for public viewing. Do not change its inventory, variants, fulfillment mappings, or other products.
5. Verify the product URL on mobile and desktop. Check all three offers, bundle presets, individual pair controls, and all three cross-sell tabs. At mobile widths the first cross-sell card should start 16px from the edge after scrolling back. Verify existing V3/V7/V8 pages are unaffected.

Expected public URL after publication: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0

## Purchase behavior still requires implementation

The current V10 Add to Cart flow opens a bundle review modal. It does not add the selected bundle to Shopify cart. This package preserves that existing behavior. It is suitable for the requested public visual review, not a completed purchasing launch. Bundle pricing and cart/checkout integration still need to be implemented and validated before taking purchases through this page.

## Validation and rollback

Bot-labelled browser QA passed at 320px, 393px and 1440px across all three cross-sell tabs. Mobile card widths remain 156px, desktop widths 188px, with no page overflow. Main gallery images were unchanged; no cart writes occurred.

To roll back this isolated transfer, return V10 to DRAFT/unpublish it from Online Store first, then remove only the 26 files listed in the manifest if they were newly added by this transfer. Do not remove shared files or publish a different theme.
