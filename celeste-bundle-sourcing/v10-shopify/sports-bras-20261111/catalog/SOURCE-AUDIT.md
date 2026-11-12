# Sports bra pack source audit

Read-only audit on November11,2026. No Shopify or AutoDS changes made by the audit script.

The existing reference product `7983587131443` remains DRAFT and tagged `amazon-reference`, `asin-B0DNPYC8CZ`, `do-not-publish`. It has no description HTML. Its generic original title includes unverified high-support/high-impact wording; the new storefront title should use the requested `UltraSculpt™ Sports Bras` without copying those performance claims automatically.

The exact supplier model is Nikuja, Amazon parent `B0DNM18X26`. Reference metadata was captured September24,2026. The fresh primary Amazon PDP evidence in `research/supplier-evidence.json` was captured November12,2026 UTC. All52 reference child-ASIN / pack / size mappings and all13 hero images match that fresh parent option mapping. This establishes valid supplier combinations, not current stock of every child. The supplier researcher observed only Black+White+Blue / Medium, `B0DNPYC8CZ`, as In Stock at $19.79; remaining children still need fulfillment-time stock checks.

## Exact pack catalog

13 packs, each in Small, Medium, Large, X-Large:

- Black+black+black
- Black+blue+green
- Black+grey+colony Blue
- Black+grey+dark Blue
- Black+grey+plum Red
- Black+grey+quetzal Green
- Black+light Grey+brown
- Black+white+blue
- Black+white+green
- Black+white+grey
- Light Grey+brown+colony Blue
- Red+grey+quetzal Green
- White+blue+green

Use each child's ASIN as the exact supplier SKU. Buy quantity1 means one supplier pack containing3 bras, all in the selected size. Do not create individual-color combinations or mix sizes inside a supplier pack.

## Images and fulfillment metadata

The reference has108 product images with exact supplier-pack alt text. All52 native variant media assignments are empty. The source `amz_media.gallery_by_colour` JSON preserves image order; the first image per pack is the actual Amazon hero. The mapping script verifies its filename against the matching product media and the fresh Amazon MAIN image.

`supplier-pack-metadata.json` includes every pack's hero URL, ordered gallery URLs, exact three colors, child ASIN by size, and historical reference variant ID. These Shopify-hosted URLs can be reused when assigning images to the dedicated new pack product. Do not assume native reference variant images exist.

`supplier-reference-map.csv` contains52 source rows. Run `build_supplier_mapping.py --catalog <new-product-snapshot.json>` to validate the new catalog and produce `shopify-autods-pack-map.csv` plus `shopify-pack-metadata.json`. The optional step fails if the new product is the reference product, if SKUs/options differ, if there are not52 variants, or if any native selling price differs from39.95.

The final AutoDS map is a handoff, not proof of an imported/mapped AutoDS product. No stock/price monitoring, auto-ordering or fulfillment settings were enabled by this work.

## Native line versus three visual rows

The + Add button should add one native variant with quantity1. The cart may render its three contents as three display rows with the total allocated $39.95, $0.00, $0.00. Every visual row must remove/update the same parent cart line. Its line subtotal remains $39.95, never three native units. Shopify checkout/order/AutoDS receive that single fixed-pack SKU.

Keep the new product out of the legacy Buy2Get1FREE collection and do not attach the old tank or V10-legging discount markers. `ARCHITECTURE.md` and `pricing-isolation-results.json` document the existing checkout function boundaries.
