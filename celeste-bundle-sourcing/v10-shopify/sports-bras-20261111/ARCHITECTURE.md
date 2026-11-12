# UltraSculpt™ Sports Bras — current draft implementation

Updated November 11, 2026. Theme changes remain a draft preview. This describes the implemented catalog and cart contract; it is not a live-deployment instruction.

## Catalog and price

Dedicated product **8065744306227**, handle **ultrasculpt-sports-bras-3-pack**, is **UNLISTED**. Its **52 native variants** represent 13 exact supplier color packs × 4 sizes. All 52 were verified at **$39.95 per pack**, compare-at **$69.99 per pack**, with the exact Amazon child ASIN SKU and correct supplier-pack media.

Publication verification found Online Store **142076444723**, Microsoft Copilot **155926724659**, and Meta AI **162645049395**. Shopify automatically enabled the two AI channels. The connector rejected an attempt to remove only those channels with: **“Unpublishing is blocked to prevent accidental storefront catalog removal.”** No alternate route was used. Manual removal in Shopify Admin is required if the owner wants those channels disabled; do not claim the product is published only to Online Store.

Reference product `7983587131443` remains unchanged and DRAFT. The old Twist Tank product is not renamed or repurposed. UNLISTED is store-level visibility: it hides normal discovery surfaces but permits direct handle access, cart and checkout. A draft theme does not create a private product/inventory environment.

`catalog/shopify-autods-pack-map.csv` maps every new Shopify variant to its exact child ASIN, colors, size, URL and buy quantity **1**. One supplier unit contains **3 bras**. This is a handoff; AutoDS has not been connected or configured.

## Customer experience and cart contract

The upsell shows **UltraSculpt™ Sports Bras**, the selected supplier pack hero, fixed **Colours** choice, explicit bra size, **Size chart**, **BUY 1, GET 2 FREE**, $39.95/$69.99 and **+ Add**. It can default to a supplier pack containing the first leggings color, but never invents a combination or promises all leggings colors match. Bra size is selected explicitly, not copied from leggings size.

After adding, customers see **three component rows**: the first carries the native $39.95 pack amount; the next two show **$0.00**. Colors and shared size come from the exact supplier pack. All three are display rows backed by **one Shopify line, quantity 1**. Every Remove bundle control targets that same native line. The $69.99 comparison is counted once for the complete pack.

The original cart footer, total row, savings presentation and **CHECKOUT · $amount** button retain their existing layout. The rejected checkout-total redesign is not included.

1. Resolve a real fixed-pack/size variant. Configuration rejects a wrong product ID, missing/unavailable variant or native price other than $39.95.
2. + Add requires a valid explicit bra size and prevents duplicate taps during the request.
3. Add exactly one quantity 1 variant through locale-aware Ajax cart requests.
4. Re-read the actual cart and verify variant, quantity, original/final unit price and line price. Shopify remains the price authority.
5. On failure, roll back only the line created by that attempt. Preserve leggings and unrelated items. If removal cannot be confirmed, block checkout until a fresh cart proves a valid state.
6. Render the three components from authoritative catalog data. A forged property cannot impersonate an unknown variant.

## Four theme files

| File under `after/` | Responsibility |
|---|---|
| `assets/sb-cart.js` | Selection, size modal, add/verify/rollback, three visual rows and native-line removal |
| `assets/sb-cart.css` | Scoped compact upsell and responsive chart styles |
| `sections/sb-cart.liquid` | Loads configuration into the existing cart |
| `snippets/sb-bra-pack-config.liquid` | Exact product/pack/variant/images/chart data and availability/price checks |

Helper scripts are authoring sources, not extra theme upload targets.

## Checkout isolation

No Shopify Function source or deployment changes are included. The inspected local extension `celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/` targets V10 leggings `8057659490355`, three exact mix-match products, and legacy B2G1 collection **300378325043**. Verification confirmed the bra pack is outside that collection. Its automatic smart-collection memberships are Best Sellers **295580172339**, Products **295896711219**, and Free Item Code Eligible **305504780339**. This does not establish eligibility/exclusion for all unrelated promotions; actual checkout QA is required. Do not deploy the old staged tank-trio Function.

Do not attach `_clx_v10_*`, `_clx_mixmatch`, `_clx_tank_*` or `_sb_set` discount markers. `_sb_addon` and the bra-specific attempt/pack metadata support presentation and recovery, not pricing.

Clean 2/4/6-legging carts plus one bra pack should total **$104.90 / $154.90 / $199.90**, before separately eligible tax/discount effects. Local fixture checks are not proof of the released remote Function or all other automatic promotions.

## Supplier chart and images

The chart uses exact supplier US cup mappings for S/M/L/XL, with a band/cup finder. It does not invent inch/cm ranges. The mobile bottom sheet/desktop dialog supports focus trapping, Escape/close and focus restoration.

All 52 ASIN/pack/size mappings and 13 pack heroes match fresh Amazon parent data. Only the selected Black/White/Blue Medium child's stock/price was directly observed; membership in the parent listing does not establish stock for every child.

**Individual model-pose coverage is 4 of 12 colors.** The current draft configuration maps Black (generated), Blue (exact supplier original at `images/individual/blue.jpg`), Green (generated), and Colony Blue (generated). The local [REVIEW.html](REVIEW.html) displays these four individually without image editing or compositing.

White, Grey, Light Grey, Brown, Red, Dark Blue, Plum Red, and Quetzal Green remain pending after image-generation moderation blocks. `images/individual/grey.png` was misclassified: it is actually supplier Black, so the Grey assignment was removed and that file is not used. The owner confirmed **keep the matching pose**. Genuine supplier images in other poses are not an approved substitute. A fresh White edit using the verified Blue supplier original was rejected at output; its request ID is recorded in `images/individual/latest-retry.json`. **Hold missing images**; no pose/color substitution. All 13 exact supplier pack heroes remain available.

## Evidence and release status

- `catalog/mapping-validation.json`: all 52 native variants match source SKU/color/size and $39.95; all 13 hero mappings verified. Subsequent catalog verification also confirmed all 52 compare-at values at $69.99 and correct native media assignments.
- `tests/frontend-behavior-results.json`: 17 local Node VM checks passed, including add, virtual rows, rollback and size validation. These are simulations, not Shopify transaction proof.
- `pricing-isolation-results.json`: local Function fixtures passed; no remote Function deployment.
- Four scoped files were uploaded to draft theme **147176914995**. Preview: [V10 sports bra cart draft](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995).
- Live-theme hashes were verified unchanged.
- `qa-local/qa-results.json`: **local simulated UI review passed at 393px, 430px and 1440px**; before-add, after-add and size-chart screenshots were inspected. Zero storefront requests were made. This validates local presentation, not Shopify transaction acceptance.
- **Actual draft browser/cart/checkout QA is incomplete:** the final 393px attempt confirmed draft theme 147176914995 but failed to clear the isolated QA cart with HTTP 429. All three cleanup attempts returned 429 (`qa-final/qa-393.json`); cleanup was not confirmed. No order was placed and the browser context was closed. Recheck actual Shopify add acceptance, removal and checkout after the rate limit clears; do not mark them passed based on local tests or successful theme upload.
- No AutoDS connection or live-theme publication is included. Product publications are the three channels listed above.

Shopify references: [Unlisted products](https://shopify.dev/docs/apps/build/product-merchandising/unlisted-products), [status announcement](https://shopify.dev/changelog/posts/new-unlisted-product-status), [Ajax API](https://shopify.dev/docs/api/ajax).
