# UltraSculpt product split — October 19, 2026

## Completed in Shopify
- Duplicate product: 8020789329971, ACTIVE, published to the same three channels as the original.
- Duplicate URL: https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95
- Original product: 7990595289139, retains its product ID and 100 existing variant IDs.
- Original URL: https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95-prior-to-10-19-2026
- Removed 186 variants only from the original after completing and verifying the full duplicate.
- Retained all 13 color/length/size combinations appearing in this product's 21 order lines, then filled the remaining slots in the original variant order.
- Duplicate retains all 286 variants, 235 images and their variant assignments, prices, SKU/barcode values, selected options/order, existing inventory policies, tax settings, description, title, SEO, template, collections, publications, and custom review count.
- Remapped duplicate custom.pdp_variant_matrix to the duplicate IDs, matching by exact options because some source matrix IDs were already stale. Updated the original matrix to its 100 retained variants.
- Existing automatic discount 1470042931251 (Buy 1, Get 1 Free) now includes the duplicate on both qualifying and discounted product lists. No offer amounts or requirements changed.
- No theme files changed.

## Fulfillment findings and unresolved AutoDS work
Shopify pagination covered 44 orders since September 30, 2026, encompassing this product's creation date. There are 21 lines for this product. AutoDS displayed all 136 order lines and 21 matching this product: 20 Delivered and one Unmonitored.

The blocked line is order #1189, Majolica Blue / 7/8 Length / L, one unit:
- AutoDS sell reference: #1189-44945502535731.
- Shopify currently returns null for that order line's variant; this was present BEFORE this task.
- Current exact replacement on the original: 45045000962099. This variant was retained.
- AutoDS order's existing Buy Variant ID: B0FP2G758P (observed only; supplier match not independently validated).
- AutoDS product: https://platform.autods.com/products/6ac687541ad20db42b682cbd&2
- AutoDS still showed its prior 100-variant set after the Shopify change; Majolica Blue was absent and its storefront link still showed the pre-swap URL.
- AutoDS Stock Monitoring and Price Monitoring were observed OFF and were not changed.
- No AutoDS mappings, supplier settings, orders, purchases, or fulfillment statuses were changed.

AutoDS documentation states that deleted/recreated store variants do not automatically sync and need manual adjustment before resync:
https://help.autods.com/en/articles/12699792-products-and-drafts-pages-manage-filter-and-edit-your-listings
The next fulfillment work is to reconcile the existing AutoDS product/variant connection with the retained Shopify IDs and resolve #1189's stale sell variant ID. A product reset or supplier substitution was not performed.

The duplicate intentionally retains 286 variants as requested. This does not remove AutoDS's 100-variant limitation for future orders; fulfillment setup for the duplicate remains separate work.

## Verification limits
Admin API read-back verified every boolean in verified-result.json. The published duplicate's onlineStoreUrl equals the requested ad URL. Storefront HTTP checks used CelesteQAbot and received HTTP 403 connection verification; rendered storefront and checkout behavior were therefore not independently verified. No test carts were created.

## Files and recovery
- before.json: full original product data and relevant order lines, captured before any writes.
- duplicate-and-theme-backup.json: duplicate creation receipt, complete duplicate before metadata repair, source-to-copy variant ID map, and four live theme source files read without modification.
- change-plan.json: exact retained/deleted variant lists, URLs, blocked-order details, discount before/update receipt.
- verified-result.json: final original and duplicate snapshots, mutation receipts, offer read-back, and checks.

URL rollback is possible by first moving the duplicate to an unused handle, then restoring the original handle and publication state from before.json. Only do this on explicit rollback authorization, as it affects live traffic.
Deleted variants cannot be restored with their old Shopify IDs. Backups preserve their data, but recreation would assign new IDs and require integration repair. The full duplicate preserves the complete customer-facing catalog.

