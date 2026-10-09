# High-Rise: missing-variant repair assessment — October 9, 2026

**Result: concrete AutoDS synchronization blocker; no verified self-service repair that preserves all existing IDs and saved mappings.** No account, catalog, order, or storefront mutation was performed. No purchase or support message was sent. This assessment uses saved account evidence and freshly read official documentation; account state and ticket replies were not rechecked live.

## Exact scope and evidence

- Shopify product: **7990595289139**. AutoDS product: **6ac687541ad20db42b682cbd**.
- `highrise-saved-mapping.json` contains exactly **100** saved mapping rows and **zero Majolica Blue rows**. Earlier Shopify evidence shows **270** existing variants, leaving **170 absent from AutoDS**.
- The October 9 checkpoint records 100 AutoDS variants: 2 available and 98 out of stock, with no Add Variant control. The earlier 100-available result is historical and must not be reported as current availability.
- Order **#1189**, Shopify variant **44945502535731**, Majolica Blue / 7/8 Length / L, remains Unmonitored in the latest saved checkpoint despite an order-level Buy ID of **B0CBT9R4FM**.
- That ASIN is recorded as **Blue / Full Length / XX-Large**, also used for Carbon and Mood Indigo L/XL mappings. Its historical $9.99 price and prior substitution acceptance do not establish current price, stock, size equivalence, or an active association to the missing Majolica variant.
- `AUTODS-SUPPORT-DRAFT.md` records a message already sent with user authorization and technical ticket **143277979**, created by Angelica. A store resync was already requested. The recorded support reply rejects partial CSV mapping and order-only supplier URLs as a supported FBA route while the product remains incompletely connected.

## What the current official documentation establishes

AutoDS's Shopify article still describes a maximum of 100 variants. Shopify's own current help allows 2,048 and explicitly warns that some apps and channels do not support more than 100. The documentation conflict and observed exact cutoff support an **AutoDS integration-limit hypothesis**, not a confirmed backend diagnosis. Upgrading Shopify is not an established repair. [AutoDS Shopify guide](https://help.autods.com/en/articles/12699781-shopify-store-connect-build-and-optimize-your-store-with-autods), [Shopify variant limits](https://help.shopify.com/en/manual/products/variants/add-variants).

AutoDS documents Add Variant and delete/re-upload for adding missing options. Add Variant requires the unavailable control, and its supplier-ID flow does not document binding to a specified existing Shopify variant ID. Delete/re-upload creates a new listing. Deleting only from AutoDS preserves the storefront listing but removes its existing AutoDS connection and disables automation until reconnected; there is no evidence that reconnecting would overcome this same 100-row cutoff. None is a supported solution under the preservation requirements. [Product and variant management](https://help.autods.com/en/articles/12699792-products-and-drafts-pages-manage-filter-and-edit-your-listings).

The CSV documentation targets untracked products and requires VariantSKU for multi-variant matching. It does not document appending the missing 170 to this already tracked product or bypassing a per-product limit. Automation requires an active supplier connection; changing an order's status alone does not provide one. [Untracked product connections](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation).

## Actionable resolution and acceptance criteria

1. Use the **existing technical ticket 143277979** to obtain an AutoDS-side resync/backfill or a specifically supported migration procedure that preserves product 7990595289139, all 270 Shopify variant IDs, and the 100 saved supplier mappings. Do not open a duplicate ticket or send a follow-up without the coordinator's applicable authorization.
2. Require the repaired AutoDS record to expose **all 270 original variants**, explicitly including **44945502535731**, before claiming the missing catalog association is restored. Compare IDs, not merely names or counts.
3. Map newly exposed variants to defensible supplier choices and freshly verify selected price/stock/fit. The price target is below $10, ceiling $15. Recheck the 98 currently recorded out-of-stock mappings separately; restoring IDs alone will not establish supplier availability.
4. For #1189, reopen the order after connection and verify **Send To Auto Order is enabled**, without clicking it. Preserve the original order and variant IDs. An order-level ASIN or manual Pending status is insufficient evidence.

**Coordinator conclusion:** preserve the saved 100 mappings and report the missing 170 / #1189 as unresolved pending AutoDS technical repair. No documented safe UI action found in this review resolves the blocker now.
