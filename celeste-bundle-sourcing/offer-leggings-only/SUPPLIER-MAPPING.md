# Supplier mapping — November 5, 2026

Preview: http://127.0.0.1:8773/
Supplier: https://www.amazon.com/dp/B0CKZ4ZWYG

Six actual catalog colors: Black, Grey, Brown, Red, Army Green, Heather Grey. Photos are unedited Amazon product images, recorded in supplier-catalog.json with source child ASIN and image URL. Full Length and Capri use separate source photos. The manifest lists catalog combinations, not guaranteed inventory or delivery.

Customer label -> supplier size:
- Small / Medium -> Small-Medium (same physical supplier variant)
- Large / X-Large -> Large-X-Large (same physical supplier variant)
- 2XL -> XX-Large
- 3XL -> 3X-Large
- 4XL -> 4X-Large

The shared sizing is disclosed beside the selectors. Each pair retains the customer label, supplier size and exact child ASIN in the simulated bag data; supplier size and ASIN are also displayed in the bag. No live store or fulfillment integration has been installed.

The variant matrix controls enabled lengths and sizes. Invalid selections are cleared when the color changes. Shared fit switches off if selections become inconsistent. The exact available combinations should always be read from supplier-catalog.json rather than inferred as a full color/size/length Cartesian product.

Offers remain $109.99 / $159 / $189 for 2 / 4 / 6 leggings. Cost assumption remains $25 per two pairs, not a verified current Amazon checkout quote.

To recreate local photo files, run sync_supplier.py (requires Playwright with Edge and network access). Raster files stay locally excluded under the workspace asset policy; source URLs are backed up in the manifest.

## Celeste photo update
Full Length now uses the original Celeste black hero plus five built-in image_gen color edits referenced to supplier photos. See color-edit-manifest.json for prompts and provenance. These are color visualizations, not a verified photo of the supplied garment. Capri still uses the actual supplier photos. Catalog variants and fulfillment mappings are unchanged.
