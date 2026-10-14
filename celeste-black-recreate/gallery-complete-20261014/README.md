# Complete UltraSculpt responsive gallery

Target: unpublished Shopify theme `146337497139`, product `7990595289139`, template view `simple-bogo`.

Preview: https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95?preview_theme_id=146337497139&view=simple-bogo

## Result

- Mobile uses square artwork below 990px; desktop uses portrait photographs.
- Each color has its original centered hero, A Slimming Look second, the other two benefit slides, then the remaining linked product photos.
- Black and Grass Grey Green have 11 slides each; Carbon, Hot Fudge, Volcanic Ash and Evening Red have 10 each: 62 total.
- The BOGO stamp is removed. One image fills the carousel frame at a time.
- Changing the main color resets to its hero. Size/free-pair changes and viewport resizing retain the selected main-gallery photo.
- Both paid- and free-pair color swatches are visible on first entry. They start on the default color and can be changed independently. The same-color toggle still collapses the free picker and makes both pairs follow the paid selection.
- The stray `Â` before the button separator was a legacy UTF-8/Windows-1252 encoding error. Separator dots, trademark, apostrophes and FAQ dash are corrected; HTML entities and JSON Unicode escapes prevent the same serialization error.
- Logos were removed from the leggings and white tops. Four remaining desktop waistband emblems were repaired with a conventional fabric clone after the user authorized a local pixel editor.
- Evening Red's mobile waistband detail uses a top-aligned square detail crop of the retouched source, preserving the full waistband; the bottom 256px of the original portrait is outside the mobile crop. Its desktop version keeps the complete original frame.
- Price, rating and review display were preserved: $49.95, 4.6, and 10,837 reviews at verification time.

## Assets and provenance

`generation-jobs.json` links 44 original hero/detail photographs to product media IDs. Black's three pre-existing benefit photos are represented by the corresponding responsive benefit artwork. Tiny color swatch thumbnails are excluded from gallery photography.

`final-assets.json` records 75 new files: 44 mobile squares and 31 desktop retouches, with local SHA-256 hashes. `uploads/` contains one permanent Shopify CDN receipt for each. The other desktop images reuse already unbranded original portraits; the 36 existing responsive benefit images are retained.

`retouch_remaining.py` preserves the original portrait pixels outside the small emblem repair area. `retouch-review.png` shows before/after detail comparisons. Generated images and originals are retained locally; raster files are intentionally excluded from this repository by its existing hard-deny policy. CDN URLs, source URLs, generation records, hashes and code are backed up in Git.

## Implementation and verification

Five theme files were written: `assets/sb-pdp.js`, `assets/sb-pdp.css`, `sections/sb-main-product.liquid`, `snippets/sb-responsive-gallery.liquid`, and `templates/product.simple-bogo.json`. The template changes repair seven text strings only. No theme was published and no product media assignments were changed.

`build_theme.py` builds `after/` from the verified `before/` snapshot and upload receipts. `followup-readback-verification.json` confirms the final five deployed files and unpublished theme role; `final-readback-verification.json` records the preceding gallery-only checkpoint.

`qa_gallery.py` tests every slide at 375, 390, 989, 990 and 1440px: selected source, natural dimensions, full visibility, centered contain rendering, counts/order, page overflow, color resets, size/free-pair isolation, resize preservation, price/review stability, both color rows visible on entry, same-color toggle, corrected encoding, and page errors. Every storefront request carries CelesteQAbot. The Shopify editor-only preview bar is hidden in the test browser to avoid covering the cookie dialog. Results are in `qa/responsive-results.json`, per-width context receipts, and `qa/summary.json`.

Run from the Desktop root:

```powershell
python celeste-black-recreate/gallery-complete-20261014/package_final.py
python celeste-black-recreate/gallery-complete-20261014/build_theme.py
node --check celeste-black-recreate/gallery-complete-20261014/after/assets/sb-pdp.js
python -u celeste-black-recreate/gallery-complete-20261014/qa_gallery.py
```

`retouch_remaining.py` is an editing source script, not a prerequisite for ordinary verification. Do not rerun image generation or uploads when valid receipts already exist.

## Rollback

The five corresponding files under `before/` are the rollback copies. Before restoring them, verify theme `146337497139` is still unpublished and confirm no later owner has changed these files. Restore only these five files through a validated `themeFilesUpsert` operation. Never publish as part of rollback.
