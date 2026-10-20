# UltraSculpt V4 — unpublished copy review

Built from V3 on October 20, 2026. The scope is the approved landing-page copy and its purchase-selection layout, not a supplier migration or launch.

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
- Everyday use → waistband explanation → coverage → pockets → measurement guidance → rotation value → details and service terms → nine FAQs → final CTA.
- Current sale-item return exclusion; shipping threshold and processing qualifications.
- Existing review counts retained. The inherited fit-percentage card is hidden on V4 only.
- No-roll imagery excluded from V4's gallery. Legacy model measurements, fabric composition, proprietary construction, workout claims and promotional widgets omitted from the active V4 argument.
- Mobile square gallery, one image at a time; the inherited forced desktop square styling is confined to mobile in the cloned stylesheet.
- Dedicated V4 layout, main section, styling and chooser. All ten uploaded files have new V4 names. No shared original file was written.

## Deliberately unfinished for a future launch

- Product variants and media are copied V3 samples, explicitly identified in the draft. This does **not** establish SINOPHANT size equivalence, color matching, stock, or fulfillment mapping.
- The chooser uses exact existing Full Length variant combinations for visual review, ignores draft stock status for display only, and makes **no cart or checkout requests**.
- The approved “Add my two pairs — $49.95” label appears after two valid choices. Clicking it states that selections were saved for review and nothing was added to the bag.
- Supplier child IDs, grouped sizes, actual product photography, garment label/care verification, pocket demonstration and attributable customer proof remain pending.
- Inherited review displays are preserved as requested, not certified as SINOPHANT-specific evidence.
- BOGO return eligibility, discount allocation, supplier delivery promises and commercial checkout testing remain unresolved.
- No product, theme, discount, campaign or global policy was published or activated.

## Evidence and recovery

- `before/`: captured V3 source files and shared dependencies.
- `baseline.json`: original product data and exact theme inventory.
- `duplicate-receipt.json`: draft duplication result and V4 variant IDs; private preview link redacted.
- `deployment-receipt.json`: writes, statuses, saved checksums and original-product comparisons.
- `build_v4.py`: reproducible main/template/layout transformation.
- `after/`: ten uploaded V4 theme files.
- `qa/`: screenshots, interaction report and saved-file verification.

Desktop (1440px) and mobile (390px) checks passed: independent pair selections,
selection persistence, returns navigation, all 13 accordions, one mobile gallery
image at a time, no horizontal overflow, no broken visible images and no
JavaScript or Liquid errors. All ten local V4 file checksums match Shopify.
Shopify's platform scripts made four cart-attribution attribute updates;
no product additions, quantity changes or checkout actions occurred. The custom
V4 chooser makes no cart requests.

The original product's title, description, status, template, tags, variants and metafields were re-read and matched the starting snapshot. Original V3 template, main section and shared layout checksums also matched. The original shared square-style snippet changed during parallel work; this build did not write it and uses its own cloned stylesheet.

To retire V4, leave the product draft or archive it and retain these files. No rollback of V3 or the live theme is needed because they were not edited by this build.

## Source plan

The implementation follows `leggings-ad-library/scripts/landing-copy-snapshot/copy-plan.json` and `release-decisions.md`, also available in the research library:
https://leggings-ad-library.vercel.app/#/research/landing-page-copy%2Findex.html
