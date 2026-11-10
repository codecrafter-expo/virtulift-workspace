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

`v10-files-only.zip` contains 27 V10-specific files and one scoped update to `assets/sb-cart.js` in `theme-files/`, plus the checksum manifest and these instructions. This is a partial file-transfer package, not a complete Shopify theme ZIP. Do not use Upload theme or publish the draft theme.

All 28 packaged files match the draft theme's current MD5 checksums. Shared dependencies (including `layout/theme.liquid` and the cross-sell section) are excluded except `assets/sb-cart.js`. That file adds a guarded V10-only branch so customers remove an entire 2/4/6-pair bundle together; every other product retains the existing renderer. Its previous live MD5 was `aedb5b807acf3a37d0f788e35b489b28`. Compare before replacing it if the live file has changed. Images use the existing Shopify CDN references.

## Manual Shopify Admin steps

1. Open Online Store > Themes and choose Edit code for the existing current theme, ID `146022301747`. Confirm the ID before editing. Download a backup of that theme first.
2. Extract the ZIP locally. Add the files from `theme-files/assets/` and `theme-files/snippets/` at their exact relative paths. Review the narrow V10 branch in `assets/sb-cart.js` against its backup before updating that shared file. Then add `sections/clx-square-pdp-v10.liquid`, followed by `templates/product.square-hero-v10.json`. Keep all other shared files, settings, layout, and V7/V8 templates unchanged.
3. Check the files against `manifest.json`. If another V10 file appeared after this audit, compare it before overwriting.
4. The `v10-cart-20261110` checkout app version is already ACTIVE following the user's explicit approval on 10 November. Confirm it is still active before product publication. The previous app release is `delivery-dates-live-20261024`. The app change is restricted to exact V10 product ID `8057659490355`; unrelated checkout extension code was verified byte-identical. The V10 variants now have the required $64.95 unit base; don't replace them with the inherited $49.95 source price.
5. Open product `8057659490355`. Confirm the template is `square-hero-v10`. Only after the template, dependencies and pricing function are installed, change this product to Active and publish it to Online Store. Do not change inventory policy, fulfillment mappings, or other products.
6. Verify the product URL on mobile and desktop. In a fresh CelesteQAbot session, add 2/4/6 pairs and confirm actual Shopify subtotals of $64.95/$114.95/$159.95 with 1/2/3 genuinely free lines. Check colors, size, length, removal and re-add, and checkout without placing an order. Check all three cross-sell tabs; mobile cards should remain inset by 16px. Verify existing V3/V7/V8 pages are unaffected.

Expected public URL after publication: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0

## Cart implementation and remaining activation

The former review-only modal has been replaced with a real batched cart request. It requires explicit size and length, resolves every selected color to its actual variant, rejects unavailable items, prevents duplicate submissions, and verifies Shopify's price and free lines before opening the bag. A failed attempt removes only that newly created bundle and preserves existing cart items. The current USD storefront price display is enforced; other currencies are rejected before adding.

The server pricing Function validates complete V10 bundles and sets free lines to $0. Version `v10-cart-20261110` (`1202916360193`) is ACTIVE after explicit user approval, confirmed by a separate Shopify version-list read. The product remains DRAFT and a real bot-labelled add request returned HTTP 422, `Cannot find variant`. Therefore live Add to Cart/checkout is not yet verified and this package must not be described as a completed purchasing launch. See `../cart-validation/activation-status.json` for the exact current state.

## Validation and rollback

Bot-labelled browser QA passed at 320px, 393px and 1440px across all three cross-sell tabs. Mobile card widths remain 156px, desktop widths 188px, with no page overflow. Main gallery images were unchanged; no cart writes occurred.

The cart implementation separately passed 15 mocked client checks, 26 V10 Function tests, the existing 13 Function regression tests, and a compiled Function run. Bot-labelled browser testing at 393px and 1440px passed 132 checks across all three offers with mixed and all-black selections. Browser cart requests were mocked: this verifies UI/selection/removal behavior, not Shopify's actual applied price or server-rendered `/cart` reload. No orders were placed. See `../cart-validation/QA-SUMMARY.md`.

To roll back this isolated transfer, return V10 to DRAFT/unpublish it from Online Store first, then remove only newly added V10 files listed in the manifest. Restore `assets/sb-cart.js` from `../cart-validation/before/sb-cart.js` only after checking for intervening changes. Restore the prior checkout app version if this Function was released and no later app release has occurred. Original V10 variant prices are saved in `../cart-validation/product-prices-before.json`. Do not delete shared files or publish a different theme.
