# Asset placement guide

All names below are relative to `offer-reference/assets/`.

| Component | Asset | Notes |
|---|---|---|
| Paid standard leggings thumbnails in all cards | leggings-model-cutout.png | On-model black leggings, transparent; repeat as current code does. Never substitute folded art. |
| First tier free pair | leggings-model-cutout.png | One pair. |
| Middle tier free group | free-gifts-duo.png | ONE coordinated group photo: standard leggings + black shorts. Do not split/re-layer it. |
| Top tier free group | free-gifts-trio.png | ONE coordinated group photo: standard leggings + black shorts + black flares. |
| Gifts Unlocked extra leggings | leggings-model-cutout.png | Always unlocked, any selectable standard color. |
| Gifts Unlocked shorts and cart | gift-shorts.png | Exact owner-supplied supplier photo. Black only. |
| Gifts Unlocked flares and cart | gift-flare.png | Exact owner-supplied supplier photo. Black only. |
| Pair selection Black | black.png | Cropped walking model, black fabric. |
| Pair selection Carbon | carbon.png | Supplied cropped walking-model reference. |
| Pair selection Hot Fudge | hot-fudge.png | Match label to source option. |
| Pair selection Evening Red | evening-red.png | Match label to source option. |
| Pair selection Grass Grey Green | grass-grey-green.png | Match label to source option. |
| Pair selection Volcanic Ash | volcanic-ash.png | Match label to source option. |

Generated group photos are design mockup artwork. Use the supplied exact supplier photos and real product specifications to check product fidelity before launch. Do not invent or change garment details to match generated pixels. The original V3 HERO/GALLERY uses its existing product-media assets, not this offer-module art. All 62 original images are separately bundled and mapped in source-v3/download-manifest.json.

## Icons and fonts

Keep V3's existing benefit SVGs (sculpt arrows, dumbbell, phone, ruler), header icons, star row and styling from the actual source theme. Backups of every inline SVG found in the public HTML are in source-v3/inline-icons/. Locate original occurrence in source-v3/storefront.html for exact context. Global SVG sprite references may rely on the source theme; copy the real dependency when duplicating the template.

The offer demo's shipping truck and guarantee shield are inline in index.html, with standalone files in offer-reference/icons/. Checkmarks, plus signs, arrows and locks are source text/CSS, not missing image files. Preserve local offer fonts and measurements in their scoped module; retain original source typography for the protected V3 content. Public font resources linked by the page are in source-v3/theme-public-assets/; the real theme remains the authoritative font loader.

## Paths on Shopify

Upload/version assets with V6-specific names and reference them using appropriate Shopify asset/file filters. Local paths are for preview only. Never send a shopper to localhost, Amazon supplier URLs, or local drive paths. If using Shopify Files, save the returned CDN mapping. Do not overwrite original V3 asset names.
