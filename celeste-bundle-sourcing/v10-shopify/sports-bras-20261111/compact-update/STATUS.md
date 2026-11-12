# Compact cart update — review status

The new compact three-pack selector **passed simulated local UI checks at 393px, 430px and 1440px**, recorded in `qa-local/qa-results.json`. Zero storefront requests were made. The 393px report records a 148.25px card, inline controls, compare-at above price, no overflow, one simulated native pack line, three visual rows and group removal. This is distinct from actual Shopify acceptance/checkout testing, which remains incomplete.

## Images

Matching-pose individual image coverage is **12 of 12 colors**:

| Color | File under `../images/individual/` | Source |
|---|---|---|
| Black | `black.png` | Generated edit |
| White | `white-manual.png` | Manual non-generative garment recolor |
| Blue | `blue.jpg` | Exact supplier original |
| Green | `green.png` | Generated edit |
| Colony Blue | `colony-blue.png` | Generated edit |
| Brown | `brown.png` | New generated edit |
| Grey | `grey-matching-pose.png` | New generated edit |
| Light Grey | `light-grey.png` | New generated edit |
| Dark Blue | `dark-blue.png` | New generated edit |
| Quetzal Green | `quetzal-green.png` | New generated edit |
| Red | `red.png` | New generated edit |
| Plum Red | `plum-red.png` | New generated edit |

White is complete through the user's chosen manual non-generative method. `../manual-recolour.cjs` performs a garment-masked luminance remap from preserved `manual-source.png`. The audit records **679 × 849 pixels, 122,873 changes and zero changes outside the mask**. Source, mask SVG/PNG, overlay and `white-manual-audit.json` are retained. White is a color representation, not a photographed white sample.

Catalogue and garment-color-transfer prompts produced the other newly generated colors, but do not prove the exact cause of earlier moderation failures. Prompt/status records in `retry-*-20261111.json` preserve historical attempts; those earlier blocks are no longer outstanding image gaps.

All successful outputs were visually reviewed for the requested pose, framing, garment coverage and supplier color. Generated edits are not pixel-identical originals; small photographic details may vary. Matching poses are required. Do not use a different color or pose for a missing image. The old `grey.png` is incorrectly classified supplier Black and remains excluded.

All 12 uploaded individual-image URLs are now verified in the final draft configuration, and all 13 supplier packs have complete individual-color mappings. [Open individual image review](../REVIEW.html).

## Draft installation

Draft theme **147176914995** remains **UNPUBLISHED**. The final compact CSS/JS and image configuration were uploaded and reread; `sections/sb-cart.liquid` is unchanged in this revision. The three checked live-theme files in **146022301747** retain their prior hashes. Evidence: `theme-before.json`, `theme-after.json` and `image-uploads.json`.

The catalog retains 13 genuine fixed supplier packs; the compact selector presents **three ranked recommendations** using first-legging color, color overlap and selected-size availability. Preserve the 36px inline controls and approximately 150px card.

## Testing distinction

- Earlier local simulated cart UI passed at 393px, 430px and 1440px with zero storefront requests. Those results are for the prior revision.
- New compact-selector simulated UI checks: **passed at 393px, 430px and 1440px**, with zero store requests. Screenshot artifacts are under `qa-local/`.
- All **23 local frontend checks** passed (`../tests/frontend-behavior-results.json`).
- Actual Shopify bra-add acceptance, removal and checkout: **unverified**. The latest real-browser attempt reached the correct draft and cleared its isolated cart successfully (HTTP 200), but the initial leggings `POST /cart/add.js` returned 429 before the bra Add action. No add retry or order occurred. All three bounded final cleanup attempts returned 429 (`qa-draft/qa-393.json`); an empty cart could not be confirmed and the isolated context was closed.
- No live-theme publication or AutoDS connection is part of this update.
