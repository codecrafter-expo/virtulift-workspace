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

The four upsell files are installed in draft theme **147176914995**. [Open the V10 draft preview](https://celestelamour.com/products/ultrasculpt-high-waisted-tummy-control-leggings-v10-0?preview_theme_id=147176914995). Live-theme hashes are unchanged.

## Review and handoff

Only four files under `after/` are theme targets:

1. `assets/sb-cart.js`
2. `assets/sb-cart.css`
3. `sections/sb-cart.liquid`
4. `snippets/sb-bra-pack-config.liquid`

Read `ARCHITECTURE.md` for cart/recovery behavior and `CLAUDE-LIVE-DEPLOY-PROMPT.md` for future scoped installation. Preparing this handoff does not authorize publication.

Fulfillment files: `catalog/shopify-autods-pack-map.csv` and `catalog/shopify-pack-metadata.json`. Supplier buy quantity is **1 pack containing 3 bras**. **AutoDS mapping, monitoring and auto-order setup have not been performed.**

## Validation and outstanding work

All 52 actual variants were verified with exact ASIN/pack/size, correct native media, $39.95 price and $69.99 compare-at. All 13 pack heroes were verified. The 17 local frontend simulations and local Function fixtures passed; no Function was changed/deployed.

**Local simulated UI review passed at 393px, 430px and 1440px**, with screenshots inspected. See `qa-local/qa-results.json` and the before-add, after-add and size-chart screenshots in `qa-local/`. This made zero store requests and validates local presentation only.

**Actual Shopify add acceptance, removal and checkout remain unverified because of HTTP 429.** The final 393px attempt confirmed the correct draft theme, but failed to clear the isolated QA cart; all three cleanup attempts also returned 429 (`qa-final/qa-393.json`). Cleanup could not be confirmed, the browser context was closed and no order was placed. A successful local simulation is not Shopify transaction proof.

Automatic smart collections: Best Sellers **295580172339**, Products **295896711219**, Free Item Code Eligible **305504780339**. Legacy B2G1 collection **300378325043** is absent. Other promotion interactions still require actual checkout validation.

Open [REVIEW.html](REVIEW.html) for the four available individual model-pose images: **Black** (generated), **Blue** (exact supplier original, `images/individual/blue.jpg`), **Green** (generated), and **Colony Blue** (generated). Eight of 12 colors remain pending after generation blocks: White, Grey, Light Grey, Brown, Red, Dark Blue, Plum Red, and Quetzal Green. `grey.png` is an invalid, misclassified supplier Black image and is **not used**. The draft configuration maps only the four valid individual colors. All 13 exact supplier pack heroes are available.

The user confirmed **keep the matching pose**. Do not substitute genuine supplier photos in different poses. A fresh White edit using the verified Blue supplier original was also rejected at output; see `images/individual/latest-retry.json`. The eight missing images remain on hold and the full 12-color set is not complete.

Expected clean 2/4/6-legging carts plus the bra pack: **$104.90 / $154.90 / $199.90**, before separately eligible tax/discount effects. Validate against actual cart and checkout before live deployment. All storefront automation must use **CelesteQAbot**.
