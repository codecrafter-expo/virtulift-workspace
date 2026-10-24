# 96-row connection safety check - October 24, 2026

## Approved sourcing update

The user explicitly approved Walifrey Brown / 4XL at $11.88 for the two remaining Hot Fudge / 4XL variants. Amazon's selected Brown and 4X-Large controls, $11.88 item price and In Stock state were freshly read back. The exception is recorded in `brown-price-exception-2026-10-24.json`, scoped to Shopify variant IDs 45111709237299 and 45111709302835. The supplier's full-length garment covers both storefront lengths only under the prior approved compromise.

The local plan now has **96 candidate/approved sourcing rows, zero unresolved sourcing rows and zero saved AutoDS mappings**. The earlier 94 rows are unchanged, not newly price-verified. This is a sourcing-plan update, not a completed AutoDS connection.

## Live AutoDS check

Final readback: **2026-10-24 23:16:32 UTC / 7:16:32 PM EDT**.

- Exact Shopify product 8021469331507 remains in **Untracked Products**, titled UltraSculpt High-Waisted Tummy Control Leggings V3.0, with **96 variations**.
- Its AutoDS record is `6ad720133fe260759e51e399`; the target was located with the exact Sell Item ID filter, not a similar product title.
- Amazon US supplier Lister defaults visibly showed **Stock Monitoring OFF** and **Price Monitoring OFF** before and after the connection-preview inspection. No switch or settings Save was clicked.
- The initial connection dialog exposed only supplier URL/Product ID, source and warehouse. Amazon / United States and the newly approved Walifrey source ID were used for a supplier lookup only.
- The loaded connection preview showed **96 Select variant controls**, Connect Another Product controls, and a disabled final Connect button. There was **no visible monitoring text, Stock Monitoring control or Price Monitoring control** anywhere in the complete accessibility snapshot.
- No supplier option was assigned in that preview and the final Connect action was never submitted. Back exited the preview; the exact product was then read back under Untracked with 96 variations.
- Available plugin discovery returned no AutoDS plugin in the search results; this is not a claim that every possible external integration was exhausted.

The [current official untracked-product guide](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation) describes manual connection followed by monitoring according to supplier settings. Its CSV route documents ProductId, BuyId, Supplier, SupplierRegion and VariantSKU, with automatic connection on upload; it does not document a per-import monitoring override. These are documented paths, but they do not resolve the preserved account-specific incident where a previous import enabled monitoring despite OFF defaults. The prior import receipt and investigation remain at `../sinophant-mapping-2026-10-20/carbon-red-followup/monitoring-investigation.md`.

## Outcome

**The AutoDS mapping request remains incomplete.** No verified path has been established that guarantees both monitoring flags remain OFF throughout connection. The user expressly prohibited even temporary activation, testing that activates monitoring, and contacting AutoDS. Therefore no final Connect, CSV upload, test product, connect-then-disable workaround or support message was performed.

No purchase, cart change, Shopify change, permission change or subscription change occurred. Supplier defaults being OFF does not certify that all existing product-level flags were audited in this turn. The 96-row plan remains labelled NOT AN IMPORT and all connection statuses remain NOT_SAVED.
