# UltraSculpt V4 — unpublished copy review

Built from V3 on October 20, 2026. The scope covers the approved landing-page copy, purchase-selection layout, matching styled imagery and attributed supplier reviews. Supplier migration and launch remain separate.

## Shopify resources

- Source product: `8021469331507`; `square-hero-v3`.
- New product: `8021658697779`; **UltraSculpt High-Waisted Tummy Control Leggings V4.0**.
- New product status: **DRAFT**, zero published channels.
- New template: `templates/product.square-hero-v4.json`.
- Theme: `146535022643`, **SQUARE HERO PDP - review Oct 19 (DO NOT PUBLISH)**.
- Theme status: **UNPUBLISHED**.
- Edit product: https://admin.shopify.com/store/5k20rb-1r/products/8021658697779
- Edit template: https://admin.shopify.com/store/5k20rb-1r/themes/146535022643/editor?template=product.square-hero-v4

The private preview URL is intentionally not committed. Obtain a fresh product `onlineStorePreviewUrl`, retain its `preview_key`, and use the store's `https://celestelamour.com/products_preview` path with `preview_theme_id=146535022643`. The API-returned shopifypreview.com domain ignored that theme parameter in our check and showed the live theme's fallback template. Verify the rendered Shopify theme ID before reviewing.

## Implemented

- Approved hero: “A smoother silhouette. Comfort you can live in.”
- $49.95 two-pair BOGO throughout, without a manufactured comparison price or countdown.
- Separate visible color and size selectors for both pairs; repeated CTA preserves choices.
- Tummy shaping, soft stretch, opacity and two-pocket benefits.
- Everyday use → attributed supplier reviews → waistband explanation → coverage → pockets → measurement guidance → rotation value → details and service terms → nine FAQs → final CTA.
- Current sale-item return exclusion; shipping threshold and processing qualifications.
- Existing review counts retained. The inherited fit-percentage card is hidden on V4 only.
- Three new images created with the built-in image generation tool using the selected SINOPHANT catalog garment as reference: everyday styling, waistband/pocket detail and two folded pairs. The generated assets are explicitly described as styled/AI-assisted imagery, not customer photographs or performance demonstrations.
- Three short, exact Amazon review excerpts (22 words total), with author, date, captured variant, rating and source link. Visible attribution identifies them as SINOPHANT supplier product reviews, not Celeste transactions.
- The active V4 gallery now uses the new imagery; inherited V3 gallery/video content and chooser photo thumbnails are removed from this template. Legacy model measurements, fabric composition, proprietary construction, workout claims and promotional widgets remain omitted.
- Mobile square gallery, one image at a time with thumbnail and keyboard controls; two natural portrait images on desktop. The gallery always identifies Black as the shown color.
- Dedicated V4 layout, main section, styling and chooser: thirteen V4 theme files in total. The imagery/proof extension updated eight of those files. No shared original file was written.

## Deliberately unfinished for a future launch

- Product variants remain copied V3 samples, explicitly identified in the draft. This does **not** establish SINOPHANT size equivalence, color matching, stock, or fulfillment mapping. Inherited media still exists in the draft product record but no longer populates its V4 gallery or chooser.
- The chooser uses exact existing Full Length variant combinations for visual review, ignores draft stock status for display only, and makes **no cart or checkout requests**.
- The approved “Add my two pairs — $49.95” label appears after two valid choices. Clicking it states that selections were saved for review and nothing was added to the bag.
- Supplier child IDs, grouped sizes, all-color photography, garment label/care verification and physical garment demonstrations remain pending. New supplier review excerpts provide attributable owner experiences; actual Celeste customer proof remains distinct.
- Inherited review displays are preserved as requested, not certified as SINOPHANT-specific evidence.
- BOGO return eligibility, discount allocation, supplier delivery promises and commercial checkout testing remain unresolved.
- No product, theme, discount, campaign or global policy was published or activated.

## Evidence and recovery

- `before/`: captured V3 source files and shared dependencies.
- `baseline.json`: original product data and exact theme inventory.
- `duplicate-receipt.json`: draft duplication result and V4 variant IDs; private preview link redacted.
- `deployment-receipt.json`: writes, statuses, saved checksums and original-product comparisons.
- `build_v4.py`: reproducible main/template/layout transformation.
- `after/`: thirteen uploaded V4 theme files.
- `before-visuals/after/`: exact V4 files before the imagery/proof extension.
- `imagery/generated/`: three final generated image assets, also hosted on Shopify.
- `imagery/prompts.json`, `shopify-media.json` and `upload-receipt.json`: prompts, source purpose, Shopify file IDs/URLs and upload hashes.
- `customer-proof/proof-candidates.json`: exact review excerpts, variant provenance, source links, limitations and research contradictions.
- `visuals-deployment-receipt.json`: imagery/proof writes, final status and saved checksums.
- `qa/`: screenshots, interaction report and saved-file verification.

Desktop (1440px) and mobile (390px) checks passed: independent pair selections,
selection persistence, returns navigation, all 13 accordions, one mobile gallery
image at a time, no horizontal overflow, no broken visible images and no
JavaScript or Liquid errors. The initial ten-file build was verified against Shopify.
Shopify's platform scripts made four cart-attribution attribute updates;
no product additions, quantity changes or checkout actions occurred. The custom
V4 chooser makes no cart requests.

The imagery/proof extension has its own `qa/visuals-summary.json` and saved screenshots, including exact quote/source checks and the new mobile gallery. All thirteen current V4 files match the Shopify checksums. `verify_files.py` uses the latest deployment receipt when available.

The original product's title, description, status, template, tags, variants and metafields were re-read and matched this extension's starting snapshot. Original V3 template, main section and shared layout checksums also matched this extension's preflight baseline. Other work had changed the V3 template and main section since the initial V4 build, so the initial receipt remains a historical record. The original shared square-style snippet changed again during this extension, outside its eight-file V4-only write batch; this build preserved that change and uses its own cloned stylesheet.

To retire V4, leave the product draft or archive it and retain these files. No rollback of V3 or the live theme is needed because they were not edited by this build.

To restore the initial V4 copy preview, upload the relevant files from `before-visuals/after/` to the same unpublished theme. `build_v4.py` represents the initial main/template/layout transformation; `after/` is the current source of truth including the imagery extension.

Raster files remain local and on Shopify CDN, consistent with the repository's image exclusion rule. The GitHub backup includes their public CDN locations, hashes, prompts, source references and upload receipts so the final assets can be retrieved without regeneration.

## Source plan

The implementation follows `leggings-ad-library/scripts/landing-copy-snapshot/copy-plan.json` and `release-decisions.md`, also available in the research library:
https://leggings-ad-library.vercel.app/#/research/landing-page-copy%2Findex.html
