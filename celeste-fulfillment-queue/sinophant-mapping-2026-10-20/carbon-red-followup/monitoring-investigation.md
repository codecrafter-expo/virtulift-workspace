# AutoDS: OFF before saving

Checked 20 October 2026. User requirements: price and stock monitoring OFF before any mapping or save; no support messages.

**Result: supplier defaults are OFF. A supported, verified connection path that guarantees both remain OFF from the instant of connection was not established. Final Connect was not submitted.**

## What was inspected

| Surface | Observed result | Implication |
|---|---|---|
| Amazon US → Lister supplier settings, connected store 4670160 | Stock Monitoring `0`, Price Monitoring `0`; rechecked **07:04:21 EDT / 11:04:21 UTC** | Defaults currently OFF; no settings save was needed |
| Exact target's 96-row Untracked → Connect form | Per-variant supplier fields, no price/stock-monitoring switches; final Connect disabled while unmapped | No visible per-product pre-save override |
| Untracked Products controls | Connect, sourcing, bulk-delete and CSV import actions; no monitoring bulk edit on these untracked records | Existing-product bulk edit is not a pre-connection control here |
| Import with CSV dialog | File import controls, no monitoring switches | No visible safe override via dialog; no file uploaded |
| Public official CSV example | `BuyId`, `ProductId`, `Supplier`, `SupplierRegion`, `VariantSKU` | No documented monitoring columns; none invented |
| Store settings | No global monitoring-pause control found in inspected settings | No verified global override |
| Automations | Existing pricing automation had zero assigned products; no pre-save monitoring rule found | Did not edit or disable unrelated automation |
| Products/Drafts documentation | Bulk “Disable stock monitoring” = Yes; “Disable price monitoring” = Yes | Applies to existing products/drafts, not the inspected untracked connection form |

[Final OFF receipt](autods-monitoring-final.txt) · [Connection form](autods-connection-form.txt) · [CSV dialog](autods-csv-dialog.txt) · [Official template](autods-official-csv-example.csv) · [Automation inspection](autods-automations.txt).

## Documented procedure versus observed history

AutoDS's [untracked-product documentation](https://help.autods.com/en/articles/13688541-untracked-products-connect-them-to-autods-automation) says connected products follow supplier settings. The documented sequence is:

1. Select the correct connected store and Amazon US supplier.
2. Configure Lister defaults with both monitoring switches OFF before upload/connection.
3. Connect each exact supplier variant and verify the resulting product settings.

The [monitoring guide](https://help.autods.com/en/articles/12699906-product-monitoring-configure-price-and-stock-updates-preferences) and [Lister settings guide](https://help.autods.com/en/articles/16666683-lister-and-supplier-settings-what-to-configure-before-uploading-products) explain that supplier defaults apply to new uploads, whereas existing products retain their individual settings. The [Products/Drafts guide](https://help.autods.com/en/articles/12699792-products-and-drafts-pages-manage-filter-and-edit-your-listings) describes per-product and bulk switches after a product/draft exists.

The preserved 19 October connection receipt (`../../autods-repair-2026-10-19/everyday-connected-2026-10-19.json`) records **both monitoring settings enabled on import**, with later restoration to OFF. The pre-import supplier-settings capture also shows both switches at `0`. This is evidence of a prior result in this account, not proof of the backend cause or a fresh reproduction today.

That prior import also changed other Shopify fields, including inventory tracking/policy. Turning ongoing monitoring OFF is not evidence that the initial connection will preserve every existing Shopify field.

Consequently, relying on defaults and checking only after connection does not meet this user's strict condition. A CSV upload automatically connects listings and has no documented monitoring flags; it is not a verified workaround. We did not attempt an undocumented API, hidden override, bulk upload, or connect-then-disable sequence.

## What remains necessary

One of these must establish the behavior before the live target can be connected:

- A supported pre-save override exposed for this connection flow, with both flags explicitly OFF; or
- Evidence from an isolated unpublished test product/test environment that this exact connection flow honors OFF defaults throughout. No such test was performed or implicitly authorized to alter another live product.

The second route would be a separate concrete test plan, not permission to temporarily turn monitoring on for the target. No support contact is planned; the user has expressly prohibited it.

After the behavior is resolved: finish measurement-based variant choices, recheck all selected children and stock, preserve a fresh Shopify baseline, connect, reopen all saved Buy Variant IDs and monitoring flags, then compare prices, quantities, inventory tracking, policy and product fields. This is the remaining procedure, not a completion claim.

**This task saved no AutoDS mappings or settings, uploaded no CSV, sent no messages, placed no orders, and made no Shopify mutation.**
