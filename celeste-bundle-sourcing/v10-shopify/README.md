# UltraSculpt V10 — V7 clone with a compact Select Offer toggle

Created November 6, 2026 at the owner's request. Shopify product `8057659490355` is a DRAFT named **UltraSculpt High-Waisted Tummy Control Leggings V10.0**, handle `ultrasculpt-high-waisted-tummy-control-leggings-v10-0`, assigned template `square-hero-v10`.

The product and template live in the same unpublished theme as V7/V8: `147038044211`. No existing product, V7/V8 file, or live theme was changed.

## Change

The entire pictured section is absent from the V10 DOM: Bundle & Save header, all three comparison cards, their expanded contents, and Gifts Unlocked. This is a structural removal, not a CSS hide.

The remainder of V7 is preserved: header and opening, gallery, product copy, premade colour choices, individual pair cards, native shared size/length controls, delivery, CTA, four detail accordions, service/payment sections and cross-sell. The owner's compact refinement removes the colour instruction box and places the two original shipping/guarantee bullets immediately below Add to Bag.

The former solid-green offer banner is now a **Select Offer** segmented control, based on the actual Grün’s “How many Adults?” control at https://gruns.co/products/gruns. Three equal segments stay in one row on mobile and desktop: **Buy 1 Get 1 Free ($64.95)**, **Buy 2 Get 2 Free ($114.95)**, and **Buy 3 Get 3 Free ($159.95)**. Each label uses two concise lines. The default remains tier 2; `config.json.default_tier` controls the initial selection.

Changing the offer updates the visible 2/4/6 pair cards, four premade colour packs for that tier, CTA price and draft review. Existing manual colours and shared size/length choices are preserved. Native radio inputs provide keyboard navigation; the selected segment uses a pale mint background and the larger offers activate the “Buy More. Save More.” badge.

The premade choices now appear under **Select Bundle** in one row of four compact rectangular buttons on mobile and desktop. Each button has a short name and colour dots. Long colour lists and the explanatory paragraph are removed; full colour contents remain in accessible labels and the selected pair photos below. Underlying preset IDs and supplier colour compositions are unchanged. Both new headings match the native Length and Select Size field labels.

The existing draft-only review behaviour is preserved. No purchase, checkout, subscription or fulfillment integration was enabled.

## Build and isolation

`before/` contains the 22 V7 text files copied only after verifying their checksums against the Shopify Admin theme. `build.py` produces independent V10-named files in `after/`. V10 has its own section, template, styles, scripts and snippets. Shared theme components and existing image URLs remain shared, as in a normal Shopify template duplicate.

The V10 controller initializes and switches bundles without the removed comparison-card host. Palette/opening styles and portrait configuration remain available outside the removed section. The seven editable offer, preset and pair-gallery source files are in `src/`; the build copies them into `after/`. There are now 26 isolated V10 files.

Rebuild: `python celeste-bundle-sourcing/v10-shopify/build.py`. Current browser QA: `python celeste-bundle-sourcing/v10-shopify/compact-refinement/qa_refinement.py` and `python celeste-bundle-sourcing/v10-shopify/compact-refinement/qa_pair_gallery.py`, with the private preview URL in ignored `access.private.json`. Earlier QA directories remain historical evidence.

The November 9 refinement uses the existing approved 1254×1254 black walking image as the first photo in each Black bundle card only. It clones each pair's image list; the global colour/media map, main product gallery and its thumbnails are not changed. Per-pair previous/next arrows, keyboard arrows and native horizontal touch swipe navigate the remaining photographs independently. Vertical page scrolling remains native. No product media was generated, uploaded, reordered or replaced.

## Verification evidence

The subsequent `style-polish/QA.md` refinement softens pair-gallery arrows, matches Compare Length to Size Chart, and updates the four benefit labels/icons, including Fits Every Body in two rows with no label wrapping. It preserves gallery source and navigation behavior.

- `product-verification.json`: duplicate operation COMPLETE; all 96 variant definitions, 62 media items, options, description, vendor, product type and tags preserved.
- `v7-preservation.json` and `deployment-verification.json`: V7 pre/post hashes unchanged; all 22 V10 files match the local build; theme remains UNPUBLISHED.
- Root `qa-summary.json`: original clone checks, retained as historical evidence.
- `offer-toggle/research/RESEARCH.md`: live Grün’s measurements and interaction findings.
- `offer-toggle/deployment-verification.json` and `offer-toggle/qa-summary.json`: the prior 24-file selector revision and its checks.
- `compact-refinement/deployment-verification.json`: all 26 current V10 files match the build; all 22 V7 files are unchanged; product/theme remain DRAFT/UNPUBLISHED.
- `compact-refinement/qa-summary.json`: 231 bot-labelled responsive and interaction checks at 320, 393 and 1440 pixels, including exact native heading typography and direct placement of trust bullets below the CTA.
- `compact-refinement/main-gallery-before.json`: 62 main gallery images and 62 thumbnail records at mobile/desktop widths; the current gallery matches this predeployment baseline.
- `compact-refinement/pair-gallery-qa-summary.json`: 101 passing independent arrows, keyboard, real touch swipe and gallery isolation checks. Screenshots and verbose results are local in ignored `compact-refinement/qa/`.
- `compact-refinement/ECONOMICS.md`: separate November 6 supplier listing observations and shipping-inclusive cost assumptions, with processing/returns estimates and break-even formulas.

All cart/checkout writes are blocked during QA. No publication or AutoDS changes are authorized by this build.

## Rollback

V7 remains the untouched fallback. V10's files and product are isolated; do not restore V10 files over V7. If a V10 revision is needed, rebuild only this directory and update only filenames containing `v10` in the existing unpublished theme.

`offer-toggle/before/` contains the previous V10 build/config and the replaced theme files. Restoring the prior V10 section/controller/template removes the selector; the two newly added selector files can remain unreferenced. The root `before/` remains the original V7 source snapshot.
