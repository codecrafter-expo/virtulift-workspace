# UltraSculpt™ cart and V10 PDP — draft handoff

This package contains the reviewed sports-bra cart, optional package protection and V10 product-page refinements. Theme changes are restricted to **unpublished draft 147176914995**. Last observed live theme is **146022301747**. Do not publish the draft theme or replace the whole live theme.

[Open the V10 draft preview](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995).

## Current design

- Sticky **Your bag / Keep shopping** header and sticky footer. Items scroll independently with the visible scrollbar hidden. Keep shopping returns to the last same-origin product and selected variant.
- A compact **You've unlocked FREE SHIPPING!** bar scrolls above the items, only when eligible.
- Footer: **Total → Savings → Shipping → Checkout Securely**. Aggregate compare and payable amounts are **15px**, weights **400/600**. The compare value is struck through immediately left of payable. Savings is a minus amount; Savings/Shipping labels are #07594b. The payable amount appears once. Checkout Securely has a centered decorative white lock and no price.
- Leggings rows are named **UltraSculpt™ Leggings**. Sports-bra rows use approved square photographs with a leggings-matched gray background; retain the existing image frame (76px normally; 64px at viewport height ≤820px; 56px at height ≤660px). The upsell supplier-pack hero frame remains unchanged.
- The sports-bra selector offers only **three ranked recommendations** from the genuine 13 supplier packs, with inline color/size controls and **+ Add**. It never creates a new color combination. Explicit bra size selection and a supplier size-chart popup are included.
- One native **$39.95 three-bra pack** renders as three customer-facing rows: **Buy 1, Get 2 FREE**, one paid and two **$0.00**. Comparison **$69.99** is counted once; pack savings are **$30.04**. All component removal controls remove that one pack.
- Optional **$2.99 Package Protected** starts on with a clear opt-out, and says **Covers damage, loss & theft in transit.** Celeste handles claims. The footer reassurance is a dollar icon plus **30-day money-back guarantee**.
- The V10 main benefit block is two columns/two rows with exact single-line labels: **Tummy Control Waistband; Anti-Slip Waistband; Ultra-Stretch Comfort; Perfect Fit For All**. Outline icons retain #009370.
- The separate under-Add-to-Cart assurance block remains four equal columns: **Secure Payments; Customer Support; 30-Day Guarantee; Free Shipping**, with #07594b outline icons and at most two text lines.

Protection details use this exact copy:

> **We've Got You Covered**
> For loss, damage, theft, missing or wrong items, return to sender, and other carrier mistakes.
>
> **No-Hassle Replacements**
> Get fast replacements on easily approved claims.

The dedicated UNLISTED service product description has already been aligned with this copy, without changing its $2.99 price or variant. See polish-review-20261111/protection-product-description.html and protection-product-copy-audit.json. The old $4.95 product is unchanged.

## Exact deployment scope

Both fresh complete inventories found **620 draft files, 618 live files and seven differences**. The final inventory verifies all six staged files against draft and all 618 live-file hashes unchanged. Six are reviewed deployment targets under after/:

1. assets/sb-cart.js
2. assets/sb-cart.css
3. sections/sb-cart.liquid
4. snippets/sb-bra-pack-config.liquid
5. assets/theme.js — merge only the marked last-product tracker into the fresh live asset
6. sections/clx-square-pdp-v10.liquid — approved V10 main-benefit and under-ATC assurance markup/CSS only

The seventh difference, **snippets/sb-tank-trio-config.liquid**, is obsolete draft-only tank configuration. The reviewed cart disables that former feature and renders the sports-bra config. Exclude it unless a real required dependency is demonstrated. Do not copy every difference blindly.

DEPLOY-FILES.json records hashes and evidence. Read **CLAUDE-LIVE-DEPLOY-PROMPT.md** for the phased fresh-backup/diff/QA/deploy procedure and **ARCHITECTURE.md** for the native cart contract. The global tracker preserves its original 104,757-byte baseline and adds 2,061 bytes; merge only the marked block, not stale unrelated global code. No Shopify Function, AutoDS setup or whole-theme publication belongs in this handoff.

## Catalog and fulfillment

| Item | Existing identity | Contract |
|---|---|---|
| UltraSculpt™ Sports Bras | Product 8065744306227; handle ultrasculpt-sports-bras-3-pack | UNLISTED; 52 variants = 13 exact packs × S/M/L/XL; $39.95 / $69.99 |
| Package protection | Product 8066080047155; variant 45331661324339 | UNLISTED, nonphysical, Online Store available; $2.99; one optional native line |

The supplier map **catalog/shopify-autods-pack-map.csv** gives the exact child ASIN, pack colors, size, URL and supplier buy quantity **1 pack containing 3 bras** for every native variant. Metadata is in catalog/shopify-pack-metadata.json. AutoDS connection, monitoring and auto-order configuration have **not** been performed. The original supplier reference and old tank remain unchanged.

The bra product publications are Online Store 142076444723, Microsoft Copilot 155926724659 and Meta AI 162645049395. Shopify automatically enabled the AI channels; the connector blocked their removal to prevent accidental catalog removal. No bypass was used. Remove them manually in Admin if desired. UNLISTED is not a private draft-product environment.

## Image provenance

All **12 matching-pose colors** are available. REVIEW.html shows separate **1024 × 1024** display derivatives with background **#D9DFE5**, sampled from the approved leggings image. Existing pose and garment are retained; the source, mask and crop/resize audit are packaged under polish-review-20261111/image-audit/. No supplier pack hero or native media assignment is replaced by these cart-display derivatives.

Source provenance: Blue is an exact supplier photograph; ten colors are generated reference-based edits; White is a user-authorized manual garment recolor, not a photographed white sample. White's source audit records 679 × 849 pixels, 122,873 changed garment pixels and zero changes outside the garment mask, before the later display normalization. Generated edits can vary in minor photographic details. Source files and the reproducible White script/mask/audit remain included. The invalid historical images/individual/grey.png is excluded; the valid Grey source is grey-matching-pose.png.

## Verification and remaining work

The latest local checks passed **32 frontend behavior checks, 22 protection simulations**, responsive cart checks at **320/393/430/1440px** including reduced 480px height, and isolated V10 benefit checks at those four widths. These are local simulations and layout checks, not Shopify transaction proof. Current deployment and final QA status are maintained in **polish-review-20261111/README.md**; previous revision folders are historical evidence.

Focused real Shopify draft QA passed at 393px and 430px for the four-legging offer plus the Black/Blue/Green sports-bra pack (variant 45330716229683). Four leggings plus default-on protection totaled $117.94; adding exactly one native $39.95 bra pack produced $157.89 and three visual bra rows, with Your bag (7). Opting out of protection produced $154.90 and persisted after reload. Removing one visual bra row removed the whole native pack, returning to $114.95. Final cleanup returned HTTP 200 and an empty cart was verified. No rate limit, checkout submission or order occurred. See polish-review-20261111/qa-draft/results.json. This supersedes the prior 429 gap for this focused cart path only; actual 2/6-legging-tier combinations, all other pack/size combinations and checkout-stage pricing remain release checks.

Expected clean 2/4/6-legging carts plus one bra pack: protection **OFF = $104.90 / $154.90 / $199.90**; **ON = $107.89 / $157.89 / $202.89**, before separately eligible tax/discount effects. Verify actual server/cart/checkout values before live release. All storefront automation must identify as **CelesteQAbot**.

Two customer-facing policy gaps remain: the refund policy excludes sale items despite the draft's 30-day money-back promise, and the shipping policy retains a $75 threshold despite qualifying free shipping. No policy was changed. Resolve those inconsistencies before live release. Product/variant mapping and draft readback do not certify every supplier child's current stock or all unrelated promotion interactions.
