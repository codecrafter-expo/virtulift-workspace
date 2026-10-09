# Scrunch Pocket missing-variant recovery — October 9

Product: 7988997128243. Research only; no AutoDS status changes, purchases, Shopify mutations, new products, or support messages were performed by this agent.

## Verified coordinator outcome

The coordinator reports saving and checking all 100 variants exposed by AutoDS against the prepared plan. All 100 show in stock at $7.99–$9.99. Five of seven relevant order lines cleared Unmonitored: three Pending and two In Order Progress. No Send To Auto Order click was made. The original Shopify catalog has 200 variants.

The remaining two lines are outside AutoDS's exposed hundred:

| Order | Original variant ID | Ordered option | Saved closest Amazon child |
|---|---|---|---|
|1206|44935882178611|Blackberry Cordial / 7/8 / S|B0D97YB36P — Purple SM, $9.99|
|1189|44935881916467|Pink Power / 7/8 / L|B0D97X6BS1 — Pink XXL, $9.99|

The coordinator saved their supplier information, but both remain Unmonitored. This establishes source readiness, not successful original-variant association.

## Direct order connection: documented, but UI outcome unresolved

AutoDS's current Orders guide expressly permits its direct connection flow for an order whose specific variation is missing. The specified control is **N/A – Add product in the Item ID column**, followed by Source ID, Supplier, Region, and Add. The coordinator instead observed a similarly named status-menu entry close without a form. Inspecting the actual Item ID column is the remaining supported UI check; do not erase correct supplier data merely to make N/A appear.

The same guide says manual statuses are display changes and requires an active product connection for Unmonitored orders. Its Pending reset procedure applies to failed/out-of-stock orders. It does not establish an Unmonitored-to-Pending repair after mapping only the parent product. **Do not manually set these two to Pending as a substitute for the missing association.** [Official Orders guide](https://help.autods.com/en/articles/12700454-orders-page-settings-navigation-statuses-edit-filter-and-troubleshoot).

## CSV: complete sources now exist, but append behavior is undocumented

The documented CSV schema is ProductId, BuyId, Supplier, SupplierRegion, and VariantSKU. VariantSKU is required for multi-variant matching. The documented target is an untracked product; no described behavior appends missing Shopify variant IDs to an already tracked product, merges existing saved mappings, or overrides a 100-variant integration cutoff.

Unlike the earlier one-row pilot, a complete 200-row source plan now exists. That removes the source-coverage gap but does **not** prove CSV can repair this tracked product. A read-only Untracked search by product ID or missing SKU could establish whether any reconnectable record exists. Do not delete the tracked product to force it back into that list. [Official Untracked Products guide](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation).

## Known failures to preserve

Local `AUTODS-SUPPORT-DRAFT.md` records prior technical ticket 143277979 for the analogous High-Rise truncation, a previously requested resync, and support's rejection of partial CSV/order-only URL workarounds. `oct09-continuation-checkpoint.md` records the earlier partial CSV pilot. The full 200-row plan is prepared, but no documented nondestructive append operation was found. AutoDS still shows no Add Variant control at 100.

Conclusion: preserve the 100 successful connections. Only count these two lines resolved after AutoDS actually links their original variant IDs and clears Unmonitored. If the documented Item ID Add product control is unavailable, the present evidence supports an AutoDS integration blocker, not an additional supplier-research problem. No support follow-up was sent.

## Final coordinator read-back

Five cleared lines now show four In Order Progress and one Pending with Send To Auto Order visible. The Item ID cells for the two remaining lines contain supplier links only, with no Add Product control. Edit Variations Options exposes option naming only, with no original variant-ID restoration. Both remain Unmonitored. See scrunch-100-saved-mapping-oct09.json for the authoritative saved checkpoint.
