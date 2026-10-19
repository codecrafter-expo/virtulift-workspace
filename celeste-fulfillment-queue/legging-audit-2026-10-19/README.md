# Legging fulfillment audit — October 19, 2026

Checked live Shopify, AutoDS and supplier pages between approximately 09:45 and 10:10 EDT. This is an audit and purchase proposal, not fulfillment confirmation.

## Result

Nine units across five orders remain unfulfilled in Shopify and Unmonitored in AutoDS. All nine screenshot lines were reconciled to exact Shopify product IDs and order variants. Three original products are untracked, two tracked products are missing required variant connections, and the existing Amazon links are not verified matches to the sold products.

No supplier purchase, customer message, support ticket, new Shopify edit, variant deletion, or fulfillment-status change was submitted during this audit. The earlier authorized UltraSculpt URL split remains separate and complete.

## Shopify product and order map

| Shopify product | Shopify / AutoDS count | Orders and required variants | Current block |
|---|---:|---|---|
| [Sculpt Scrunch Pocket Legging](https://admin.shopify.com/store/5k20rb-1r/products/7988997128243) | 200 / 100 | #1206 Blackberry Cordial / 7/8 / S; #1189 Pink Power / 7/8 / L | Both colors absent from the tracked variant panel; positions117 and109 in Shopify. |
| [Sculpt Scrunch Lift Legging](https://admin.shopify.com/store/5k20rb-1r/products/7989624733747) | 200 / 100 | #1186 Carbon / 7/8 / L; #1189 Vallarta Blue / 7/8 / L | Original product is Untracked. Both required variants are within the exposed100 (positions4 and99); not solely a limit issue. |
| [Sculpt Scrunch Training Legging](https://admin.shopify.com/store/5k20rb-1r/products/7844806524979) | 105 / 100 | #1187 Carbon / M | Original product is Untracked. Required variant is position3. Product description specifies7/8 length. |
| [Everyday Scrunch Legging](https://admin.shopify.com/store/5k20rb-1r/products/7989623783475) | 200 / 100 | #1167 Vallarta Blue, Hot Fudge and Pink Power — all Full Length / M | Untracked; Vallarta and Pink are beyond first100, Hot Fudge is position28. |
| [UltraSculpt High-Rise Pocket Legging — dated original](https://admin.shopify.com/store/5k20rb-1r/products/7990595289139) | 100 / stale100 | #1189 Majolica Blue / 7/8 / L | AutoDS lacks Majolica and still references old variant44945502535731. Shopify order variant is null; current same-options variant is45045000962099. |

The link newly provided by the user is product **7988997128243**, Sculpt Scrunch Pocket Legging. Similar names do not make these the same Shopify product.

## Existing supplier-link findings

The authoritative order-to-supplier IDs are in order-product-map.csv. Read-only Amazon observations:

- #1167's three GAYHAY links currently select **26 inch (NO POCKETS)**, S–M, with92% polyester /8% spandex. Shopify sells side-pocket scrunch leggings with68% nylon /32% elastane and Full Length. These are not verified equivalents.
- #1206 and #1189 Pocket links lead to Walifrey's polyester/elastane full-length family, not a verified68/32 scrunch7/8 match.
- #1186 and #1187 Carbon links lead to POWERASIA's90% nylon /10% spandex, **mid-rise** scrunch family. Shopify describes high-waisted68/32 leggings. Pocket equivalence is unverified.
- #1189 Vallarta Lift points to Natural Feelings90% polyester /10% spandex. The sold scrunch/pocket/25-inch construction is not established.
- #1189 Majolica points to Leafigure92% polyester /8% elastane, full-length family. Exact Majolica/7/8/L pocket match is not established.
- Amazon often redirected a supplied child ASIN to a default size. Therefore observed redirected prices/sizes are not presented as exact quotes for the originally supplied child.

These findings prevent safely connecting the current sources just to unlock automation.

## Concrete fulfillment option

The source slug stored on Shopify points to Halara. Live Halara pages offer the required named color/length/size selections, the same68% nylon /32% elastane body fabric, and matching body-size ranges.7/8 selections show25-inch inseam; full-length selections show28-inch inseam.

- Eight scrunch units: **$44.95 each**, displayed total **$359.60**.
- Majolica high-rise unit: **$34.95**.
- Displayed item subtotal: **$394.55**, before promotions, tax and shipping.
- Every selection is recorded in halara-candidates.json with a supplier variant ID or selected URL.
- Availability is based on selectable options and the enabled Add to Bag control, not a completed checkout or delivery commitment.
- Do not assume a single nine-item basket or promotion can ship directly to five different recipients. Obtain separate destination-specific totals and delivery estimates.
- No basket was populated and no recipient information was entered into Halara.

This is a higher-cost rescue option, not a supplier map approved for ongoing profitable automation. It exceeds prior sourcing budgets. A specific merchant/spending authorization is required before purchase. A proposed ceiling is **$450 total including standard shipping and tax**, with a stop if checkout exceeds it or any selected variant is unavailable. The user may choose a different ceiling. Customer names and delivery addresses would need to be supplied to Halara for direct fulfillment.

## Repair path

1. For the backlog, manual purchasing of the verified matching source can bypass AutoDS's variant cap. Confirm each supplier order and shipment, then add its real tracking to the corresponding Shopify fulfillment. Never mark an order fulfilled just to clear Unmonitored.
2. For Pocket and Everyday, preserve all public choices in a verified copy before considering any original reduction. Keep the original IDs required by open orders. A reduction to100 must be followed by an AutoDS mapping refresh and verification that the actual needed IDs are present.
3. Lift and Training first need a complete, correct supplier connection. Their pending variants already fit within the exposed100, so shrinking alone is not the immediate cure.
4. High-rise needs the stale100 mapping refreshed and the historical order association repaired. Merely creating another product or editing its URL cannot repair the deleted historical variant ID.
5. AutoDS's current help says untracked products cannot run automated fulfillment until connected. Mapping must match supplier attributes. Shopify variants deleted/recreated outside AutoDS do not simply restore themselves through syncing. Preserve mappings before any reset and use support for the historical null-variant association if the UI cannot repair it.
6. For future sales, an unchanged public copy with200 or286 variants still exceeds the observed AutoDS100 exposure. A durable solution needs supported inventory groups of at most100 with the storefront correctly routing each selection, or a fulfillment system that supports the entire variant catalog. Do not call duplication alone a permanent automation fix.

## Evidence and limits

- Shopify queried48 orders since2026-09-28; order and line-item pagination completed. This covers the screenshot date range, not an all-time store audit.
- AutoDS: all nine target lines show Unmonitored; exact original IDs verified. All three untracked originals were found with an exact Sell Item ID filter.
- Pocket: all100 loaded variant entries saved, neither Pink Power nor Blackberry Cordial present.
- Current source and candidate records are local audit artifacts; no customer names, addresses or payment data are included.
- Storefront visual/checkout parity of the earlier duplicate was not re-tested in this audit.
- Official guidance: [untracked-product connection](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation), [product/variant management](https://help.autods.com/en/articles/12699792-products-and-drafts-pages-manage-filter-and-edit-your-listings).
