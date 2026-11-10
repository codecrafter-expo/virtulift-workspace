# V10 Add to Cart - 10 November 2026

## Implementation and activation

V10 now resolves each chosen colour, length and size to an available variant, sends
one batched add, checks Shopify's actual group total and free lines, and opens the
existing bag. Duplicate clicks are guarded. Failure cleanup targets only the newly
added bundle. Cart removal removes the complete bundle and preserves unrelated
items. V7/V8 source templates and the main product gallery are unchanged.

After explicit user approval, checkout app version `v10-cart-20261110`
(`1202916360193`) was released. An independent Shopify CLI read confirmed ACTIVE.
The V10-only prices are 2 pairs $64.95, 4 pairs $114.95, and 6 pairs $159.95.
All 96 V10 variants have the required $64.95 base price. Inventory policy and
fulfillment mappings were not changed.

## Passed evidence

- 15 mocked client checks: validation, matching variants, free lines, duplicate
  clicks, wrong pricing, ambiguous network results, and isolated rollback.
- 26 V10 Function tests and 13 existing Function regression tests.
- Compiled Function execution: six pairs total $159.95 with three free lines.
- 132 mocked browser checks at 393px and 1440px, all tiers with mixed/all-black
  selections. Correct IDs, lengths/sizes, one add per double-click, bag labels,
  complete bundle removal, preserved unrelated item, and unchanged main gallery.
- Zero real cart writes from browser QA, zero untagged store requests, no orders.
- All 11 other UI extension bundles byte-identical to the previous app release;
  app configuration, other Functions, and extension identities preserved.

Detailed browser evidence: `qa-mocked/summary.json` and `qa-mocked/results.json`.
Screenshots explicitly display a MOCKED CART watermark. They are not evidence of
Shopify-applied production prices.

## Still required before customer launch

V10 remains DRAFT. A real isolated bot-labelled add returned HTTP 422, "Cannot
find variant"; cleanup confirmed no own lines remained. The MAIN theme still
has no V10 template. Shopify's connector rejected live theme writes; no alternate
route was used. The manual 28-file transfer package includes the scoped shared
cart patch. Install those files, then assign/activate/publish only V10 as already
authorized, and test real cart/checkout totals for every tier without placing an
order. Actual `/cart` document reload and real Shopify pricing remain unverified.

Current client supports the USD storefront. Converted currencies and conflicting
line discounts fail the exact-price check instead of silently accepting a different
price. A stalled fetch has no explicit client timeout; transport failure recovery
was tested, but a permanently pending connection can require reloading.

## Rollback

Return V10 to DRAFT first. Restore only the files in the transfer manifest and the
shared cart backup after checking for intervening edits. Prior app version:
`delivery-dates-live-20261024`. Prior V10 variant prices:
`product-prices-before.json`. Do not replace or publish the entire draft theme.
