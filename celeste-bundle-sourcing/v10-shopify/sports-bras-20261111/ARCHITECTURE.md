# UltraSculpt™ Sports Bras — current draft implementation

## Latest draft polish

The latest draft polish uses **15px** aggregate compare/payable text (weights **400/600**), names each leggings cart row **UltraSculpt™ Leggings**, and keeps added individual sports-bra rows in the same square image frame as leggings (76px normally, 64px at viewport height ≤820px, 56px at height ≤660px); the upsell supplier-pack hero frame is unchanged. Its protection detail copy is exact: **We've Got You Covered** — “For loss, damage, theft, missing or wrong items, return to sender, and other carrier mistakes.” **No-Hassle Replacements** — “Get fast replacements on easily approved claims.” The V10 main product benefits become **Tummy Control Waistband / Anti-Slip Waistband / Ultra-Stretch Comfort / Perfect Fit For All**, in two columns and two rows with single-line labels and the existing **#009370** outline icons. The separate four under-ATC assurances are preserved. The full fresh inventory found seven differences; only the six reviewed files belong in a later live deployment. See polish-review-20261111/README.md for current evidence; earlier revision readbacks are historical.

Updated November 11, 2026. Theme changes remain a draft preview. This describes the implemented catalog and cart contract; it is not a live-deployment instruction.

## Current protection revision

Optional, default-on **$2.99 Package Protected** has a clear opt-out, the short description **Covers damage, loss & theft in transit.**, and the exact expanded detail copy above. Celeste handles claims. Dedicated product **8066080047155**, variant **45331661324339**, is nonphysical, UNLISTED and Online Store available. It is a separate optional service line, not an AutoDS item. The old $4.95 product is unchanged. The dedicated service description has already been aligned with the new copy; see polish-review-20261111/protection-product-copy-audit.json.

Reconcile the optional line to quantity one, persist explicit opt-out, exclude it from merchandise count/recommendations/free-shipping qualification, and do not leave it alone in an empty cart. The legacy-fee guard avoids adding $2.99 alongside the existing $4.95 protection. Actual server totals remain authoritative and unconfirmed mutations keep checkout blocked. Local behavior is covered by 22 protection fixtures; the focused four-legging + Black/Blue/Green bra native cart path has also passed, while other combinations and checkout remain release checks.

The cart reassurance is a dollar icon plus **30-day money-back guarantee**. The separate V10 under-ATC assurance block remains **Secure Payments / Customer Support / 30-Day Guarantee / Free Shipping**, four equal columns with 24px #07594b icons and at most two lines. It is distinct from the two-column main-benefit block.

**Pre-live policy alignment:** the fresh current refund policy excludes sale items, which conflicts with the requested 30-day money-back wording for these sale bundles. The current shipping policy still states a $75 free-shipping threshold, while eligible draft offers promise free shipping. Resolve these customer-facing policy inconsistencies before live release; no policy has been changed by this draft task. This is a concrete release gap, not a reason to stop the authorized draft work.

## Catalog and price

Dedicated product **8065744306227**, handle **ultrasculpt-sports-bras-3-pack**, is **UNLISTED**. Its **52 native variants** represent 13 exact supplier color packs × 4 sizes. All 52 were verified at **$39.95 per pack**, compare-at **$69.99 per pack**, with the exact Amazon child ASIN SKU and correct supplier-pack media.

Publication verification found Online Store **142076444723**, Microsoft Copilot **155926724659**, and Meta AI **162645049395**. Shopify automatically enabled the two AI channels. The connector rejected an attempt to remove only those channels with: **“Unpublishing is blocked to prevent accidental storefront catalog removal.”** No alternate route was used. Manual removal in Shopify Admin is required if the owner wants those channels disabled; do not claim the product is published only to Online Store.

Reference product `7983587131443` remains unchanged and DRAFT. The old Twist Tank product is not renamed or repurposed. UNLISTED is store-level visibility: it hides normal discovery surfaces but permits direct handle access, cart and checkout. A draft theme does not create a private product/inventory environment.

`catalog/shopify-autods-pack-map.csv` maps every new Shopify variant to its exact child ASIN, colors, size, URL and buy quantity **1**. One supplier unit contains **3 bras**. This is a handoff; AutoDS has not been connected or configured.

## Customer experience and cart contract

The upsell shows **UltraSculpt™ Sports Bras**, the selected supplier pack hero, fixed **Colours** choice, explicit bra size, **Size chart**, **BUY 1, GET 2 FREE**, $39.95/$69.99 and **+ Add**. Its compact selector ranks exactly three genuine supplier packs against the leggings colors, prioritizes the first leggings color and filters by the selected available size. It never invents a combination or promises all leggings colors match. Bra size is selected explicitly, not copied from leggings size.

After adding, customers see **three component rows**: the first carries the native $39.95 pack amount and **Buy 1, Get 2 FREE** offer text; the next two show **$0.00**. Colors and shared size come from the exact supplier pack. All three are display rows backed by **one Shopify line, quantity 1**. Every Remove bundle control targets that same native line. The $69.99 comparison is counted once for the complete pack, adding $30.04 savings once.

The retained **draft-only** cart structure replaces the old sticky green savings strip with a compact **You've unlocked FREE SHIPPING!** bar above the cart items, shown only when shipping qualifies. This bar scrolls with the items. The **Your bag / Keep shopping** header and footer stay pinned. Hide only the cart item scroller’s visible scrollbar; retain overflow scrolling, wheel/touch navigation and reachable content. Local touch scrolling passed at 320px, 393px and 430px; desktop wheel scrolling passed at 1440px, with header/footer pinned. Footer order is **Total → Savings → Shipping → Checkout Securely**. The existing aggregate compare value is struck through immediately left of payable; both are **15px**, with comparison weight **400** and payable weight **600**. The Savings and Shipping labels use **#07594b**. Savings displays a **minus amount**. The payable amount appears once and the button contains no price. A decorative white lock (16 × 18px) precedes Checkout Securely with an 8px gap; icon and text are centered together. Keep the accessible button label exactly Checkout Securely. Reuse existing authoritative compare, savings, shipping eligibility and payable calculations; a native bra pack counts once despite three visual rows. Historical shipping-bar QA (before the later 15px typography polish) passed: **31 behavior checks** and **four simulated cases / 12 states at 320px, 393px, 430px and 1440px** (`shipping-unlocked-review/`). The states cover initial, scrolled and reduced viewport height; zero storefront requests or orders. Draft approval does not authorize live installation.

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
| `sections/clx-square-pdp-v10.liquid` | Approved V10 main-benefit labels/icons and separate under-ATC assurances, with scoped CSS only |

Helper scripts are authoring sources, not extra theme upload targets. `DEPLOY-FILES.json` records reviewed file hashes; `sticky-footer/before/assets__theme.js` preserves the global asset baseline.

## Checkout isolation

No Shopify Function source or deployment changes are included. The inspected local extension `celeste-checkout-functions/extensions/celeste-b2g1f-per-product/src/` targets V10 leggings `8057659490355`, three exact mix-match products, and legacy B2G1 collection **300378325043**. Verification confirmed the bra pack is outside that collection. Its automatic smart-collection memberships are Best Sellers **295580172339**, Products **295896711219**, and Free Item Code Eligible **305504780339**. This does not establish eligibility/exclusion for all unrelated promotions; actual checkout QA is required. Do not deploy the old staged tank-trio Function.

Do not attach `_clx_v10_*`, `_clx_mixmatch`, `_clx_tank_*` or `_sb_set` discount markers. `_sb_addon` and the bra-specific attempt/pack metadata support presentation and recovery, not pricing.

Clean 2/4/6-legging carts plus one bra pack with protection OFF should total **$104.90 / $154.90 / $199.90**; with the $2.99 protection ON, **$107.89 / $157.89 / $202.89**, before separately eligible tax/discount effects. Local fixture checks are not proof of the released remote Function or all other automatic promotions.

## Supplier chart and images

The chart uses exact supplier US cup mappings for S/M/L/XL, with a band/cup finder. It does not invent inch/cm ranges. The mobile bottom sheet/desktop dialog supports focus trapping, Escape/close and focus restoration.

All 52 ASIN/pack/size mappings and 13 pack heroes match fresh Amazon parent data. Only the selected Black/White/Blue Medium child's stock/price was directly observed; membership in the parent listing does not establish stock for every child.

**Individual matching-pose coverage is complete for all 12 colors:** Black, White, Blue, Green, Colony Blue, Brown, Grey, Light Grey, Dark Blue, Quetzal Green, Red and Plum Red. Blue is the exact supplier original at `images/individual/blue.jpg`; ten colors are generated edits visually reviewed against the reference pose and actual supplier colors. Grey uses `grey-matching-pose.png`. The old `grey.png` remains misclassified supplier Black and is not used. The local [REVIEW.html](REVIEW.html) displays the twelve individually without compositing. Current cart outputs are the reviewed 1024 × 1024 square derivatives in images/cart-square-grey/, with background #D9DFE5 sampled from the approved leggings image. The mask/crop/resize audit is polish-review-20261111/image-audit/square-grey-manifest.json. These display derivatives retain the existing pose/garment and do not replace native supplier-pack hero media. The source-provenance claims above refer to the preserved originals, before display normalization.

**White is a manual, non-generative garment recolor**, expressly authorized by the user. `manual-recolour.cjs` uses sharp and a garment mask to remap luminance while retaining original ribbing and non-garment pixels. `white-manual-audit.json` records 679 × 849 dimensions, 122,873 changed pixels and zero changed pixels outside the mask. The original `manual-source.png`, mask SVG/PNG and overlay are preserved. `white-manual.png` is a color representation, not a photographed white sample. Generated edits may vary in small photographic details. Earlier blocked attempts are historical, not remaining image gaps; successful retries do not establish the cause of moderation failures. All 13 exact supplier pack heroes remain available.

## Evidence and release status

- Latest detailed status: **polish-review-20261111/README.md**. The initial full inventory contains 620 draft files, 618 live files and seven differences. Only six reviewed files are deployable; obsolete draft-only snippets/sb-tank-trio-config.liquid is excluded. Final inventory/readback is recorded in the same review directory when complete.
- **32 local frontend checks**, **22 protection simulations**, responsive cart checks at **320/393/430/1440px** including reduced 480px height, and isolated single-line main-benefit checks at those widths passed. See tests/frontend-behavior-results.json, tests/protection-behavior-results.json and polish-review-20261111/ QA artifacts. These are local tests, not real Shopify acceptance.
- All 52 native ASIN/pack/size mappings, price $39.95, compare $69.99 and 13 native pack heroes were verified. The individual-color normalization audit records 12 faithful square display derivatives. Original supplier hero/native media assignments remain intact.
- **16 navigation fixtures** cover selected variants, intermediate routes, history/BFCache, unavailable storage and unsafe destination rejection. Earlier footer, compact selector and protection revision QA directories are historical evidence.
- Focused real Shopify draft QA passed at 393px and 430px for the four-legging offer plus the Black/Blue/Green sports-bra pack (variant 45330716229683). Four leggings plus default-on protection totaled $117.94; adding exactly one native $39.95 bra pack produced $157.89 and three visual bra rows, with Your bag (7). Opting out of protection produced $154.90 and persisted after reload. Removing one visual bra row removed the whole native pack, returning to $114.95. Final cleanup returned HTTP 200 and an empty cart was verified. No rate limit, checkout submission or order occurred. See polish-review-20261111/qa-draft/results.json. This supersedes the prior 429 gap for this focused cart path only; actual 2/6-legging-tier combinations, all other pack/size combinations and checkout-stage pricing remain release checks.
- All automation touching the storefront must identify as **CelesteQAbot**. No AutoDS connection, Function change or live-theme publication is included.

Shopify references: [Unlisted products](https://shopify.dev/docs/apps/build/product-merchandising/unlisted-products), [status announcement](https://shopify.dev/changelog/posts/new-unlisted-product-status), [Ajax API](https://shopify.dev/docs/api/ajax).
