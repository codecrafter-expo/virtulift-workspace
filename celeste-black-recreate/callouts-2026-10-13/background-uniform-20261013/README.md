# Shadow-preserving gallery update — October 13, 2026

Target: unpublished Shopify theme `146337497139`, product view `simple-bogo`.

The user requested a consistent cool-gray photographic backdrop while retaining natural shadows, the slimming/pockets image second, and a persistent BUY 1, GET 1 FREE stamp anchored to the gallery frame without covering photography.

## Assets and order

- Six colors: Black, Carbon, Hot Fudge, Grass Grey Green, Volcanic Ash, Evening Red.
- Four photos per color in each of two layouts: 24 square mobile and 24 portrait desktop images.
- Order: hero → A Slimming Look → Flat Tummy / Shape & Support → No Roll, No Slip.
- Mobile source selection: through 989px; portrait desktop from 990px.
- Opaque images preserve contact shadows and photographic lighting; the surrounding frame uses reference color `#D8DFE3`.
- The stamp is a direct child of the gallery stage in a reserved top strip, outside the scrolling track.

`manifest.json` records all final paths, dimensions, SHA-256 hashes, and built-in image-generation prompts. `opaque-final/` holds the 48 final local images. The abandoned transparent-cutout outputs are not used.

`uploads/` holds durable per-image Shopify upload receipts. `package_uploads.py` requires all 48 receipts and matching local hashes before writing `responsive-shopify-images.json` and `upload-receipts.json`.

## Theme build and rollback

`theme-before-response.json` preserves the exact API response and source bodies. `fresh-before/` is the corresponding rollback snapshot; `before-checksums.json` records Shopify MD5 values. `build_theme.py` produces five files in `theme-after/`, preserving existing offer, pricing, variants, reviews, and free-pair behavior.

Only these files are in deployment scope:

- `sections/sb-main-product.liquid`
- `assets/sb-pdp.css`
- `assets/sb-pdp.js`
- `snippets/sb-responsive-gallery.liquid`
- `templates/product.simple-bogo.json`

Rollback uses the same five files from `fresh-before/`, only after checking that theme `146337497139` is still unpublished. No theme publishing is part of this update.

## Verification

`review_outputs.py` checks opacity and dimensions, copies generated files unchanged, and renders six visual review sheets. `qa_gallery.py` checks every color and slide at 390px, 375px, 1440px, 989px, and 990px; verifies correct responsive sources, full slide visibility, order, a fixed unobstructed stamp, free-pair isolation, resizing, and stable price/review text. All storefront browser requests use `CelesteQAbot`.

Raster images and screenshots are excluded from Git by the workspace policy; prompts, CDN URLs, upload receipts, scripts, theme files, and QA results provide the persistent backup.
