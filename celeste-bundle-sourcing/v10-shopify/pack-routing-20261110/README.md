# V10 fixed Amazon packs — mapping and installation handoff

Prepared November 10, 2026. **12 preset packs, 56 exact size-specific Amazon child ASINs.**

The merchant selected **fixed supplier packs only**, with **the current live cart appearance preserved**. One purchase must produce **one ordinary Shopify pack line at quantity 1**, mapped to **one Amazon pack at supplier buy quantity 1**. The physical garment count is 2, 4 or 6. The cart may render those garments as separate display rows, but they must not become separate Shopify cart/order lines. Do not use Shopify Bundles/component expansion and do not map each of six garment lines to a six-pack.

**V10 is already LIVE:** product `8057659490355` is ACTIVE, uses template `square-hero-v10`, and is served by MAIN theme `146022301747`. Current page: https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0 . Do not recreate, reassign or republish this product, and do not publish the whole draft theme. This package updates the handoff for the existing live page; it has not deployed the new pack route.

## Customer cart and fulfillment contract

| Surface | Required result |
|---|---|
| Storefront cart | Preserve the current 2/4/6 garment rows, photos, titles, colour/size/length presentation, alternating paid/FREE appearance, badges, borders, totals, upsell and free-shipping layout. |
| Shopify cart data | One real pack variant, quantity 1. `_clx_pack_view` describes display-only garment rows; it must not create extra cart lines. |
| Remove bundle | Every display row removes its real parent pack line by key. Other packs and unrelated items remain intact. |
| Cart count | Show physical garment count, including quantity multiplication; do not change the underlying quantity-one pack. |
| Shopify order / AutoDS | One pack item mapped to the exact supplier child ASIN, buy quantity 1. AutoDS ingestion remains unverified until connection and readback. |
| Hosted Shopify checkout | One real pack line with descriptive contents. Six native checkout rows are not promised; that requires a separate checkout extension or feature. |

The existing paid-row allocation is retained: $64.95; $57.48 + $57.47; or $53.32 + $53.32 + $53.31, alternating with FREE rows. Display allocations must sum to the actual server-side pack price. Preserve literal supplier size terms, especially Small-Medium and Large-X-Large for the two-pack.

## Completed

- Refreshed all 12 Amazon preset catalogs. All 12 Leafigure size children and eight representative four/six-pack children were opened individually; the remaining 36 four/six-pack children were verified in current variation catalogs.
- Created three separate **DRAFT** Shopify products, with exact supplier Color/Size options, 56 unique SKUs, final whole-pack prices and supplier child metadata. Read back all 56 SKU/ASIN links. Inventory is tracked and DENY; no fabricated stock was added.
- Prepared a workbook, exact-size mapping CSV and AutoDS Untracked Products CSV with real Shopify product IDs and SKUs.
- Prepared isolated fixed-pack picker/cart code and tests. It retains the current gallery and offer layout, removes arbitrary color customization and unsupported length choices, and uses literal supplier sizes. Production routing is disabled pending connection and deployment.
- Inspected the actual MAIN-theme V10 cart at all three tiers on mobile and desktop. The live baseline currently has 2/4/6 real component lines and correct totals; screenshots and machine-readable evidence are in `live-cart-reference/`.
- Added a scoped cart presentation adapter based on the freshly read MAIN `sb-cart.js`. The eight-file V10 UI patch plus this one shared cart file is a nine-file handoff. The shared cart CSS is unchanged, and the adapter targets only the three new pack product IDs.

## Current limits — not live fulfillment

AutoDS's Untracked Products filter returned no V10 products during this run. No new AutoDS connection was saved. Auto Order, Stock Monitoring and Price Monitoring were not enabled. No purchase or order was placed.

The live V10 product/cart remains unchanged by this mapping task. It still creates separate garment lines until the staged fixed-pack route and display adapter are installed together and activated. The latest request is an updated ZIP and Claude Code prompt, not a remote deployment in this run. Use the user's authorized Claude Code deployment workflow for the eventual scoped installation; never bypass a tool restriction or publish the whole draft theme.

## Shopify pack products

| Offer | Whole-pack price | Product ID | Variants | Shopify admin |
|---|---:|---|---:|---|
| Buy 1 Get 1 Free / 2 pairs | $64.95 | 8063828328499 | 12 | https://admin.shopify.com/store/5k20rb-1r/products/8063828328499 |
| Buy 2 Get 2 Free / 4 pairs | $114.95 | 8063827378227 | 20 | https://admin.shopify.com/store/5k20rb-1r/products/8063827378227 |
| Buy 3 Get 3 Free / 6 pairs | $159.95 | 8063827443763 | 24 | https://admin.shopify.com/store/5k20rb-1r/products/8063827443763 |

The new products are ordinary pack products (`requiresComponents=false`), not duplicates of the original 96 individual V10 variants. The original V10 product is 8057659490355. V7/V8 are untouched.

## Files to use

1. **V10-AMAZON-PACK-MAP.xlsx** — Read Me, 12 Bundles, compact 2/4/6 Pair Map tabs, and Exact Size Links; clickable source URLs and real Shopify IDs.
2. **SIZE-SPECIFIC-MAPPING.csv** — authoritative 56-row handoff. Pick the exact preset and literal supplier size, then copy its BuyID.
3. **AUTODS-CONNECT-PENDING-DO-NOT-UPLOAD.csv** — exact AutoDS Untracked Products columns: `ProductId,BuyId,Supplier,SupplierRegion,VariantSKU`. It is prepared, not imported. Inspect defaults and sync first.
4. **BUNDLE-OVERVIEW.csv** — human-readable 12-preset overview. Its links are examples at a particular size; use the size-specific file for fulfillment.
5. **CLAUDE-INSTALL-PROMPT.md** — scoped connection/deployment/validation handoff.
6. **shopify/readback.json** — independent Shopify metadata readback. **shopify/created-*-pack.json** records product and variant IDs.
7. **staged/** and **staged-ui/** — resolver and UI/cart implementation; disabled configuration is intentionally not deploy-ready.
8. **staged-cart/** — display-only cart adapter, tests, build script and `build/assets/sb-cart.js`; the ninth scoped theme file. It preserves existing shared CSS and legacy cart behavior.
9. **live-cart-reference/** — fresh MAIN source, actual mobile/desktop cart screenshots, `live-inspection.json` and cart image references. Rebase against current MAIN, not an older `after/` snapshot.

## Exact source and fit rules

- **Two-pack: Leafigure**, replacing the old plain-sided SINOPHANT source. All four mixes exist in Small-Medium, Large-X-Large and XX-Large. Use Regular (ankle) only. The supplier chart shows a 26–26.5 inch inseam. Do not present separate S/M or L/XL garment choices as if they were distinct supplier sizes.
- **Four-pack: CHRLEISURE**: Small, Medium, Large, X-Large, XX-Large. No XS, 3XL or 4XL source option verified.
- **Six-pack: LZYVOO**: Small, Medium, Large, X-Large, XX-Large, 3X-Large. No XS or 4XL source option verified.
- Four/six suppliers expose no selectable length variation. Remove the 7/8-versus-Full selector for this pack path; do not guess inseams.
- All pieces in a supplier pack share one size. No mixed-size or edited-color orders can retain a preset ASIN.
- Store labels are a color-family crosswalk: Carbon→Navy, Volcanic Ash→Grey/Gray, Evening Red→Wine/Burgundy, Grass Grey Green→Army Green, Hot Fudge→Brown. Existing photos do not establish exact shade, fabric or fit equivalence. Display literal supplier color names for fixed packs and review imagery/content before launch.
- Original six-pack link B0F1D3NGD9 selects a different Cassis mix. All Colours XL uses **B0DHGBBJSZ**.
- **Rich Mix four-pack Large / B0HKMVL47L** showed December 12–27 delivery (fastest December 10–24) in the observed destination. Do not retain the existing short delivery promise for it without a fresh destination check.

## AutoDS installation

1. Find the three exact Shopify product IDs in AutoDS Untracked Products. Do not match by a similarly named V7/V10 product. If absent, use the supported Shopify product sync process; do not recreate the pack products.
2. Keep monitoring and Auto Order OFF during connection. The connection CSV is supplier `amazon`, region `us`; `VariantSKU` is the exact new Shopify SKU, while `BuyId` is the exact child ASIN.
3. Import/connect only these 56 rows. Read back every SKU, literal size, selected color combination and Buy ID. Record verification in the map. Never use a representative parent/link as the Buy ID for all sizes.
4. Verify one purchased pack means buy quantity 1. No supplier order is authorized by this setup.
5. Only then enable mapped routes and update source availability/Shopify inventory using real verified stock.

## Discounts and launch

The original V10 component Function is scoped to product 8057659490355. The new pack products must use their full catalog price directly and must not send `_clx_v10_bundle`, `_clx_v10_tier`, `_clx_v10_slot`, or `_sb_*` component attributes.

The draft pack products did not join the legacy B2G1 collection 300378325043. They did auto-join Best Sellers, Products and **Free Item Code - Eligible (internal), 305504780339**. Review that code eligibility before launch so a free-item code cannot accidentally make an entire pack free. Do not blanket-change store discount rules or other products.

Validate actual mobile/desktop cart and checkout for 2/4/6-pair packs, mixed-color preset variants, size changes and repeated clicks. Expect exactly one actual pack line at quantity 1 in Shopify data, but 2/4/6 display-only garment rows in the storefront cart, and totals of $64.95/$114.95/$159.95 before shipping/tax. Every visual Remove bundle control must remove its real parent pack. Native checkout remains one pack line. No real paid test order without a separate purchase instruction. Tag every scripted Celeste storefront request as CelesteQAbot.

Sources: [AutoDS upload and supplier-pack support](https://help.autods.com/en/articles/16923386-how-to-upload-products-to-your-store-single-bulk-csv-and-variant-imports); [Shopify Cart API](https://shopify.dev/docs/api/ajax/reference/cart). Amazon evidence and exact links are in research/leafigure-two-pack.json and research/four-six.json.
