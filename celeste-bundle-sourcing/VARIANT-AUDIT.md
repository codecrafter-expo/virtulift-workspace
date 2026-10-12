# Size and color price audit - both offers

Checked 12 October 2026. **Eight products fail the $10 item-price cap. Seven have no displayed single-garment quote over $10, but remain unapproved. No product is fully qualified for either Buy 3 Get 2 Free or Buy 2 Get 1 Free.**

The displayed-price screen covers all 15 shortlisted products: **74 size pages and 808 size/color cells**, including 11 multipack cells excluded from single-garment comparisons. This leaves **797 single-garment cells**. Every listed size page was inspected with all its displayed color quotes. This is not 797 individually selected and verified purchase offers.

## Shared qualification rule

A single quote above $10 rejects the product family for both promotions; a cheap starting price or average cannot qualify it. Missing or unavailable quotes remain on hold. Multipack unit averages, optional coupons and subscriptions do not establish a qualifying single-garment offer.

The same product exclusions apply to both offers. All five garments in B3G2 and all three in B2G1 incur cost, including free items. Delivery to ZIP 10461 is unquoted across the full matrix, so no delivered-cost pass is claimed. All remaining exact child offers, stock and delivery must be confirmed before approval.

## Results for both promotions

Ranges include displayed offer minimums where labeled in the detailed matrix. Missing quotes are counted separately. Counts exclude multipacks. A no-spike screen is not approval.

| ID / product | Sizes screened | Single-garment cells | Quoted range | Above $10 | No quote | Both offers |
|---|---:|---:|---:|---:|---:|---|
| B1 - Amazon Essentials racerback bra | 6 | 30 | $4.33-$21.00 | 22 | 3 | Reject |
| B2 - Buauty bra | 5 | 100 | $9.99-$16.99 | 85 | 9 | Reject |
| B3 - Amazon Essentials strappy bra | 6 | 30 | $3.99-$21.00 | 20 | 2 | Reject |
| S1 - DLOODA shorts | 5 | 15 | $5.99-$7.21 | 0 | 6 | Hold |
| S2 - OVESPORT shorts | 4 | 64 | $6.99-$9.99 | 0 | 0 | Hold |
| S3 - CAMPSNAIL shorts | 6 | 138 | $6.99-$14.99 | 70 | 64 | Reject |
| L1 - Amazon Essentials leggings | 6 | 30 | $2.47-$25.00 | 15 | 12 | Reject |
| L2 - Walifrey leggings | 5 | 65 | $7.99-$9.99 | 0 | 23 | Hold |
| L3 - Leafigure leggings | 3 | 54 | $5.39-$8.99 | 0 | 7 | Hold |
| T1 - Moefanso tank | 3 | 21 | $6.99-$6.99 | 0 | 0 | Hold |
| T2 - QILORA tank | 4 | 28 | $6.49-$9.99 | 0 | 2 | Hold |
| T3 - PINSPARK tank | 6 | 156 | $9.98-$14.99 | 140 | 4 | Reject |
| J1 - Amazon Essentials jacket | 6 | 24 | $8.64-$19.00 | 21 | 2 | Reject |
| J2 - Hanes jacket | 6 | 24 | $6.56-$20.50 | 23 | 0 | Reject |
| J3 - Loovoo jacket | 3 | 18 | $9.99-$9.99 | 0 | 9 | Hold |

## Size, stock and style gaps

- **B1 - Amazon Essentials racerback bra:** Black L/XL/XXL selected at $21. S/M Black unavailable.
- **B2 - Buauty bra:** Black S/M $14.99; Neon Green XL $16.99. No XS.
- **B3 - Amazon Essentials strappy bra:** Black M/L $18.90. Black Small unavailable.
- **S1 - DLOODA shorts:** XS Black has no quote; page offer can switch color. Small page price also differs from Black swatch; exact offer unresolved.
- **S2 - OVESPORT shorts:** Abseablue Large $9.99; other displayed quotes $6.99. No XS.
- **S3 - CAMPSNAIL shorts:** 5-inch style only; Black XS $11.99, XXL $12.99, 3XL/4XL $13.99. Other lengths not approved.
- **L1 - Amazon Essentials leggings:** Full-length pocket target. Black XS $25 is conclusive; Small previously auto-switched to capri, so that row remains style-ambiguous.
- **L2 - Walifrey leggings:** Full-length only; grouped sizes, no XS. 3XL/4XL only Black/Grey quoted. Capri not approved.
- **L3 - Leafigure leggings:** Full-length only; grouped sizes, no XS. Brown/Navy lack quotes; other styles not approved.
- **T1 - Moefanso tank:** All displayed quotes $6.99. Only S/M/L offered; no XS or XL.
- **T2 - QILORA tank:** Small Blue/Light Pink lack quotes. No XS.
- **T3 - PINSPARK tank:** Black $9.98 and White $9.99; other quoted colors exceed $10. No XS.
- **J1 - Amazon Essentials jacket:** XS Dove $8.64, but Pink/Slate $17.10; S-XL quotes $19.
- **J2 - Hanes jacket:** XS Indigo $6.56, but other XS colors $20.50; every larger-size quote exceeds $10.
- **J3 - Loovoo jacket:** Only XS/S/M offered; no L/XL. Nine size/color cells lack quotes.

None of the seven products without a quoted spike establishes a complete, available XS-XL range in every color. The existing shortlist therefore does not supply a fully approved five-category set under this rule. The three bras all fail the family-wide cap.

## Evidence and interpretation

- [Detailed size/color CSV](variant-price-matrix.csv): all 808 cells, quote type, source size-page URL and identical eligibility flags for both offers.
- [Captured matrix JSON](variant-matrix-2026-10-12.json): original compact observations. For each product, `colors` defines quote order; each `rows` entry is `[size, page ASIN, selected-page price, selected-page stock, color quotes]`.
- [Qualification manifest](variant-price-screening.json): product decisions consumed by the economics calculator.
- [Original candidates](candidates.csv): initial selected prices retained as history; added audit columns supersede any implied approval.

A numeric color quote is the price displayed on that size page. `from` means an offer-panel minimum, not a selected checkout price. Null means unavailable or unquoted. The page price and stock apply only to the selected page offer; they must not be copied to every color. The source URL identifies the size-screen page, not every individual color child ASIN.

Amazon variant controls sometimes changed color or style when a combination was unavailable. Those observations remain unqualified; no substituted color or style is accepted as a pass. The 5-inch CAMPSNAIL and full-length legging styles define this screen; other lengths/styles are unapproved.

These are dated observations, not a guarantee against later price changes. Recheck exact size, color, style, seller, single-garment price, stock and delivered cost before every fulfillment. No purchases, cart edits or live offer changes were made.

## Effect on the offer models

Both offer reports and the calculator identify their economics as planning scenarios. No SKU is approved in the shared manifest, and no hypothetical $10 cost assumption is presented as a verified sourcing result.
