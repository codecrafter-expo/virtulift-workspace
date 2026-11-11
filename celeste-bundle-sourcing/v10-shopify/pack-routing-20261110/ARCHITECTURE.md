# V10 supplier-pack routing architecture

Updated 10 November 2026 after inspecting published V10 and all three live cart offers. This package stages the replacement; it does not deploy it. V10 is already ACTIVE on MAIN theme 146022301747. The three supplier-pack products remain DRAFT and their AutoDS connections are pending.

## Required result

For a verified premade selection, Shopify must receive one ordinary product variant at quantity **1**. That unit is one supplier-manufactured 2-, 4-, or 6-pack, not one legging. AutoDS then maps that variant to the exact Amazon child ASIN for the complete pack and chosen supplier size. The Shopify order can still contain other unrelated items; the requirement is one pack line, not an entirely separate customer order.

| Offer | Shopify pack quantity | Physical garments | Pack sale price |
|---|---:|---:|---:|
| Buy 1 Get 1 FREE | 1 | 2 | $64.95 |
| Buy 2 Get 2 FREE | 1 | 4 | $114.95 |
| Buy 3 Get 3 FREE | 1 | 6 | $159.95 |

## Why a native component bundle is the wrong route

Shopify documents that Shopify Bundles orders expose individual component SKUs, and component lines remain separate for fulfillment. It does not establish the desired single pack SKU. [Shopify Bundles](https://help.shopify.com/en/manual/products/bundles/shopify-bundles), [bundle considerations](https://help.shopify.com/en/manual/products/bundles/eligibility-and-considerations).

AutoDS distinguishes merchant-created combinations from a pack sold by the supplier as one product: supplier packs are supported; Shopify-created bundles of separate supplier items are not supported for automatic ordering. Its SKU and Buy ID are distinct fields, and variant supplier changes need the correct Buy ID, supplier and warehouse region. Imported option structures must remain compatible. [AutoDS Shopify products](https://help.autods.com/en/articles/17698186-shopify-products-in-autods-setup-sync-and-troubleshooting), [variant editing](https://help.autods.com/en/articles/12699792-products-and-drafts-pages-manage-filter-and-edit-your-listings).

The recommendation below is an implementation inference from those documented behaviors and the current V10 code.

## Minimal product and mapping model

Use three dedicated ordinary pack products, one per supplier/pack size, rather than editing existing individual-legging V10 variants. Each should contain only verified source color-pack and size variants. Prefer preserving supplier option structures through AutoDS import/mapping; the storefront can show friendly labels without renaming those source attributes.

Each mapping row needs:

- Stable preset ID (`two-1` etc.) and the exact color multiset, including duplicates.
- Physical garment count (2/4/6), Shopify pack variant ID and unique SKU.
- Exact supplier size and actual length/style, not just storefront aliases.
- Amazon child ASIN, direct child URL, supplier `Amazon US`, warehouse region.
- Supplier buy quantity **1** and exact number of garments received.
- Source evidence/time, availability status, and explicit approval status for any alias.

Example SKU format: `CLX-P6-SIX4-XL-FULL`. The SKU is an internal stable identifier; it is not the Amazon Buy ID. Do not create placeholders for unverified or missing size/length combinations. Do not count six physical garments as six Shopify inventory units for a pack variant.

Use trusted configuration/metafields to connect approved preset+fit to real pack variant IDs. Client line properties may describe the selection, but must not supply authoritative prices or override supplier mappings.

## V10 cart changes required

Current `clx-v10-cart-entry.js` always builds 2/4/6 individual pairs. Current `clx-v10-cart.js` requires that many lines, exact selected variants, and 1/2/3 zero-price lines. A mapping spreadsheet alone cannot change this order structure.

The user chose fixed supplier packs only on 10 November. Replace the V10 add-to-cart path with a distinct pack request, keeping the legacy component files unchanged for the earlier versions:

1. Snapshot all pair colors and the shared size/length.
2. Resolve the complete color **multiset**, tier and approved fit to a trusted pack variant. A stale highlighted preset must not be sufficient. Reordering the same colors may match, but duplicate counts must be identical.
3. Require the exact pack variant to be available and its price to equal the tier price. If the mapping is absent, unapproved, or incompatible, do not route to the pack.
4. Add one pack variant, `quantity: 1`, using Shopify's locale-aware Ajax cart route. Display the full pack contents as helpful line properties. Use a unique request/group property for own-attempt recovery and duplicate protection.
5. Verify the returned cart contains exactly one new pack line with quantity 1, correct variant, and the expected pack price. The original n-free-line assertion is not applicable to this path: the bundle price includes the free garments inside the single SKU.
6. Preserve the current bag appearance with 2/4/6 presentation rows, alternating paid and FREE. The narrowly scoped `staged-cart` adapter expands only the renderer's in-memory view of the pack. It does not expand Shopify cart items, mutate order lines, or emit component analytics items. Every visible Remove bundle control targets the same real parent line key. Header garment count is presentational; Shopify quantity remains one pack.

## Live cart presentation contract

The live reference is recorded in `live-cart-reference/live-inspection.json` and six mobile/desktop screenshots. The current live `sb-cart.js` and `sb-cart.css` are saved under `live-cart-reference/admin-assets`. Keep that CSS unchanged. The nine-file installation consists of the eight V10 UI files plus the single shared cart JavaScript adapter, all built from current MAIN snapshots. Re-fetch and compare those files before installing, because this is a live store and subsequent changes must be merged rather than overwritten.

Each verified route includes `presentation` metadata: literal supplier colours, exact supplier size, valid length when supplied, and existing Shopify cart image URLs. The resolver serializes it into private `_clx_pack_view` on the one real cart item. The adapter recognizes only the three dedicated pack product IDs. It reuses the existing row markup for product photos, option text, paid prices, FREE styling, badges and removal controls. Literal supplier colours replace marketing aliases where they differ; the chosen photos remain existing store assets rather than evidence of exact shade equivalence.

The authoritative parent `final_line_price` is allocated across the paid presentation rows with exact cent rounding; the FREE rows remain zero. For one pack this is $64.95, $57.48 + $57.47, or $53.32 + $53.32 + $53.31. These rows are never supplier items. Legacy products retain their original renderer and cart behavior. Bad presentation metadata falls back to the ordinary parent row; the add resolver rejects missing/inconsistent metadata before submitting a new pack.

Standard Shopify checkout will show one actual pack line and its contents properties. The theme's visual rows do not imply an identical expanded native checkout. Neither a screenshot nor a correct cart response proves an AutoDS order was ingested.

Shopify's Ajax API adds variant IDs with explicit quantity and optional line properties; it does not transform selected component lines into an AutoDS supplier pack. [Shopify Cart API](https://shopify.dev/docs/api/ajax/reference/cart).

There is no custom or individual-pair fallback in the requested V10 pack experience. Customers must choose an available preset pack and its verified fit. Keep the product images and gallery interactions, but disable independent color/size changes that would alter that pack. A customized combination that no longer equals the preset must fail closed, not retain its ASIN or produce individual lines. Earlier-version per-pair behavior is outside this change.

## Price and discount isolation

The active V10 Function is scoped to individual product `8057659490355` and currently calculates free component lines. Dedicated pack products should use final catalog prices $64.95/$114.95/$159.95 and should not carry that Function's `_clx_v10_bundle`, `_clx_v10_tier`, or `_clx_v10_slot` properties.

New product IDs naturally miss the exact V10 branch, but the legacy per-product B2G1 rule can still discount them if they enter its offer collection. Keep pack products out of that collection and any mix-and-match eligible set. Review other automatic/code discounts before launch. Do not silently repurpose the existing individual V10 product to represent a pack: it would break the deployed Function and existing variant mappings. If explicit Function exclusions are needed, stage and review that separate production-pricing change.

## Supplier and fit gates

The existing November 6 source workbook is candidacy evidence, not installed AutoDS routing. It records:

- The originally supplied SINOPHANT two-pack was plain-sided Basics, while the storefront promises side pockets. The user has now replaced this source with Leafigure B0D6B1PGNH; fresh child-variant and pocket/style verification supersedes the old two-pack mapping.
- The four-/six-pack suppliers are different brands. Color-family aliases are not proof of garment, shade or fit equivalence.
- No XS or 7/8 pack option was established. Two-pack combined sizes cannot be treated as physically distinct S and M sizes without a documented customer-facing mapping.
- Store `Evening Red` maps provisionally to Wine/Burgundy; the supplied individual fallback's Red is not an exact substitute.

The packaged mapping now records 12 presets and 56 exact size-specific child ASINs, matched to three draft pack products and read back from Shopify. Recheck current stock, delivery and exact supplier selections before activation; AutoDS mapping is still pending. Do not manufacture unavailable size/length choices to fill the grid.

## AutoDS installation and controls

After source equivalence and exact child mappings are resolved, connect each pack variant to its own Buy ID. Save, reload, and independently inspect the selected pack, literal supplier size, Buy ID and quantity semantics. Existing monitoring-OFF and Auto Order-OFF instructions remain in force; linking products does not authorize a supplier purchase or enabling automation. No changes to V3/V7/V8, existing single-item mappings or fulfillment state are needed.

## Acceptance checks

Test all 12 presets across verified fits, plus unavailable sizes/lengths, changed colors, repeated colors, tier changes and stale selection state. For each eligible pack, real Shopify cart/checkout and the eventual order line must show one pack unit at the correct price. AutoDS must show the same unique Shopify SKU/variant mapped to one exact pack child ASIN. A cart screenshot alone does not establish AutoDS order ingestion. Any order-based integration test requires separate authorization and should not trigger a supplier purchase. Verify rollback and unrelated-cart preservation.

No live fulfillment mapping should be claimed complete until the actual AutoDS rows are saved and re-read. The new cart branch should remain disabled until its mapped products, stock, shipping profile and source verification are ready.
