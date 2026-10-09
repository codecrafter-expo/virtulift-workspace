# Breeze Ruched Tee dedicated product review — October 9, 2026

Product: **7847444512819**, currently titled Cool-Touch Ruched Crew Top. Scope: this product only. No AutoDS changes, purchases, support messages, or Shopify writes were made.

## Outcome

The available evidence does **not** support completing all 100 variants under the current $15 Amazon ceiling. The immediate order candidate remains **#1191, Illusion Blue / L → SAMPEEL Mint Blue / L, B0DWXG43FH**. The coordinator previously observed $14.99; this dedicated review could not refresh that selected child's price or stock because its public page returned a cache miss. It is a close substitute, not a demonstrated exact shade or fabric match.

## Reused evidence and coverage

- `ruched-original-100-oct09.json`: read-only Shopify catalog evidence, 20 colors × XS/S/M/L/XL = 100 variants.
- `ruched-sampeel-oct09-audit.md`: 44 specific SAMPEEL child ASINs for 11 colors × S/M/L/XL. These are supplier identity leads, not 44 approved original-variant matches.
- [SAMPEEL source](https://www.amazon.com/dp/B0DHS3WRVM) was accessible again in this review, but the web source is explicitly cached from last month. It does not establish today's selected-variant prices or availability.

Hard coverage gaps within this SAMPEEL family total **at least 24 distinct original variants**: all 20 XS rows, plus Chocolate Martini S/M/L/XL. Chocolate Martini XS is already included in the 20 XS count. There is no XS size or solid brown in the inspected family.

The other 76 rows are not automatically cleared. Several original pastel shades still need visual comparison; all corresponding selected-child prices need verification. The original product is 88% nylon / 12% elastane, loose, hip length, with short sleeves. SAMPEEL uses a different fabric blend and cap sleeves. The original size-chart metafield contains a leggings chart, so it cannot substantiate an XS-to-S substitution or shirt-size equivalence.

## Focused additional search

Targeted searches for XS and brown relaxed crew-neck ruched tops did not establish a qualifying Amazon family. They did reveal a primary-retailer fallback worth preserving if supplier scope later changes:

- [Target A New Day Brown XS](https://www.target.com/p/-/A-1011277565): cached primary page lists $15, in stock, relaxed crew neck, cap sleeve, side ruching; XS body guide bust 33–34 / waist 26–27 / hip 35–36 inches. It has brown, black and teal green and XS–4X. Material 61% recycled polyester / 33% rayon / 6% spandex, ribbed, waist length; therefore still differs from the original hip-length nylon garment. Cache age two months means price and stock need a fresh UI check.
- [Target Brown L](https://www.target.com/p/-/A-1011277547): last-week cached listing shows $9.75; [Brown M](https://www.target.com/p/-/A-1011277544), three-week cache, shows $12. These are **not Amazon suppliers and not approved mappings**.

## Follow-up: new family found and verified by coordinator

The earlier XS/brown gap is partially addressed by a new PRETTYGARDEN family. The coordinator opened **Brown S B0G4D625CP** and confirmed **$14.99, in stock, shipped by Amazon**. Other brown child identities from that UI are XS B0G4D5YZCG, M B0G4D62HT8, L B0G4D2G4BF, XL B0G4D89YTF; their individual price/stock checks were still in progress when this file was updated. The family uses XS=US0–2, S=4–6, M=8–10, L=12–14, XL=16–18. It is a fitted, asymmetric ruched crew-neck short-sleeve cotton/elastane style substitute. [Amazon Brown S](https://www.amazon.com/dp/B0G4D625CP).

The other newly discovered Verdusa family B0DYDLJ3DF was rejected after the coordinator's live check found $26.99 across the inspected Medium colors. Do not retry it under the $15 ceiling. OQQ's primary ruched tee family has S–XL only, $17.99 and Black only on its [brand page](https://oqq.com/products/crew-neck-ruched-stretch-fitted-tee-shirts-tops); it does not close the XS gap.

Fresh read-only original color metadata and variant images are saved in `breeze-color-evidence.json`. Important correction to name-based assumptions: **Mango Mint is mustard yellow #CFB125**, not mint green. The full 100-row directional plan is `breeze-100-selection-directions.json`. It includes 65 rows with specific candidate ASINs (some supplier identities reused), with all rows still requiring the indicated price, stock, and visual checks. This is not an import-ready or saved mapping.

Six XS colors still need a new source or a visually defensible PRETTYGARDEN option: Vintage Violet, Mango Mint, Hydro, Nimbus Cloud, Fusion Coral, and Honeydew. The plan keeps these supplier-color fields empty rather than presenting unrelated colors as matches. PRETTYGARDEN directions for the other 14 XS colors are recorded. SAMPEEL Solid Yellow, Grey, Khaki and Lake Green S–XL still need exact selected-child IDs and fresh offer verification. Focused searches for remaining XS colors returned dresses, long sleeves, cowl-neck/button styles, or non-Amazon retailers; no additional qualifying Amazon child was established.

## Final live palette decision

Coordinator-supplied live palette evidence is now saved in `breeze-pretty-live-palette.json` and incorporated into the 100-row directions. PRETTYGARDEN has no purple, mustard, gray, mint, or coral option. Its Green is bright teal, not the original muted Hydro or pale Honeydew. **At least six XS rows therefore remain unmappable with these two families:** Vintage Violet, Mango Mint, Hydro, Nimbus Cloud, Fusion Coral, Honeydew. Mapping them to unrelated colors would misrepresent the customer's selection.

There is also price risk within PRETTYGARDEN: observed Small Light Khaki and Rose Red are $17.99; Small Dark Green is $16.99. The other 11 observed Small colors are $14.99. Do not transfer these Small prices or ASINs to XS or another size. Brown Small is the live selected offer confirmed at $14.99 and in stock. Actual Pink is bubblegum and Army Green dark olive, so the tentative dusty/pale-pink and sage XS directions are not approved exact matches. Fitted cut and pronounced pointed asymmetric hem remain material style differences from the original loose hip-length tee.

**Full 100 mapping cannot be completed honestly from the verified sources. AutoDS eligibility has not been achieved or checked by this agent.** The 100-row file is a directional worklist with explicit blockers, not a CSV ready for upload. No further broad search or failed-source retry was performed after the live palette decision.

## Concrete next action

For #1191, preserve the existing Mint Blue L candidate while verifying its current price, stock, and pictured shade in the Amazon UI. Completing the catalog needs a supplier with genuine XS coverage and brown, plus adequate shade coverage and a usable shirt size reference. Do not fill XS with S, collapse visibly different shades, or mark the product connected solely to enable the order button. No complete 100-row mapping is ready to save from this audit.
