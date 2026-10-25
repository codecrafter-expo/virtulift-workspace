# V2 retry

User reauthorized V2.0 mapping and temporary monitoring on, with both flags to be turned off afterward. No AutoDS contact and no V3.0 mapping changes.

- Shopify readback before retry: 96 variants, 96 unique nonblank SKUs, UNLISTED, updatedAt 2026-10-25T19:38:28Z.
- AutoDS Settings > Store Settings exposes Resync Store. UI describes importing store price/quantity and refreshing untracked products. Started resync to refresh the 24 new SKUs that did not match the previous cached untracked data. This is a store-wide AutoDS cache refresh, not a V2-only refresh. No Shopify mutation was issued.
- AutoDS acknowledged Integration Initiated, then progress 100 and 200 products.
- Submitted same V2-only 96-row CSV after resync progress. No explicit resync completion receipt was shown. Retry job #164430346 ended Failed / Internal Error, Successful (0). Tooltip: ValueError('unconverted data remains: .040499'). This suggests a parsing failure; the exact backend cause is unverified.
- Completed all 96 exact child selections in direct Connect, starting with the 24 rejected rows. Final Connect succeeded approximately 20:39 UTC (4:39 PM EDT), October 25. Saved preview is historical pre-save evidence; saved-96-verification.json is the post-reload evidence.
- Reloaded AutoDS confirmed 96 saved Buy IDs, zero mismatches against the approved manifest. Monitoring enabled at connection, then both flags were disabled and saved; a reload confirmed both OFF. Auto Order remained ON. No orders submitted.
- Restored Shopify inventoryPolicy and inventoryItem.tracked changes introduced by connection. Final readback: 96 variants, UNLISTED, zero variant differences from pre-retry baseline. V3.0 untouched, no support contact.
