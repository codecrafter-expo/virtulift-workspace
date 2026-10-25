# V2.0 mapping test

## Final result: 96 saved and verified

On October 25, 2026 at approximately 4:39 PM EDT, direct Connect succeeded for V2.0. The reloaded Variants (96) page confirmed all 96 Buy IDs match the approved manifest, including all 24 previously rejected rows. See saved-96-verification.json. The CSV retry failed with a timestamp-parsing error; completing each child selection in the direct connection screen worked.

Connection enabled Stock Monitoring and Price Monitoring despite OFF defaults. Both were immediately disabled, saved, and verified OFF after reload. Auto Order is ON; no orders were manually submitted. This test does not demonstrate a connection method that keeps monitoring OFF throughout.

Import changed inventory tracking and inventory policies. These were restored to the pre-retry settings; final Shopify readback verified all 96 variant records match that baseline, with the product still UNLISTED. See shopify-restored-verified.json. The earlier deliberate 24 SKU additions remain. V3.0 was not changed and AutoDS was not contacted.

AutoDS displays a buy-price range of $6.39-$16.97. Saved child ASINs match the approved plan, but current supplier costs need checking before purchasing; this is not verification that historic price caps still hold.

## Earlier unsuccessful attempt (historical)

User explicitly authorized a V2.0-only connection test on 2026-10-25, including the risk of monitoring enabling despite OFF defaults. V3.0 is excluded. No AutoDS support contact or purchases are authorized.

- Product: 8021462777907, UltraSculpt High-Waisted Tummy Control Leggings V2.0.
- Shopify baseline: 96 variants, UNLISTED, saved in shopify-before.json.
- Amazon US pre-test defaults: Stock Monitoring OFF; Price Monitoring OFF.
- Initial manual preview was lost when AutoDS returned to the untracked page. No final Connect was clicked in that preview.
- Added unique CL-V2-{variantId} SKUs to the 24 previously blank V2.0 SKUs only.
- Prepared official-format CSV: 96 distinct seller SKUs, 32 supplier child ASINs, V2.0 product ID only.
- CSV submitted about 2026-10-25 19:39 UTC (3:39 PM EDT). Job #164429523 finished Failed / Internal Error, Successful (0). Toast: "24 Out of 96 Variations Could not be Imported."
- Product remained Untracked with 96 variants. The 72 older SKU rows retained supplier family names in the connection preview; the 24 newly assigned SKU rows did not. A stale AutoDS SKU snapshot is a hypothesis, not a verified root cause.
- Direct Connect Another Product selected exact approved alternatives successfully, but multiple supplier lookups unexpectedly returned the app to Untracked Products. Reopening the preview confirmed unsaved child selections were lost. No final Connect was clicked.
- Verified saved connections: 0. No claim that any rows are fulfillment-ready.
- Final Shopify query: still 96 variants, UNLISTED, prices, quantities, inventory tracking and inventory policies match baseline. Only the 24 deliberately added SKUs differ. No V3.0 write, no order purchase, no support contact.
- This failed import does not establish whether monitoring would remain OFF on a successful connection.
- After test, Amazon US import defaults freshly verified: Stock Monitoring false; Price Monitoring false.
- Local prepared manifest is not proof of saved AutoDS connections.
