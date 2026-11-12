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

**The later pinned-cart/navigation revision is now installed in the same draft.** Current handoff scope is five keys: the original four plus `assets/theme.js`, limited to a marked last-product tracker. Its original 104,757 bytes are preserved with a 2,061-byte append. The header and savings strip stay at the top, the footer stays at the bottom, and only items scroll between them. Keep shopping returns to the last valid product/variant. The paid bra row reads **Buy 1, Get 2 FREE**. The four checked existing live files remain unchanged (`../sticky-footer/theme-after.json` / `deploy-result.json`). `../DEPLOY-FILES.json` records the current reviewed file hashes.

The catalog retains 13 genuine fixed supplier packs; the compact selector presents **three ranked recommendations** using first-legging color, color overlap and selected-size availability. Preserve the 36px inline controls and approximately 150px card.

## Testing distinction

The latest approved **draft-only** revision replaces the old sticky green savings strip with a compact **You've unlocked FREE SHIPPING!** bar above the cart items, shown only when shipping qualifies. This bar scrolls with the items. The **Your bag / Keep shopping** header and footer stay pinned. Hide only the cart item scroller’s visible scrollbar; retain overflow scrolling, wheel/touch navigation and reachable content. Footer order is **Total → Savings → Shipping → Checkout Securely**. The existing aggregate compare value is struck through immediately left of payable; both are **18px**, with comparison weight **400** and payable weight **600**. The Savings and Shipping labels use **#07594b**. Savings displays a **minus amount**. The payable amount appears once and the button contains no price. A decorative white lock (16 × 18px) precedes Checkout Securely with an 8px gap; icon and text are centered together. Keep the accessible button label exactly Checkout Securely. Reuse existing authoritative compare, savings, shipping eligibility and payable calculations; a native bra pack counts once despite three visual rows. Current draft installation/readback and refreshed QA passed: **31 behavior checks** and **four simulated cases / 12 states at 320px, 393px, 430px and 1440px** (`shipping-unlocked-review/`). The states cover initial, scrolled and reduced viewport height; zero storefront requests or orders. Draft approval does not authorize live installation.

- Earlier local simulated cart UI passed at 393px, 430px and 1440px with zero storefront requests. Those results are for the prior revision.
- New compact-selector simulated UI checks: **passed at 393px, 430px and 1440px**, with zero store requests. Screenshot artifacts are under `qa-local/`.
- All **31 local frontend checks** passed (`../tests/frontend-behavior-results.json`).
- Latest pinned layout: **10 local cases / 30 scroll states passed**, drawer and page at 320, 375, 393, 430 and 1440px (`../sticky-footer/qa-after/results.json`). Header/savings/footer stayed visible, no item overlap, all content reachable, prices preserved. Zero storefront requests.
- **16 local navigation fixtures passed**, including variants, intermediate routes, history/BFCache and storage failure (`../tests/cart-navigation-results.json`). Zero storefront requests.
- Actual Shopify bra-add acceptance, removal and checkout: **unverified**. The last completed real test reached the correct draft and cleared its isolated cart (HTTP 200), but adding leggings returned 429 before the bra action; final cleanup was unconfirmed (`qa-draft/qa-393.json`). A later bounded rerun after the sticky update emitted no QA result and was stopped with exit code 1; no successful storefront cart operation was observed (`../sticky-footer/qa-draft/attempt-status.json`). No order was placed.
- No live-theme publication or AutoDS connection is part of this update.
