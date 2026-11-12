# UltraSculpt™ Sports Bras cart draft

This package replaces the V10 tank upsell with a fixed supplier **3-bra pack at $39.95**. It uses **+ Add**, an explicit size choice and a supplier size-chart popup. The added pack displays **1 paid + 2 $0.00 rows**, backed by **one Shopify line, quantity 1**. The existing checkout footer and total presentation are preserved.

## Catalog

- Product `8065744306227`, handle `ultrasculpt-sports-bras-3-pack`
- **UNLISTED**; current publications: Online Store **142076444723**, Microsoft Copilot **155926724659**, Meta AI **162645049395**
- **52 variants:** 13 exact supplier packs × S/M/L/XL
- **$39.95 per pack**; requested compare-at **$69.99 per pack**
- Nikuja Amazon parent `B0DNM18X26`; exact child ASINs as SKUs
- Existing supplier reference product and old tank unchanged

UNLISTED is store-level visibility, not a private draft product. Shopify automatically enabled both AI channels. A connector attempt to remove only those two was blocked: “Unpublishing is blocked to prevent accidental storefront catalog removal.” No bypass was attempted; remove them manually in Shopify Admin if desired. Do not describe this as Online Store only.

The four upsell files are installed in draft theme **147176914995**, which remains **UNPUBLISHED**. The compact revision and all 12 individual-image URLs were verified in the final draft configuration. The existing cart section remains unchanged in this revision. [Open the V10 draft preview](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995). The three checked live-theme files in **146022301747** retain their previous hashes; see `compact-update/theme-before.json` and `compact-update/theme-after.json`.

## Review and handoff

Only four files under `after/` are theme targets:

1. `assets/sb-cart.js`
2. `assets/sb-cart.css`
3. `sections/sb-cart.liquid`
4. `snippets/sb-bra-pack-config.liquid`

Read `ARCHITECTURE.md` for cart/recovery behavior and `CLAUDE-LIVE-DEPLOY-PROMPT.md` for future scoped installation. Preparing this handoff does not authorize publication.

Fulfillment files: `catalog/shopify-autods-pack-map.csv` and `catalog/shopify-pack-metadata.json`. Supplier buy quantity is **1 pack containing 3 bras**. **AutoDS mapping, monitoring and auto-order setup have not been performed.**

## Validation and outstanding work

All 52 actual variants were verified with exact ASIN/pack/size, correct native media, $39.95 price and $69.99 compare-at. All 13 pack heroes and all 12 individual-color URLs were verified, with no missing color mappings across the 13 packs. The **23 local frontend checks** and local Function fixtures passed; no Function was changed/deployed. The compact selector ranks exactly three genuine supplier packs against the leggings colors and filters by the selected available size; it does not create new color combinations.

**Local simulated UI checks for the newer compact selector passed at 393px, 430px and 1440px.** See `compact-update/qa-local/qa-results.json` and its before-add, after-add and size-chart screenshots. The 393px report records a 148.25px upsell card, inline controls, the compare-at above the offer price, no overflow, one simulated native pack line and three visual rows. This made zero store requests; it validates local behavior and presentation, not actual Shopify acceptance. Earlier review results remain under `qa-local/` for provenance.

**Actual Shopify bra-add acceptance, removal and checkout remain unverified because of HTTP 429.** The latest 393px attempt confirmed the correct draft theme and successfully cleared the isolated QA cart (HTTP 200), but the initial leggings `POST /cart/add.js` returned 429 before the bra Add action could be tested. There was no add retry or order. Final cleanup also returned 429 on all three bounded attempts; an empty cart could not be confirmed and the isolated browser context was closed (`compact-update/qa-draft/qa-393.json`). A successful local simulation is not Shopify transaction proof.

Automatic smart collections: Best Sellers **295580172339**, Products **295896711219**, Free Item Code Eligible **305504780339**. Legacy B2G1 collection **300378325043** is absent. Other promotion interactions still require actual checkout validation.

Open [REVIEW.html](REVIEW.html) for **all 12 available matching-pose colors**: Black, White, Blue, Green, Colony Blue, Brown, Grey, Light Grey, Dark Blue, Quetzal Green, Red and Plum Red. Blue is the exact supplier original (`blue.jpg`); ten colors are generated edits reviewed against the source pose and supplier colors. **White is a user-authorized manual, non-generative garment recolor (`white-manual.png`), not a photographed white sample.** Grey uses `grey-matching-pose.png`; the older misclassified `grey.png` is excluded. All 13 exact supplier pack heroes remain available.

White's reproducible `manual-recolour.cjs` applies a luminance remap inside a garment mask to preserved `manual-source.png`. The audit records **679 × 849 pixels, 122,873 changed pixels and zero changed pixels outside the mask**. Source, mask, overlay and `white-manual-audit.json` are packaged for inspection. Generated edits may vary in minor photographic details; White preserves the original non-garment pixels exactly. Earlier image-tool failures remain in the prompt logs as historical evidence, not outstanding image gaps. Successful retries do not prove why previous requests were blocked.

Expected clean 2/4/6-legging carts plus the bra pack: **$104.90 / $154.90 / $199.90**, before separately eligible tax/discount effects. Validate against actual cart and checkout before live deployment. All storefront automation must use **CelesteQAbot**.
