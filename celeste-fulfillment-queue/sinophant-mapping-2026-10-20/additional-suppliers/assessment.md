# Three additional supplier links — 20 October 2026

**Earlier search stage.** The [later Carbon/Evening Red follow-up](../carbon-red-followup/assessment.md) adds four recommended MEJING children for the remaining eight rows. The latest total is 20 provisional backup rows, with fit and monitoring unresolved. The findings below preserve what these original three links established.

**Six pocketed supplier children verified; 12 of 20 primary gaps have provisional backup candidates. No mapping saved.**

The three requested listings were inspected through Amazon's visible product selectors. A separate, explicitly pocketed Walifrey sibling was also inspected after following a visible related-product link. These checks establish which source product/color/size was selected. They do not establish identical fit, shade, quality or construction to the current storefront product.

## Results for the links supplied

| Supplied listing | Observed result | Decision |
|---|---|---|
| [SINOPHANT B0DYMNMWCS](https://www.amazon.com/dp/B0DYMNMWCS) | Fresh 3XL and 4XL selections exposed only Black. Resolved children B0DYMNMWCS and B0DYN2FGL8. | Does not resolve the missing nonblack colors. Pockets were not verified for this separate product family. |
| [Walifrey B0C6Q2LBR9](https://www.amazon.com/dp/B0C6Q2LBR9) | Plus sizes offered Brown, Grey and other colors, but pockets were not established in the selected listing. | Do not assume this is the pocketed product. Use the verified pocketed sibling below as a candidate. |
| [Leafigure B0F5H281D9](https://www.amazon.com/dp/B0F5H281D9) | Title/features explicitly describe pockets. Armygreen selected and refreshed successfully in 3XL Plus and 4XL Plus. | Useful green backup candidate, subject to shade and fit decisions. |

## Verified pocketed children

All six displayed **In Stock** when inspected. Stock and prices can change. Each has a corresponding `*-confirmed.json` capture with agreement among selected size, selected color, child URL and selected swatch ASIN.

| Candidate storefront color | Source | Size | Exact child | Proposed storefront rows |
|---|---|---|---|---:|
| Hot Fudge | Walifrey Brown | 3XL | [B0D9NJW9BW](https://www.amazon.com/dp/B0D9NJW9BW) | 2 |
| Hot Fudge | Walifrey Brown | 4XL | [B0D9NJDCVB](https://www.amazon.com/dp/B0D9NJDCVB) | 2 |
| Volcanic Ash | Walifrey Grey | 3XL | [B0D9NGJG5P](https://www.amazon.com/dp/B0D9NGJG5P) | 2 |
| Volcanic Ash | Walifrey Grey | 4XL | [B0D9NJ214K](https://www.amazon.com/dp/B0D9NJ214K) | 2 |
| Grass Grey Green | Leafigure Armygreen | 3XL Plus | [B0F5H4JTH7](https://www.amazon.com/dp/B0F5H4JTH7) | 2 |
| Grass Grey Green | Leafigure Armygreen | 4XL Plus | [B0F5H6CVWZ](https://www.amazon.com/dp/B0F5H6CVWZ) | 2 |

Each child is provisionally associated with both storefront length labels under the merchant's explicit Full Length rule. The Walifrey rows originate from the [separate pocketed sibling](https://www.amazon.com/dp/B0CR3NFB2W), not the supplied B0C6Q2LBR9 listing.

## What remains unresolved

- **8 rows still have no proposed backup:** Carbon 3XL/4XL and Evening Red 3XL/4XL, each in both storefront lengths.
- **Grey is not two colors.** Source photographs show Walifrey Grey as a neutral medium grey. It is lighter than Volcanic Ash and lacks Carbon's blue-charcoal appearance. It is offered only as a provisional Volcanic Ash candidate; it has not also been assigned to Carbon.
- **Purple is not an accepted Evening Red substitute.** No wine-red pocketed plus child was verified in these inspected choices.
- **Brown and Armygreen remain shade candidates.** They are in similar color families, but source photographs appear darker than the corresponding storefront images. Lighting prevents an exact shade determination.
- **Construction differs.** The supplier photographs show different pocket openings and seam placement from the existing storefront photographs. A matching color name does not establish the same garment.
- **Sizing remains unresolved across the whole 96-row matrix.** The storefront has no 3XL/4XL measurement chart. Matching nominal labels would bypass the known chart conflicts.

## Fit evidence

Both new pocketed suppliers list these body measurements:

| Supplier label | Waist, inches | Hips, inches |
|---|---:|---:|
| 2XL | 34–38 | 44–49 |
| 3XL | 37–42 | 49–54 |
| 4XL | 41–46 | 54–59 |

Walifrey lists a **27–28-inch inseam**. Leafigure lists **26–26.5 inches**. The storefront chart lists 28 inches; primary SINOPHANT lists 26.5–27.5 inches overall and 27–27.5 at the plus sizes. The new suppliers also differ from SINOPHANT's plus waist/hip ranges. These are supplier chart statements, not physical sample measurements or a fit guarantee.

Sources: [Walifrey pocketed chart](Walifrey-pocketed-size-chart.txt), [Leafigure chart](Leafigure-size-chart.txt), [Walifrey pocket features](Walifrey-pocketed-features.txt).

## Capture quality and excluded observations

Amazon's dynamic selection state sometimes mixed a new URL with an old size, or retained old swatch `data-asin` values. Direct links sometimes initially rendered a smaller default size. Final candidates were selected explicitly and checked again after the target URL settled and the page refreshed.

Use only the six source files named in [verified-children.json](verified-children.json) for the proposed backup child IDs. Other files preserve the inspection history and must not be treated as approved mappings.

In particular, **`Leafigure-Brown-3xl-confirmed.json` is misleadingly named: its content says XX-Large Plus. It is excluded.** The Brown 4XL offer and unselected Grey/Purple swatches likewise do not supply approved alternative children. The Walifrey Brown checks gave clean selected-size confirmation, so those are the proposed Brown source instead.

## AutoDS and store status

- Latest read-only [monitoring recheck](monitoring-followup.txt): Amazon US Stock Monitoring **0/OFF**, Price Monitoring **0/OFF**.
- **0 of 96 mappings saved.** No final Connect, order, cart change or storefront update was made.
- The prior monitoring issue is unresolved: a saved 19 October receipt records import enabling monitoring despite defaults being OFF, and the current connection preview has no product-level switches before Connect.
- No support message was sent or scheduled, as instructed.
- The last Shopify before/after comparison remains **20 October 2026, 04:28 EDT / 08:28 UTC**. This supplier-only continuation does not constitute a new Shopify API verification.

## Next sequence

1. Resolve the proposed color exceptions and actual customer-facing size chart. Find suitable Carbon and wine-red plus children, or obtain an explicit decision about changing the offered range; do not silently replace these colors.
2. Establish a connection path that keeps both monitoring settings OFF before saving. Do not use “connect, then turn off” as a workaround. Support outreach remains prohibited.
3. Recheck exact source children, finalize the 96-row plan, save only once the monitoring requirement is met, and verify every saved Buy Variant ID.
4. Repeat the Shopify baseline comparison for price, stock quantity, tracking, policy and variant IDs.

The [interactive review](../index.html#new-backups) and [96-row matrix](../variant-matrix-REVIEW-ONLY.csv) contain these candidates. All are marked **NOT SAVED** and **NOT APPROVED**.
