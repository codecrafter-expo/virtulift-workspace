# UltraSculpt V2.0 storefront availability repair

Completed October 25, 2026. User authorized fixing V2.0 plus-size availability, keeping monitoring off and leaving V3.0 unchanged.

## Findings

- Shopify Admin reported all 96 variants available, but the loaded storefront serialized all 96 as unavailable.
- All 96 used AutoDS Free Shipping (94263836723). Its location group contained no locations, while inventory was assigned to location 75414175795.
- V2.0 custom.pdp_variant_matrix contained 270 rows copied from another product. None of its variant IDs belonged to V2.0. The shared picker adds matrix rows when that matrix is larger than the Liquid list, allowing unrelated variants to influence buttons.
- The pre-mapping audit did not capture shipping profiles or storefront availability, so it does not establish when these two problems first originated.

## Scoped repair

- Created UltraSculpt V2.0 - Free Shipping (97553055795) with the active inventory location and the existing unconditional $0 USD Rest of World shipping configuration. Associated only the 96 V2.0 variant IDs.
- Replaced only V2.0's custom.pdp_variant_matrix with its actual 96 IDs, six colors, two lengths, eight sizes and corresponding prices. Used compareDigest to guard against overwriting a concurrent metafield edit.
- No theme file changes, no inventory policy/quantity changes, no V3.0 writes, no AutoDS support contact, no purchases or cart changes.

## Verification

- Live browser used a custom User-Agent containing CelesteQAbot/1.0, configured before navigation.
- Checked all 36 plus-size buttons (2XL/3XL/4XL x six colors x two lengths): all enabled, Add to Bag enabled.
- Selected 4XL across every color/length pair and verified the browser URL resolved to the expected V2.0 variant ID. Explicit Black 7/8 selections also verified 2XL and 3XL IDs. See button-qa.json.
- Final Admin readback: all 96 available and assigned to the V2-specific profile; matrix has 96 matching rows.
- V3.0 product/variant readback exactly matched its pre-repair snapshot.
- Reloaded AutoDS V2.0: Stock Monitoring 0 and Price Monitoring 0. Auto Order remains 1; no order action was taken.
- Screenshot plus-sizes-available.png and raw diagnostic HTML are local evidence only; not versioned.

## Rollback evidence

profiles-matrix-before.json preserves the original matrix and shipping-profile configuration. old-free-shipping.json records the original free rate. Reverting would reintroduce the unavailable storefront state; do not do so without a reason. Mutation receipts record the new profile and metafield save.
