# Independent Scrunch mapping audit

Draft review only. No AutoDS mappings changed and no order eligibility established in this audit. Latest ceiling is $15 per item, preferably under $10. Coordinator must verify selected new-item price, stock, save and Send To Auto Order availability.

## Integrity

All 100 proposed original variant IDs and titles match rows 1–100 of catalog-inventory.csv for ORIGINAL product 7988997128243, with 100 unique original IDs. Source proposals comprise 35 DLOODA and 65 Walifrey rows. All 100 ASIN/color/size labels agree with dlooda-source-options.json or the prior highrise-saved-mapping.json source evidence; mismatching rows: []. This establishes label consistency, not live price, visual equivalence or availability.

## Required replacement proposal

Row 51, Deep Woodland Green / 7/8 Length / XS, proposes DLOODA Armygreen X-Small B0H53V5SBQ. Coordinator observed a $16.99 tile: reject under current ceiling until selected price proves otherwise. Closest existing-source fallback is Walifrey Green Small-Medium B0D97RX9YZ, used in prior saved High-Rise mapping and currently proposed for matching Full Length rows56/57 and June Bug rows91/92. Historical saved family prices were $7.99–$9.99; this is NOT a fresh selected price verification. Do not upsize to DLOODA Small merely to avoid the price cap.

The fallback changes 25-inch 7/8 inseam to supplier26.5–27.5 inches, blended size Small-Medium, and92%polyester/8%elastane fabric. Shade requires visual comparison and actual scrunch construction remains unconfirmed. It is a close-substitute candidate only, not an exact match. Parent proposal left unchanged pending coordinator review.

## Priority order coverage

- #1208 Black7/8M: original44935878770739, row3, DLOODA BlackM B0H537LK4N. Coordinator reports selected $11.99 in stock; no fresh verification by this agent.
- #1206 Hot Fudge7/8S: original44935879065651, row22; DLOODA BrownS. Coordinator reports $14.99; this is below the cap but must remain selected and in stock when saved.
- #1206 Night's Purple7/8S: original44935880376371, row62; Walifrey PurpleSmall-Medium B0D97YB36P is draft closest substitute, needs visual/price/stock verification and has longer inseam/no confirmed scrunch.
- #1206 Blackberry Cordial7/8S: original44935882178611, row117, OUTSIDE first100. Existing source B0FQ4V14KT historically $13.99; identity/fit/current price still require verification. Mapping first100 cannot resolve this line.
- #1189 Pink Power7/8L: original44935881916467, row109, OUTSIDE first100. Exact ID independently confirmed; draft note asking to verify ID can now be updated.

## Fit limitations and eligibility gate

DLOODA preserves individual sizes,25-inch inseam and side pockets; its scrunch construction is not established. Original XS/M/L/XL upper waist ranges exceed DLOODA ranges by0.5 inch. Walifrey uses blended sizes and26.5–27.5-inch inseam, not exact25-inch7/8 or28-inchFull Length. Aura Orange→Red is a conspicuous color substitution and requires visual/user acceptance evidence rather than silently treating the color names as equivalent. All other shade differences also need visual comparison.

First100 covers5 of7 previously identified unresolved Scrunch physical lines. Rows109/117 require an actual supported original-product association; a separate Part1/Part2 storefront product is not evidence of existing-order resolution. Completion requires saved monitoring plus visible Send To Auto Order on each original order. Login/browser access is currently unavailable to the coordinator, so drafts are not ready-to-submit orders.


## Scrunch-specific color audit follow-up

Source: local autods_catalog_review.json, ORIGINAL product7988997128243, custom pdp_swatch_hex_map and variant images. These swatches are product-specific. Bootcut Aura Orange=#B4262D must NOT be imported into this product's interpretation.

| Original | Scrunch swatch | Proposed direction | Assessment from metadata only |
|---|---|---|---|
| Black | #000000 | Black | Plausible closest |
| Carbon | #263640 | Deep Grey/Grey | Plausible darkgrey, slight blue cast may differ |
| Hot Fudge | #3E2723 | Brown | Plausible darkbrown; medium/lightbrown may differ |
| Mood Indigo | #42516B | Navy Blue/Blue | Plausible muted navy; brightblue unsuitable |
| Volcanic Ash | #5C5C5A | Deep Grey/Grey | Plausible medium-darkgrey |
| Deep Woodland Green | #334531 | Armygreen/Green | Plausible darkgreen; verify olive/yellow cast |
| Night's Purple | #362446 | Purple | Plausible DARK purple; brightpurple differs |
| Aura Orange | #E8743B | Red | NOT established; orange swatch conflicts with red mapping |
| Evening Red | #8B2330 | Wine Red/Red | WineRed stronger direction; brightRed has significant shade risk |
| June Bug | #254B45 | Green | Dark tealgreen; army/olive would differ |
| Vallarta Blue | #1B7A8E | Blue | Teal-blue; navyblue may be substantial hue/brightness mismatch |

No supplier mapping should be rejected solely from a color name when original image contradicts it. Conversely, this metadata does not prove any supplier image is equivalent. The original Aura Orange image is https://cdn.shopify.com/s/files/1/0670/5181/4963/files/949457757185_50c5f9b3-96e6-48b1-9c1d-2604be9cf39e.png?v=1790655257 . Primary web could not render it; coordinator image inspection is required to resolve whether the orange swatch or a red image represents customer-facing color. AutoDS login was subsequently restored per coordinator; first100 draft still requires reentry/save and live eligibility verification.
