# UltraSculpt™ Sports Bras — current draft implementation

Updated November 11, 2026. Theme changes remain a draft preview. This describes the implemented catalog and cart contract; it is not a live-deployment instruction.

## Current protection revision

The newest approved draft revision adds an optional, default-on **$2.99 Package Protected** switch, with **Covers damage, loss & theft in transit.** and a details control. Celeste L’Amour handles claims; the existing $4.95 protection product is unchanged. The cart reassurance becomes a dollar icon and **30-day money-back guarantee**. V10 alone replaces the two under-Add-to-Cart bullets with four equal columns: **Secure Payments / Customer Support / 30-Day Guarantee / Free Shipping**, matching 24px green outline icons and no more than two text lines. Current draft readback matches the four newly changed files; draft **147176914995** remains **UNPUBLISHED** and the four checked live files in **146022301747** are unchanged (protection-review/theme-readback.json). **22 protection behavior simulations**, **31 existing cart behavior checks**, cart visual checks at **320/393/430/1440px**, and isolated V10 reassurance checks at those four widths passed. Actual Shopify transaction acceptance remains unverified; the completed browser run was blocked by HTTP 429 before an add request. No live-theme change or order is implied.

Dedicated protection product **8066080047155** / variant **45331661324339** is nonphysical, UNLISTED, Online Store available and $2.99. It is a separate optional service line, not an AutoDS item or a change to the existing $4.95 product. Current local cart checks and draft readback passed; protection-review/README.md is the current work status.

**Pre-live policy alignment:** the fresh current refund policy excludes sale items, which conflicts with the requested 30-day money-back wording for these sale bundles. The current shipping policy still states a $75 free-shipping threshold, while eligible draft offers promise free shipping. Resolve these customer-facing policy inconsistencies before live release; no policy has been changed by this draft task. This is a concrete release gap, not a reason to stop the authorized draft work.

## Catalog and price

Dedicated product **8065744306227**, handle **ultrasculpt-sports-bras-3-pack**, is **UNLISTED**. Its **52 native variants** represent 13 exact supplier color packs × 4 sizes. All 52 were verified at **$39.95 per pack**, compare-at **$69.99 per pack**, with the exact Amazon child ASIN SKU and correct supplier-pack media.

Publication verification found Online Store **142076444723**, Microsoft Copilot **155926724659**, and Meta AI **162645049395**. Shopify automatically enabled the two AI channels. The connector rejected an attempt to remove only those channels with: **“Unpublishing is blocked to prevent accidental storefront catalog removal.”** No alternate route was used. Manual removal in Shopify Admin is required if the owner wants those channels disabled; do not claim the product is published only to Online Store.

Reference product `7983587131443` remains unchanged and DRAFT. The old Twist Tank product is not renamed or repurposed. UNLISTED is store-level visibility: it hides normal discovery surfaces but permits direct handle access, cart and checkout. A draft theme does not create a private product/inventory environment.

`catalog/shopify-autods-pack-map.csv` maps every new Shopify variant to its exact child ASIN, colors, size, URL and buy quantity **1**. One supplier unit contains **3 bras**. This is a handoff; AutoDS has not been connected or configured.

## Customer experience and cart contract

The upsell shows **UltraSculpt™ Sports Bras**, the selected supplier pack hero, fixed **Colours** choice, explicit bra size, **Size chart**, **BUY 1, GET 2 FREE**, $39.95/$69.99 and **+ Add**. Its compact selector ranks exactly three genuine supplier packs against the leggings colors, prioritizes the first leggings color and filters by the selected available size. It never invents a combination or promises all leggings colors match. Bra size is selected explicitly, not copied from leggings size.

After adding, customers see **three component rows**: the first carries the native $39.95 pack amount and **Buy 1, Get 2 FREE** offer text; the next two show **$0.00**. Colors and shared size come from the exact supplier pack. All three are display rows backed by **one Shopify line, quantity 1**. Every Remove bundle control targets that same native line. The $69.99 comparison is counted once for the complete pack, adding $30.04 savings once.

The preceding approved **draft-only** shipping-bar revision replaces the old sticky green savings strip with a compact **You've unlocked FREE SHIPPING!** bar above the cart items, shown only when shipping qualifies. This bar scrolls with the items. The **Your bag / Keep shopping** header and footer stay pinned. Hide only the cart item scroller’s visible scrollbar; retain overflow scrolling, wheel/touch navigation and reachable content. Local touch scrolling passed at 320px, 393px and 430px; desktop wheel scrolling passed at 1440px, with header/footer pinned. Footer order is **Total → Savings → Shipping → Checkout Securely**. The existing aggregate compare value is struck through immediately left of payable; both are **18px**, with comparison weight **400** and payable weight **600**. The Savings and Shipping labels use **#07594b**. Savings displays a **minus amount**. The payable amount appears once and the button contains no price. A decorative white lock (16 × 18px) precedes Checkout Securely with an 8px gap; icon and text are centered together. Keep the accessible button label exactly Checkout Securely. Reuse existing authoritative compare, savings, shipping eligibility and payable calculations; a native bra pack counts once despite three visual rows. The shipping-bar revision’s draft installation/readback and refreshed QA passed: **31 behavior checks** and **four simulated cases / 12 states at 320px, 393px, 430px and 1440px** (`shipping-unlocked-review/`). The states cover initial, scrolled and reduced viewport height; zero storefront requests or orders. Draft approval does not authorize live installation.

**Keep shopping** resolves the last same-origin product URL and selected variant. A small global tracker covers all product pages, not only V10. A direct product referrer takes priority during ordinary navigation; stored history handles intermediate collection/cart routes and reloads, with newer history preferred on back/forward and BFCache restoration. External URLs and non-product storage cannot become destinations. Storage failure degrades safely; `/collections/all` is the neutral fallback when no product history exists. `assets/theme.js` preserves its original 104,757 bytes and appends only the 2,061-byte marked tracker. Fresh live installation must merge only that block.

1. Resolve a real fixed-pack/size variant. Configuration rejects a wrong product ID, missing/unavailable variant or native price other than $39.95.
2. + Add requires a valid explicit bra size and prevents duplicate taps during the request.
3. Add exactly one quantity 1 variant through locale-aware Ajax cart requests.
4. Re-read the actual cart and verify variant, quantity, original/final unit price and line price. Shopify remains the price authority.
5. On failure, roll back only the line created by that attempt. Preserve leggings and unrelated items. If removal cannot be confirmed, block checkout until a fresh cart proves a valid state.
6. Render the three components from authoritative catalog data. A forged property cannot impersonate an unknown variant.

## Six theme files

| File under `after/` | Responsibility |
|---|---|
| `assets/sb-cart.js` | Selection, size modal, add/verify/rollback, three visual rows and native-line removal |
| `assets/sb-cart.css` | Scoped compact upsell and responsive chart styles |
| `sections/sb-cart.liquid` | Loads configuration into the existing cart |
| `snippets/sb-bra-pack-config.liquid` | Exact product/pack/variant/images/chart data and availability/price checks |
| `assets/theme.js` | Marked last-product tracker only; preserve unrelated global code |
| `sections/clx-square-pdp-v10.liquid` | Replace only V10 under-ATC assurances with four scoped, equal columns |

Helper scripts are authoring sources, not extra theme upload targets. `DEPLOY-FILES.json` records reviewed file hashes; `sticky-footer/before/assets__theme.js` preserves the global asset baseline.

## Checkout isolation

No Shopify Function source or deployment changes are included. The inspected local extension `celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/` targets V10 leggings `8057659490355`, three exact mix-match products, and legacy B2G1 collection **300378325043**. Verification confirmed the bra pack is outside that collection. Its automatic smart-collection memberships are Best Sellers **295580172339**, Products **295896711219**, and Free Item Code Eligible **305504780339**. This does not establish eligibility/exclusion for all unrelated promotions; actual checkout QA is required. Do not deploy the old staged tank-trio Function.

Do not attach `_clx_v10_*`, `_clx_mixmatch`, `_clx_tank_*` or `_sb_set` discount markers. `_sb_addon` and the bra-specific attempt/pack metadata support presentation and recovery, not pricing.

Clean 2/4/6-legging carts plus one bra pack with protection OFF should total **$104.90 / $154.90 / $199.90**; with the $2.99 protection ON, **$107.89 / $157.89 / $202.89**, before separately eligible tax/discount effects. Local fixture checks are not proof of the released remote Function or all other automatic promotions.

## Supplier chart and images

The chart uses exact supplier US cup mappings for S/M/L/XL, with a band/cup finder. It does not invent inch/cm ranges. The mobile bottom sheet/desktop dialog supports focus trapping, Escape/close and focus restoration.

All 52 ASIN/pack/size mappings and 13 pack heroes match fresh Amazon parent data. Only the selected Black/White/Blue Medium child's stock/price was directly observed; membership in the parent listing does not establish stock for every child.

**Individual matching-pose coverage is complete for all 12 colors:** Black, White, Blue, Green, Colony Blue, Brown, Grey, Light Grey, Dark Blue, Quetzal Green, Red and Plum Red. Blue is the exact supplier original at `images/individual/blue.jpg`; ten colors are generated edits visually reviewed against the reference pose and actual supplier colors. Grey uses `grey-matching-pose.png`. The old `grey.png` remains misclassified supplier Black and is not used. The local [REVIEW.html](REVIEW.html) displays the twelve individually without compositing.

**White is a manual, non-generative garment recolor**, expressly authorized by the user. `manual-recolour.cjs` uses sharp and a garment mask to remap luminance while retaining original ribbing and non-garment pixels. `white-manual-audit.json` records 679 × 849 dimensions, 122,873 changed pixels and zero changed pixels outside the mask. The original `manual-source.png`, mask SVG/PNG and overlay are preserved. `white-manual.png` is a color representation, not a photographed white sample. Generated edits may vary in small photographic details. Earlier blocked attempts are historical, not remaining image gaps; successful retries do not establish the cause of moderation failures. All 13 exact supplier pack heroes remain available.

## Evidence and release status

- `catalog/mapping-validation.json`: all 52 native variants match source SKU/color/size and $39.95; all 13 hero mappings verified. Subsequent catalog verification also confirmed all 52 compare-at values at $69.99 and correct native media assignments.
- `tests/frontend-behavior-results.json`: **31 local Node VM checks passed**, including three-pack recommendations, add, virtual rows, rollback and size validation. These are simulations, not Shopify transaction proof.
- `pricing-isolation-results.json`: local Function fixtures passed; no remote Function deployment.
- The preceding five-file shipping-bar revision matched draft theme **147176914995**, still **UNPUBLISHED** (`shipping-unlocked-review/deployment-verification.json`). Current shipping-bar readback and refreshed QA passed. Global navigation and bra configuration are outside this presentation change. Preview: [V10 sports bra cart draft](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995).
- The four checked live-theme files, including the V10 PDP section, in **146022301747** retain their previous hashes. The preceding navigation revision also verified unchanged live `assets/theme.js`. All 12 individual URLs and all 13 supplier packs have complete image mappings.
- `compact-update/qa-local/qa-results.json`: **the newer compact selector passed simulated UI checks at 393px, 430px and 1440px**, with zero storefront requests. The 393px report records a 148.25px card, inline controls, compare-at above price, no overflow, one simulated native pack line, three visual rows and group removal. This does not verify Shopify transaction acceptance. Earlier local review evidence remains under `qa-local/`.
- `sticky-footer/qa-after/results.json`: **the prior pinned-layout revision passed 10 local cases / 30 scroll states**, covering drawer and cart page at 320, 375, 393, 430 and 1440px. Header/savings strip and footer stayed visible; content remained independently scrollable and reachable with no overlap or changed amounts. Zero storefront requests. This is historical evidence; see `shipping-unlocked-review/README.md` for current status.
- `tests/cart-navigation-results.json`: **16 local navigation fixtures passed**, including selected variants, intermediate routes, history/BFCache, unavailable storage and unsafe destination rejection. Zero storefront requests.
- Historical `single-total-review/qa/results.json`: **three cases / nine scroll states passed** at 393px, 430px and 1440px. Final total appears once at 20px/600; CTA reads exactly Checkout Securely; totals/savings and pinned header/footer remain unchanged. Zero storefront requests; no order placed.
- **Actual draft browser/cart/checkout QA is incomplete.** The latest completed browser test loaded the correct draft and rendered the four PDP assurances at 393px. The initial isolated-cart clear returned HTTP 200; a background product prefetch and then /cart.js returned HTTP 429 before any /cart/add request was recorded. The final cleanup clear also returned 429, so empty-cart cleanup is unverified. No checkout or order was submitted; the 430px browser run was skipped and the isolated context was closed. See protection-review/qa-shopify/results.json and shopify-393.json. Actual protection/bra add, removal, checkout remain unverified; local simulations and theme readback are not transaction proof.
- The real 393px PDP screenshot predates the icon-color correction. The final section explicitly fixes SVG color/stroke to #07594b, passed local tests against conflicting theme rules, and was installed/read back at MD5 8bdb346c647402c28e348f4abde16c2d. No post-correction storefront visual rerun was attempted after the 429 block.

A later single-request CelesteQAbot check loaded the correct unpublished draft with HTTP 200 and verified the rendered protection config: enabled/available true, product 8066080047155, variant 45331661324339, price 299 cents. That check made no cart mutation or order. It stopped before native-cart testing because the HTML exposed only $64.95 variants and no $114.95 fixed-pack variant/config source; no variant was guessed. This verifies configuration only, not add/remove/checkout (protection-review/qa-sequential/config-results.json).
- No AutoDS connection or live-theme publication is included. Product publications are the three channels listed above.

Shopify references: [Unlisted products](https://shopify.dev/docs/apps/build/product-merchandising/unlisted-products), [status announcement](https://shopify.dev/changelog/posts/new-unlisted-product-status), [Ajax API](https://shopify.dev/docs/api/ajax).
