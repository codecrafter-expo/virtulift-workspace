# UltraSculpt callouts for six colors

**Latest:** See [RESPONSIVE-UPDATE.md](RESPONSIVE-UPDATE.md) for the square-mobile /
portrait-desktop repair and the current Grass Grey Green / Evening Red palette.
The record below describes the earlier portrait batch.

Prepared for the simple-bogo preview of product 7990595289139, theme 146337497139.
The available preview colors were read on October 13, 2026 with CelesteQAbot headers:
Black, Carbon, Hot Fudge, Mood Indigo, Volcanic Ash, and Aura Orange.

## Deliverables

Each color has the three gallery callouts in `final/<color>/`:

- `02-shape-support.png`: Flat Tummy Effect / Shape & Support, with both inset photos.
- `03-slimming-look.png`: A Slimming Look, with waistband arrows.
- `04-no-roll-no-slip.png`: No Roll, No Slip, with stretch pose and arrow.

Black uses the three unchanged original source images. The other 15 assets were
recreated with the built-in imagegen tool, using one black callout as edit target
and the corresponding existing variant product photo as the color reference.
The full prompts and generated-file provenance are in `generation-manifest.json`.
The source URLs are in `source-manifest.json`. No CLI/API generation was used.

The existing portrait layout is preserved. These are color recreations, not
square-layout redesigns. Aura Orange intentionally follows its existing red-toned
product photo rather than the orange swatch. Product photography remains the color
reference; this is not a physical fabric color calibration.

Open `review.html` for comparisons with all six existing color references.
`callouts-six-colors.zip` contains the 18 callouts, review gallery, six references,
and a deliverable manifest. `deliverables.json` records color, gallery position,
dimensions, checksums, and generation method.

## Validation and publishing status

All generated outputs are visually reviewed for text, color, insets, arrows,
product details, and composition. `package_assets.py` verifies image decoding,
complete 6 x 3 coverage, and unique checksums before packaging.

The 15 newly generated images are uploaded to Shopify Files and all reached
READY. `shopify-callouts.json` maps all 18 callouts to their CDN URLs and media IDs.
The images are wired into unpublished theme 146337497139 through
`assets/sb-pdp.js`, `sections/sb-main-product.liquid`, and the new
`snippets/sb-color-callouts.liquid`. No live theme was published and no product
variant assignments were modified.

All three callouts now switch with the primary selected color. Choosing a
different color for the free pair keeps the main gallery on the primary color.
Custom image overrides in theme blocks are preserved. The existing gallery
sizing was retained; its small mobile image presentation is a separate concern.

Bot-labelled Chrome QA passed all six colors at mobile (390 x 844) and desktop
(1440 x 1050) widths, covering 36 callout URL/load checks. Pricing and the review
count were unchanged through each selection. See `qa/results.json` and the local
screenshots. No cart additions or orders were made.

Original files are under `theme-before/`; deployed files are under `theme-after/`.
Restore the original main section and PDP JavaScript to roll back the gallery
change. The new snippet and uploaded files may remain unused without affecting
the page. Before deployment, the theme role and original file checksums were
re-read to guard against concurrent changes. Readback confirmed the saved patch.

The workspace's hard-deny rules exclude raster images and ZIP files from Git.
Code, prompts, source manifest, review HTML, and deliverable manifest are backed
up to Git; generated images and the ZIP remain in this workspace. The generated
images also have persistent Shopify Files URLs recorded in the mapping.

## Rebuild package

`python package_assets.py` copies the recorded generated outputs, preserves the
Black originals, validates the set, and rebuilds the gallery and archive.
`prepare_sources.py` retrieves the exact reference assets from the locally saved
preview snapshot using bot-labelled requests. Source snapshots remain untracked.
