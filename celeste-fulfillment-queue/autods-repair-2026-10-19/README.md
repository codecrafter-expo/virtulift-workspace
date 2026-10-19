# AutoDS repair attempt — 19 October 2026

Status: **incomplete**. No supplier connections were saved, no items purchased, and no orders marked fulfilled. No AutoDS support message was sent; the user explicitly declined support contact.

The Orders tab is filtered to the five exact product IDs and Unmonitored status. It shows exactly nine lines; all nine sell-line IDs and existing buy ASINs were rechecked. This is a viewing filter, not a change to order status.

## What was tested

- Store resynchronization was accepted twice, with integration progress shown. AutoDS still exposed the old 100-variant lists when checked. A resync receipt is not proof of a completed repair; AutoDS documents that a store resync can take up to two hours.
- A reversible test moved Everyday Scrunch's ordered Vallarta Blue / Full / M and Pink Power / Full / M to Shopify positions 99 and 100. All 200 variants, option order, default variant, prices, IDs, inventory fields, handle and content were verified unchanged otherwise.
- AutoDS's reconnect preview continued showing its old first 100 (no Pink Power, and Vallarta only in 7/8). The temporary Shopify ordering test was then restored. A fresh complete query exactly matched the pre-test snapshot.
- AutoDS's untracked reconnect screen required mappings for its 100 displayed variants. No wrong supplier choices were saved.
- Exact Halara source retrieval through the Shopify supplier option returned to Untracked without a connection. No specific error reason was captured. Halara was not a named supported supplier in the list.
- CSV import exposes ProductId, BuyId, Supplier, SupplierRegion and VariantSKU. The workflow was inspected, but a partial-variant connection has **not** been proven and no CSV was uploaded.

## Remaining order-level blocks

| Product ID | Order(s) | Remaining problem |
|---|---|---|
| 7989623783475 Everyday Scrunch | #1167, three lines | Untracked; Vallarta Full/M and Pink Full/M absent from cached 100; current Amazon sources also mismatch ordered features. |
| 7989624733747 Sculpt Scrunch Lift | #1186, #1189 | Untracked even though the ordered Carbon and Vallarta variants fall within the first 100. |
| 7844806524979 Sculpt Scrunch Training | #1187 | Untracked; ordered Carbon/M is already within first 100. |
| 7988997128243 Sculpt Scrunch Pocket | #1189, #1206 | Required Pink Power and Blackberry Cordial variants are beyond AutoDS's cached 100. |
| 7990595289139 High-Rise Pocket | #1189 | Shopify order's historical variant 44945502535731 was already deleted before this task. Current equivalent is 45045000962099; AutoDS lacks Majolica and cannot expose a sell-variant relink in the inspected editor. |

See [result.json](result.json) and the earlier [order-to-product map](../legging-audit-2026-10-19/order-product-map.csv).

## Amazon-first source checks

The user permits other brands if color, measurements, length, pockets and scrunch style match, including a different fabric blend. Neither IUGA family checked met the ordered inseams. ODODOS had the correct 25-inch inseam and features, but Charcoal visibly differs from the blue-gray Carbon image. No new Amazon alternative was verified for assignment. This is **not** a claim that no matching Amazon product exists.

A final Heathyoga Horizon Blue check also did not establish a Vallarta Blue match: the displayed shade is brighter royal blue than the original product image. See additional-amazon-check.json.

The prior exact Halara selections remain in [halara-candidates.json](../legging-audit-2026-10-19/halara-candidates.json). They are unpurchased candidates, not completed or quoted checkouts. Only use Halara where a matching Amazon color cannot be found.

## Preserved storefront

The earlier completed split still owns the original ad URL with duplicate product 8020789329971; its dated original is 7990595289139. This repair attempt leaves no net Shopify catalog change after restoring the test. No theme files were edited.

## Next direct repair requirements

A safe reconnect requires both a supported way to map only verified required variants (or a complete verified mapping for the imported set) and correct supplier child IDs. The deleted Majolica order reference separately needs a supported relink. Do not fabricate links, delete live variants, publish another duplicate, purchase substitutes, or mark orders fulfilled to make the status appear resolved. Do not contact AutoDS support unless the user later reverses their explicit refusal.

Evidence files include exact before/after snapshots, rollback safety checks and the cached AutoDS variant text. PNG receipts remain local because the repository ignores PNG files.
