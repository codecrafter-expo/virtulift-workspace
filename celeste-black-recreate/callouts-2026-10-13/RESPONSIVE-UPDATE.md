# Responsive gallery update — October 13, 2026

The current six-color gallery uses Black, Carbon, Hot Fudge, Grass Grey Green,
Volcanic Ash, and Evening Red. This update supersedes the earlier Mood Indigo /
Aura Orange batch described in README.md.

## Images and mapping

- 24 newly generated square mobile images: one hero and three callouts per color,
  all 1254 × 1254. Callout text and arrows are inside each image; hero subjects
  leave space for the HTML offer stamp. The mobile batch was generated with
  garment-logo removal instructions and visually inspected.
- Six new portrait callouts for Grass Grey Green and Evening Red, 1164 × 1351.
- Desktop retains its portrait heroes and the existing portrait callouts for the
  other four colors. No square mobile files are selected at desktop widths.
- All 30 new files have permanent Shopify CDN URLs and MediaImage IDs in
  responsive-upload-receipts.json. Source paths and prompts are retained in
  responsive-generation-results.json; checksums are in responsive-deliverables.json.
- The two successful generation retries omitted from the prior manifest were
  recovered from the original chat's image-generation records.

## Theme behavior

Only unpublished theme 146337497139 was updated. Four files are in repair-after/:
assets/sb-pdp.css, assets/sb-pdp.js, sections/sb-main-product.liquid, and
snippets/sb-responsive-gallery.liquid. Shopify readback matches all four files.

The picture source uses square files through 989px and portrait files from 990px.
Every gallery image changes with the primary selected color. Selecting another
color for the free pair leaves the main gallery on the primary color. Images use
object-fit: contain. The offer stamp belongs to the first slide and scrolls away
with it, leaving callouts unobstructed.

The live theme was not published. Product variants, pricing, inventory, cart code,
and reviews were not changed by this update.

## Verification

Run qa_responsive_gallery.py for mobile 390 × 844, short mobile 375 × 659, and
desktop 1440 × 1050 checks. It verifies 72 actual currentSrc values, decoded image
dimensions, containment, slide visibility after scrolling settles, color changes,
free-pair isolation, viewport resize, and price/review stability.

verify_breakpoint.py independently checks all 48 sources at 989px and 990px and
saves narrow-phone screenshots of the first/last gallery positions. Results are
in qa/responsive-results.json and qa/independent-breakpoint-results.json. All
browser requests identify as CelesteQAbot. No cart additions or orders were made.

## Rebuild and rollback

Run package_responsive.py, then build_responsive_repair.py to recreate the exact
mapping and theme patch from the saved upload receipts. Image packaging copies
the generated PNGs without altering their pixels.

Restore the three original assets/section from repair-before/ to roll back this
update. The new snippet and uploaded files can remain unused. verified-before/
is the independently fetched pre-deployment snapshot. The theme role and original
content were checked again immediately before writing to prevent overwriting
concurrent changes.

Raster files are excluded from Git by the workspace hard-deny rules. They remain
locally in responsive/ and permanently hosted at the recorded Shopify CDN URLs.
Scripts, mappings, prompts, verification results, and rollback files are backed up
in the workspace Git repository.
