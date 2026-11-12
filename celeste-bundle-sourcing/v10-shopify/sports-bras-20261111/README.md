# UltraSculpt™ Sports Bras cart draft

This package replaces the V10 tank upsell with a fixed supplier **3-bra pack at $39.95**. It uses **+ Add**, an explicit size choice and a supplier size-chart popup. The added pack displays **1 paid + 2 $0.00 rows**, backed by **one Shopify line, quantity 1**. The paid row reads **Buy 1, Get 2 FREE**. The Your bag / Keep shopping header and footer stay visible. A compact qualifying free-shipping bar scrolls above the items; the former sticky savings strip is removed. The footer shows Total, Savings as a minus amount, Shipping and Checkout Securely, without repeating the payable amount in the button. **Keep shopping** returns to the last visited same-origin product and selected variant.

The preceding approved **draft-only** shipping-bar revision replaces the old sticky green savings strip with a compact **You've unlocked FREE SHIPPING!** bar above the cart items, shown only when shipping qualifies. This bar scrolls with the items. The **Your bag / Keep shopping** header and footer stay pinned. Hide only the cart item scroller’s visible scrollbar; retain overflow scrolling, wheel/touch navigation and reachable content. Local touch scrolling passed at 320px, 393px and 430px; desktop wheel scrolling passed at 1440px, with header/footer pinned. Footer order is **Total → Savings → Shipping → Checkout Securely**. The existing aggregate compare value is struck through immediately left of payable; both are **18px**, with comparison weight **400** and payable weight **600**. The Savings and Shipping labels use **#07594b**. Savings displays a **minus amount**. The payable amount appears once and the button contains no price. A decorative white lock (16 × 18px) precedes Checkout Securely with an 8px gap; icon and text are centered together. Keep the accessible button label exactly Checkout Securely. Reuse existing authoritative compare, savings, shipping eligibility and payable calculations; a native bra pack counts once despite three visual rows. The shipping-bar revision’s draft installation/readback and refreshed QA passed: **31 behavior checks** and **four simulated cases / 12 states at 320px, 393px, 430px and 1440px** (`shipping-unlocked-review/`). The states cover initial, scrolled and reduced viewport height; zero storefront requests or orders. Draft approval does not authorize live installation.

## Current protection revision

The newest approved draft revision adds an optional, default-on **$2.99 Package Protected** switch, with **Covers damage, loss & theft in transit.** and a details control. Celeste L’Amour handles claims; the existing $4.95 protection product is unchanged. The cart reassurance becomes a dollar icon and **30-day money-back guarantee**. V10 alone replaces the two under-Add-to-Cart bullets with four equal columns: **Secure Payments / Customer Support / 30-Day Guarantee / Free Shipping**, matching 24px green outline icons and no more than two text lines. Current draft readback matches the four newly changed files; draft **147176914995** remains **UNPUBLISHED** and the four checked live files in **146022301747** are unchanged (protection-review/theme-readback.json). **22 protection behavior simulations**, **31 existing cart behavior checks**, cart visual checks at **320/393/430/1440px**, and isolated V10 reassurance checks at those four widths passed. Actual Shopify transaction acceptance remains unverified; the completed browser run was blocked by HTTP 429 before an add request. No live-theme change or order is implied.

Dedicated protection product **8066080047155**, variant **45331661324339**, is nonphysical, UNLISTED, Online Store available and $2.99. The original $4.95 product is untouched. See protection-review/README.md for scope and current verification status.

**Pre-live policy alignment:** the fresh current refund policy excludes sale items, which conflicts with the requested 30-day money-back wording for these sale bundles. The current shipping policy still states a $75 free-shipping threshold, while eligible draft offers promise free shipping. Resolve these customer-facing policy inconsistencies before live release; no policy has been changed by this draft task. This is a concrete release gap, not a reason to stop the authorized draft work.

## Catalog

- Product `8065744306227`, handle `ultrasculpt-sports-bras-3-pack`
- **UNLISTED**; current publications: Online Store **142076444723**, Microsoft Copilot **155926724659**, Meta AI **162645049395**
- **52 variants:** 13 exact supplier packs × S/M/L/XL
- **$39.95 per pack**; requested compare-at **$69.99 per pack**
- Nikuja Amazon parent `B0DNM18X26`; exact child ASINs as SKUs
- Existing supplier reference product and old tank unchanged

UNLISTED is store-level visibility, not a private draft product. Shopify automatically enabled both AI channels. A connector attempt to remove only those two was blocked: “Unpublishing is blocked to prevent accidental storefront catalog removal.” No bypass was attempted; remove them manually in Shopify Admin if desired. Do not describe this as Online Store only.

The preceding five-file shipping-bar revision matched installed draft theme **147176914995**, which remains **UNPUBLISHED** (`shipping-unlocked-review/deployment-verification.json`). Current shipping-bar readback and QA passed. Global navigation and bra configuration are outside this presentation change; all 12 image URLs remain configured. [Open the V10 draft preview](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995). Current verification found the three checked live cart files unchanged in **146022301747**. No live update is authorized here.

## Review and handoff

Six files under `after/` are theme targets:

1. `assets/sb-cart.js`
2. `assets/sb-cart.css`
3. `sections/sb-cart.liquid`
4. `snippets/sb-bra-pack-config.liquid`
5. `assets/theme.js` — append/update only the marked last-product tracker in a fresh live copy
6. `sections/clx-square-pdp-v10.liquid` — only the V10 under-ATC reassurance block and scoped CSS

Read `ARCHITECTURE.md` for cart/recovery behavior and `CLAUDE-LIVE-DEPLOY-PROMPT.md` for future scoped installation. `DEPLOY-FILES.json` records the six reviewed files, verified hashes and per-file evidence. The global tracker preserves the 104,757-byte original asset and appends only a 2,061-byte marked block; do not overwrite newer live work with the packaged global file. Preparing this handoff does not publish anything.

Fulfillment files: `catalog/shopify-autods-pack-map.csv` and `catalog/shopify-pack-metadata.json`. Supplier buy quantity is **1 pack containing 3 bras**. **AutoDS mapping, monitoring and auto-order setup have not been performed.**

## Validation and outstanding work

All 52 actual variants were verified with exact ASIN/pack/size, correct native media, $39.95 price and $69.99 compare-at. All 13 pack heroes and all 12 individual-color URLs were verified, with no missing color mappings across the 13 packs. The **31 local frontend checks** and local Function fixtures passed; no Function was changed/deployed. The compact selector ranks exactly three genuine supplier packs against the leggings colors and filters by the selected available size; it does not create new color combinations.

**Local simulated UI checks for the newer compact selector passed at 393px, 430px and 1440px.** See `compact-update/qa-local/qa-results.json` and its before-add, after-add and size-chart screenshots. The 393px report records a 148.25px upsell card, inline controls, the compare-at above the offer price, no overflow, one simulated native pack line and three visual rows. This made zero store requests; it validates local behavior and presentation, not actual Shopify acceptance. Earlier review results remain under `qa-local/` for provenance.

**The prior pinned header/footer revision passed 10 local cases and 30 scroll states:** drawer and cart page at 320, 375, 393, 430 and 1440px (`sticky-footer/qa-after/results.json`). Header, savings strip and footer stayed visible; first/last items and upsell remained reachable, with no overlap or changed amounts. **16 local navigation fixtures passed** (`tests/cart-navigation-results.json`), including selected variants, intermediate collection/cart pages, history/BFCache, blocked storage and rejection of external/cart/checkout destinations. These checks made zero storefront requests. The intermediate single-total checks are historical; the Total/compare results are also historical. Current shipping-bar checks are under `shipping-unlocked-review/`.

**Actual Shopify acceptance remains unverified.** The latest completed browser test loaded the correct draft and rendered the four PDP assurances at 393px. The initial isolated-cart clear returned HTTP 200; a background product prefetch and then /cart.js returned HTTP 429 before any /cart/add request was recorded. The final cleanup clear also returned 429, so empty-cart cleanup is unverified. No checkout or order was submitted; the 430px browser run was skipped and the isolated context was closed. See protection-review/qa-shopify/results.json and shopify-393.json. Actual protection/bra add, removal, checkout remain unverified; local simulations and theme readback are not transaction proof.

The real 393px PDP screenshot predates the icon-color correction. The final section explicitly fixes SVG color/stroke to #07594b, passed local tests against conflicting theme rules, and was installed/read back at MD5 8bdb346c647402c28e348f4abde16c2d. No post-correction storefront visual rerun was attempted after the 429 block.

A later single-request CelesteQAbot check loaded the correct unpublished draft with HTTP 200 and verified the rendered protection config: enabled/available true, product 8066080047155, variant 45331661324339, price 299 cents. That check made no cart mutation or order. It stopped before native-cart testing because the HTML exposed only $64.95 variants and no $114.95 fixed-pack variant/config source; no variant was guessed. This verifies configuration only, not add/remove/checkout (protection-review/qa-sequential/config-results.json).

Automatic smart collections: Best Sellers **295580172339**, Products **295896711219**, Free Item Code Eligible **305504780339**. Legacy B2G1 collection **300378325043** is absent. Other promotion interactions still require actual checkout validation.

Open [REVIEW.html](REVIEW.html) for **all 12 available matching-pose colors**: Black, White, Blue, Green, Colony Blue, Brown, Grey, Light Grey, Dark Blue, Quetzal Green, Red and Plum Red. Blue is the exact supplier original (`blue.jpg`); ten colors are generated edits reviewed against the source pose and supplier colors. **White is a user-authorized manual, non-generative garment recolor (`white-manual.png`), not a photographed white sample.** Grey uses `grey-matching-pose.png`; the older misclassified `grey.png` is excluded. All 13 exact supplier pack heroes remain available.

White's reproducible `manual-recolour.cjs` applies a luminance remap inside a garment mask to preserved `manual-source.png`. The audit records **679 × 849 pixels, 122,873 changed pixels and zero changed pixels outside the mask**. Source, mask, overlay and `white-manual-audit.json` are packaged for inspection. Generated edits may vary in minor photographic details; White preserves the original non-garment pixels exactly. Earlier image-tool failures remain in the prompt logs as historical evidence, not outstanding image gaps. Successful retries do not prove why previous requests were blocked.

Expected clean 2/4/6-legging carts plus the bra pack with protection **OFF**: **$104.90 / $154.90 / $199.90**. With the $2.99 protection **ON**: **$107.89 / $157.89 / $202.89**, before separately eligible tax/discount effects. Validate against actual cart and checkout before live deployment. All storefront automation must use **CelesteQAbot**.
