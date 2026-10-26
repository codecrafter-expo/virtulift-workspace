# V3 mapping completed - October 25, 2026

User explicitly approved brief monitoring activation for V3, followed by switching both settings OFF and repairing availability. AutoDS contact and purchases were not authorized or performed.

## Saved mappings

Direct Connect succeeded. Reloaded AutoDS Variants (96) confirmed all 96 saved Buy IDs match the approved V2 supplier manifest with zero mismatches. See saved-96-verification.json.

Stock Monitoring and Price Monitoring enabled at connection, then were disabled, saved and confirmed OFF after reload. Auto Order remains ON; no orders were manually submitted. monitoring-off.png shows the saved settings.

## Availability repair

Connection changed all 96 inventory policies to DENY, enabled tracking on formerly untracked inventory and moved all 96 variants from General profile to AutoDS Free Shipping. Shopify then reported 0 available variants. Restored the exact pre-connection inventory policy/tracking settings and dissociated only these 96 variants from the AutoDS profile, returning them to their original General profile. Readback confirmed all 96 available, with tracking, policies and shipping assignments matching baseline. No theme changes or V2 changes.

A separate public Shopify product JSON request, labelled CelesteQAbot, confirmed product 8021469331507 has 96 variants and all 96 available. See storefront-product.json. Final visual button sweep could not be completed because native Chrome could not be activated. No checkout or purchase test was performed.

AutoDS displays current buy prices of $6.39-$16.97. Saved ASINs match approved choices; historical supplier-price caps are not freshly verified.

The initial approval-review block and prepared screenshot are historical draft evidence, superseded by the successful saved verification.
