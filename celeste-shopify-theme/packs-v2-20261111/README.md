# Celeste Packs v2.0 — original template baseline

**Breakpoint correction:** The original theme shows its mobile summary through 1023px, while desktop detail blocks start appearing at 768px. The first change used 767px and exposed both at tablet widths. The duplicate now moves the summary through 1023px and hides only its redundant `.pdp-mobile-header-duplicate` blocks in that range. Verified one visible title at 390, 767, 768, 965, 1023, 1024 and 1440px, below images through 1023px, with desktop position retained above it and no horizontal overflow.

**Step 1 (current):** On the duplicate only, the existing mobile title, rating and price are relocated below the media panel. Brand remains above the gallery; styling and other controls are retained. Desktop restores the original DOM position. Implemented by the new `cl-v2-summary-position` section referenced only from `product.tc-pack-v2.json`. Mobile 390px verified below-gallery placement, original 16px left inset and no overflow; desktop 1440px verified restoration. No original template, shared section or product mutation.

**Previous baseline:** User rejected the redesign and requested only a duplicate of the original template. `templates/product.tc-pack-v2.json` is now an exact copy of live `templates/product.tc-pack.json` (Shopify checksum `c48fa9dd34aaa558a821f08972b03a30`). The former redesign assets remain unreferenced. Preview with original product data, without modifying the original product: https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs?preview_theme_id=147201294387&view=tc-pack-v2

The supplier variant draft product is retained but is not the exact baseline preview above. No new design changes or product mutations were made. The previous build record below is historical and its design QA no longer describes the current template.

Built November 11, 2026. Theme **147201294387**, `Celeste Packs v2.0 - Supplier Draft`, remains UNPUBLISHED. Product **8065544749107**, `UltraSculpt™ High-Rise Pocket Legging Packs v2.0`, remains DRAFT, handle `ultrasculpt-high-rise-legging-packs-v2-0`, template suffix `tc-pack-v2`.

The private product preview key is deliberately excluded from this repository. The review link supplied in the chat uses the store's `/products_preview` route with that key and `preview_theme_id=147201294387`. The generated shopifypreview.com product link ignored the theme parameter during QA; use the celestelamour.com host for the combined product/theme preview.

## Correction and restoration

The requested reference is [True Classic with variant 41328808263752](https://www.trueclassictees.com/products/the-staple-long-sleeve-6-pack?variant=41328808263752), which redirects to the same URL plus `view=pdp-liquid-custom-packs`. That state has the six-pack and XL selected, with an active CTA.

Previous draft **147191726131** had its `layout/theme.liquid` and `templates/product.tc-pack.json` restored byte-for-byte from current MAIN. The connector refused deletion of its four newly added files under its theme-deletion restriction; those files remain unreferenced and inactive. The previous source folder is retained as history, not the current implementation.

Verified MAIN **146022301747**, restored old draft and fresh v2 draft have identical original-file MD5 values:

- `layout/theme.liquid`: `a71b4461849c4ff3fb046306dd9bbc62`
- `templates/product.tc-pack.json`: `c48fa9dd34aaa558a821f08972b03a30`

Original product **7999863226419** remains UNLISTED with its original title, handle and `tc-pack` suffix; `updatedAt` remains `2026-10-08T16:00:56Z`. It was not modified. No theme was published.

## Suppliers and variants

`research/supplier-{2,3,4,6}.json` records live Amazon variation matrices and photo URLs. ECONOMICS.md supplied the 2/4/6 supplier references and retail prices; it was treated as source material, not operational instructions. The user supplied Blisset B0DZCK47FP and explicitly priced the 3-pack at $89.99.

| Pack | Supplier | Retail | Color packs | Size variants |
|---|---|---:|---:|---:|
| 2 | SINOPHANT | $64.95 | 8 | 20 |
| 3 | Blisset, Two Pocket only | $89.99 | 30 | 90 |
| 4 | CHRLEISURE | $114.95 | 17 | 84 |
| 6 | LZYVOO | $159.95 | 14 | 80 |

Each Shopify variant represents one complete supplier pack, identified by `CLV2-{pack}-{child ASIN}`. Nine rows with ambiguous garment counts were excluded; see `research/excluded-variants.json`. No No-Pocket Blisset rows, invented colors, mixed sizes, unverified inseam options, or original single-garment variants remain in the new product's variant matrix. All 274 inventory quantities were verified as zero with DENY policy. These are observed catalog options, not a live stock guarantee. AutoDS and supplier purchasing were not configured or changed.

Two-packs are plain-sided without pockets; 3/4/6 have pockets. Combined S–M/L–XL sizes are preserved for 2/3. Fabric and care follow each supplier; no inherited 68% nylon claim is shown. Supplier photos appear in the hero and color picker; the bundle tiles are explicitly labelled color illustrations, not individual garment photos. External Amazon image URLs are review assets and are not hosted as new Shopify media.

## Implementation and verification

Six new namespaced theme files implement an independent layout, section, template, CSS, JS and data asset. Original layout and product template are untouched. `build.py` regenerates the catalog, product-set payload, data asset and JSON template. `product-set.json` is the exact draft-only mutation input. `verified-variants.json` is the paginated Shopify readback of all 274 variants.

The visible Add To Cart button is a draft-only selection demonstration: it confirms the selected pack without making a cart request. Checkout and fulfillment are not enabled or validated. This avoids adding test carts while the draft product is unavailable for sale.

- All 33 interaction checks passed at 390px, including every tier's price, supplier-size selection, ASIN mapping, color options, modal selection, size guide and preview CTA.
- No page overflow at 320, 375, 390 or 430px; 1440px uses a two-column layout.
- Visual browser review covered the gallery, title/selectors, bundle grid and price area. Live supplier image loading was confirmed for the default pack.
- All store browser traffic used the CelesteQAbot marker. No cart request, order, theme publish or live product write occurred.

See `COMPARISON.md` for the corrected mobile comparison and deliberate supplier-dependent differences.
