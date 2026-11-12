# Cart and V10 benefit polish — draft review

This revision is restricted to unpublished theme **147176914995**. The live theme is **146022301747**. Do not publish the draft theme or replace the entire live theme.

## Cart polish

Aggregate crossed-out compare value and payable total are both **15px**, with weights **400** and **600**. Each leggings cart row is titled **UltraSculpt™ Leggings**. Added individual sports-bra rows match the leggings’ square image frame: 76px normally, 64px at viewport heights up to 820px, and 56px at heights up to 660px. These are height breakpoints, not mobile-width breakpoints. At the actual 393 × 852 and 430 × 932 viewports, both bra and leggings images measured 76 × 76px. The upsell supplier-pack hero frame is unchanged. No garment-only image or new pose is substituted.

Protection information uses this exact approved copy:

- **We've Got You Covered** — For loss, damage, theft, missing or wrong items, return to sender, and other carrier mistakes.
- **No-Hassle Replacements** — Get fast replacements on easily approved claims.

The description of dedicated UNLISTED protection product **8066080047155** has already been aligned with the approved popup copy. Its **$2.99 price** and variant identity are unchanged, and the original $4.95 product is untouched. Evidence: protection-product-description.html and protection-product-copy-audit.json. This product metadata update is separate from theme publication.

Cart local checks passed **32 frontend checks and 22 protection simulations**. Responsive cart checks passed at 320/393/430/1440px, including reduced 480px viewport height. All six staged files now match the installed draft hashes in theme-inventory-after.json. The final full inventory still contains seven differences, and every live-theme file hash is unchanged. All 12 square gray image outputs are mapped in the installed sports-bra config; refreshed local image-layout QA passed, and focused native storefront cart QA passed at 393px and 430px.

## Cart image normalization

All 12 individual cart photos now use **1024 × 1024** square display derivatives, with background **#D9DFE5** sampled from the approved leggings photo. The existing pose and garment are retained. The garment core is protected during background replacement; cropping/resizing follows, so the final resized derivative is not claimed pixel-identical to the source. The White mask specifically preserves the white garment. Native supplier pack hero media is unchanged. Evidence: image-audit/square-grey-manifest.json, mask proofs and preserved source images; outputs are under images/cart-square-grey/.

## V10 product benefits

The main product-benefit block now contains these exact labels in two columns and two rows:

| First column | Second column |
|---|---|
| Tummy Control Waistband | Anti-Slip Waistband |
| Ultra-Stretch Comfort | Perfect Fit For All |

The outline icons retain the existing **#009370** green. Labels stay on one line. Type is 12.5px on desktop, 12px on ordinary mobile widths and 11.5px on widths up to 379px. At the narrowest widths, a slightly wider first column accommodates the longest wording without cropping or wrapping. The separate four assurances under Add to Cart remain unchanged.

`build_pdp_benefits.py` uses the fresh exact draft snapshot at `before/draft/sections__clx-square-pdp-v10.liquid`. It changes only the main benefit markup and adds V10-scoped CSS; the schema and all other section content are preserved. The builder verifies that reversing those two changes recovers the original bytes. Do not rerun the older protection assurance builder over this later section.

Local component checks passed at **320, 393, 430 and 1440px**, with two rows, single-line labels, no clipping or horizontal overflow, and matching icon colors. Screenshots at 320px and 393px were visually inspected. Evidence: `qa-pdp-benefits/results.json` and `pdp-benefits-build.json`. This fixture loads the existing V10 opening styles with the Arial fallback; it makes zero storefront requests. These checks do not prove actual Shopify cart or checkout behavior.

## Fresh full-theme comparison

The initial complete inventory found **620 draft files** and **618 live files**, with exactly **seven differences** (`theme-inventory-before.json`). Six are the reviewed deployment scope:

- `assets/sb-cart.js`
- `assets/sb-cart.css`
- `assets/theme.js` — marked last-product tracker only
- `sections/sb-cart.liquid`
- `sections/clx-square-pdp-v10.liquid` — approved V10 benefit and under-ATC assurance changes only
- `snippets/sb-bra-pack-config.liquid`

The seventh difference is `snippets/sb-tank-trio-config.liquid`, present only in draft. The reviewed cart disables the former tank-trio feature and renders the sports-bra configuration. Do not copy the obsolete tank snippet merely to make theme inventories match; preserve the six-file scope unless an actual required dependency is independently demonstrated. The final inventory/readback is theme-inventory-after.json. It confirms the same seven differences, six reviewed files matching the staged outputs, and all 618 live-file hashes unchanged. No live theme was updated.

## Remaining release checks

Focused real Shopify draft QA passed at 393px and 430px for the four-legging offer plus the Black/Blue/Green sports-bra pack (variant 45330716229683). Four leggings plus default-on protection totaled $117.94; adding exactly one native $39.95 bra pack produced $157.89 and three visual bra rows, with Your bag (7). Opting out of protection produced $154.90 and persisted after reload. Removing one visual bra row removed the whole native pack, returning to $114.95. Final cleanup returned HTTP 200 and an empty cart was verified. No rate limit, checkout submission or order occurred. See polish-review-20261111/qa-draft/results.json. This supersedes the prior 429 gap for this focused cart path only; actual 2/6-legging-tier combinations, all other pack/size combinations and checkout-stage pricing remain release checks.

Existing refund-policy sale exclusions and shipping-threshold text still require alignment with the promised guarantee/free-shipping offer before live release. No policies are changed by this draft work.
