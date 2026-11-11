# Fixed supplier-pack resolver (staged only)

This pure resolver has no network or storefront side effects and is not deployed.
The separate `staged-ui/config.disabled.json` supplies 56 real draft variant IDs;
all routing remains disabled until supplier and AutoDS verification is complete.

Import `resolveSupplierPack(selection, catalog)` from
`resolve-supplier-pack.mjs`. The function returns either an explicit blocking reason
or `{ok:true,item,route,expectedTotalCents}`. A successful `item` is an ordinary pack
variant at quantity **1** suitable for a separately implemented Cart API caller.
It contains no old V10 component-discount or split-cart properties.

Each row also requires validated `presentation` metadata: exact supplier size,
valid length, literal colours in pack order, and allowlisted existing cart image
URLs. The resolver writes private `_clx_pack_view` JSON onto the single item.
The separate `staged-cart` adapter renders the current paid/FREE row appearance
from this metadata without creating component cart or order lines.

The `selection` requires `presetId`, numeric `tier` 1/2/3, `colours`, exact
`supplierSize`, exact `supplierLength`, `currency:'USD'`, and a unique `attemptId`.
No clock or network dependency is used.

The catalog uses `schemaVersion:1`, explicit `enabled:true`, and `rows`. Each row
must include the exact contents/fit, `mappedToAutoDS:true`, a verified Amazon US
child with buy quantity 1, and a real available ordinary Shopify pack variant whose
catalog price is the final tier price. `shopify.discountIsolationVerified` confirms
the pack is outside component discounts. `mappedToAutoDS` records an installed
variant mapping, not a separate merchant approval.
The tests provide a fully synthetic schema example. Never reuse those test IDs.

There is no custom-color or individual-pair fallback: the merchant chose fixed
supplier packs only. Multisets match irrespective of display ordering, but duplicate
counts must match. S/M are not inferred from Small-Medium. Full Length and 7/8 are
not inferred from an unspecified supplier length. The updated Leafigure two-pack
must use its newly verified source rows rather than the old SINOPHANT candidates.

The caller must still read authoritative Shopify cart totals after adding, guard
double clicks, isolate rollback, and display an accurate bag row. Availability
configuration is not a replacement for Shopify's server response. The caller should
read the actual Shopify variant before adding and verify the resulting cart's variant,
quantity, SKU, and price afterward. Supplier stock and destination checks remain
fulfillment operations; they are not hardcoded time-to-live gates. Existing monitoring
and Auto Order OFF settings are preserved. The catalog stays disabled until AutoDS
mappings are installed and the Shopify integration is verified.

Run focused tests:

```powershell
node --test celeste-bundle-sourcing/v10-shopify/pack-routing-20261110/staged/resolve-supplier-pack.test.mjs
```
