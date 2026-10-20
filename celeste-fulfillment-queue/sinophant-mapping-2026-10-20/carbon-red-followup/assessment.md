# Carbon and Evening Red: closest-color follow-up

Inspected 20 October 2026. Four recommended children checked at approximately **06:53–07:00 EDT**. No supplier mapping, Shopify mutation, purchase, CSV import or support message was submitted.

## Recommended closest candidates

| Store color | Supplier color | Store size candidate | Selected supplier size | Exact child | Stock when inspected |
|---|---|---|---|---|---|
| Carbon | MEJING Navy Blue | 3XL | 3X-Large Plus | [B0H9V88S54](https://www.amazon.com/dp/B0H9V88S54) | In Stock |
| Carbon | MEJING Navy Blue | 4XL | 4X-Large Plus | [B0H9TZW89N](https://www.amazon.com/dp/B0H9TZW89N) | Only 2 left |
| Evening Red | MEJING Deep Burgundy | 3XL | 3X-Large Plus | [B0H9RSW4NR](https://www.amazon.com/dp/B0H9RSW4NR) | In Stock |
| Evening Red | MEJING Deep Burgundy | 4XL | 4X-Large Plus | [B0H9SDDZLC](https://www.amazon.com/dp/B0H9SDDZLC) | In Stock |

All four belong to the **27-inch full-length, two-side-pocket** product. Refreshed pages confirmed the selected color, size, child URL and availability. The initially found 25-inch listing was not used. Observed colored-option price was **$16.99 per pair**, before any delivery or tax; this is not a future price commitment.

The merchant authorized the closest reasonable colors, so the photo-based recommendation is made now rather than waiting for exact shade equivalence. Navy Blue has the dark blue undertone seen in Carbon and is closer than the inspected neutral greys; it appears somewhat darker/bluer. Deep Burgundy is in Evening Red's wine family, appearing darker/plummier. These are judgments from unaltered source photos, not physical color measurements.

The supplier garment has different seams, pockets and material. The photographs do not establish an identical garment. Customer happiness cannot be guaranteed from a listing photo.

## What the alternatives established

- Walifrey Grey was too light and neutral for Carbon.
- MEJING Deep Grey also lacks Carbon's blue undertone. Selected 3XL [B0H9VC6FKS](https://www.amazon.com/dp/B0H9VC6FKS) and 4XL [B0H9VPP7L9](https://www.amazon.com/dp/B0H9VPP7L9) were checked; both are comparison-only, excluded from the recommended mapping. Deep Grey could be considered separately for Volcanic Ash.
- SINOPHANT's earlier bright Red and Plum Purple were poorer Evening Red comparisons; its named Navy was a different, strongly blue shade. A color name alone is not equivalence across brands.
- The stale first Burgundy capture (`mejing-deep-burgundy-3xl-selected.json`) is explicitly excluded. It had conflicting dynamic selector labels. The refreshed `confirmed` capture is the evidence used.

## Fit and construction

| Supplier / size | Waist in | Hip in | Inseam in |
|---|---:|---:|---:|
| MEJING 3XL, US 24–26 | 40.5–46.5 | 49.5–56 | 27 |
| MEJING 4XL, US 28–30 | 43.5–49 | 52–59 | 27 |
| SINOPHANT 3XL | 38–42 | 46–54 | 27–27.5 |
| SINOPHANT 4XL | 42–46 | 55–60 | 27–27.5 |

MEJING material: 75% polyamide / 25% spandex. Its listing explicitly describes two deep side pockets. The original SINOPHANT material is different. Same size labels do not establish the same fit.

The storefront chart provides no 3XL/4XL body measurements. MEJING's waist range is larger at the same label, while its 4XL hip range is lower than SINOPHANT's. These rows are therefore **nominal size candidates, with fit unresolved**. The user's rule mapping both storefront lengths to full length is retained.

## Customer evidence and contradictions

The listing displayed **4.5/5 from 24 global ratings** across variants; eight US reviews were visible. This was a targeted review check, not a complete review scrape. [Saved visible-review evidence](mejing-reviews-visible.txt).

| Evidence | What it supports | What it cannot establish |
|---|---|---|
| Verified purchaser, Navy Blue / 27-inch / 3XL, 4 stars | Described fair quality for price and relatively good construction | Exact Carbon match, 4XL fit, or consistency across buyers |
| Vine reviewer, Deep Burgundy / 27-inch / L, 5 stars | Liked rich color, softness and pockets | Paid-purchase experience or plus-size fit; reviewer also warned of tight sizing and sheerness when overstretched |
| Verified purchaser, Green / 27-inch / XL, 5 stars | Positive construction impression | Said regular size felt a little tight |
| Verified purchaser, Black / 27-inch / 3XL, 4 stars | An actual 3XL purchase | Buyer normally wore 2XL and sized up, then reported bagginess; not proof the usual 3XL runs large |
| Other visible reviews, mixed colors and sizes | Repeated favorable softness/pocket comments | Not controlled testing, no observed 4XL fit review |

This supports a plausible color/feature shortlist. It does not prove satisfaction with substituting another brand or solve the body-measurement mismatch.

## Coverage and remaining work

- Four new recommended children serve **8 rows**: two colors × two sizes × two storefront lengths.
- Earlier six pocketed children serve **12 rows** for the other nonblack colors.
- **76 primary candidates + 20 backup candidates = 96 nominal rows accounted for.**
- **0 saved mappings.** All 20 primary gaps still exist in SINOPHANT; candidate backups are not completed fulfillment mappings.
- The smaller-size SINOPHANT chart conflicts previously identified for M/L/XL/2XL remain. Adding a backup does not solve those.
- Before use: resolve the customer-facing body-measurement mapping, recheck exact children/stock/seller/price, and align product expectations with the selected garment.
- AutoDS must have a verified path that preserves both monitoring settings OFF before and during connection. [Investigation](monitoring-investigation.md). This requirement is currently unresolved.
- Support contact remains prohibited. No live product will be used to test “Connect, then disable.”

The [interactive report](../index.html#carbon-red), [96-row review CSV](../variant-matrix-REVIEW-ONLY.csv) and [four-child catalog](recommended-children.json) contain the current recommendation. The last Shopify comparison is still **04:28 EDT / 08:28 UTC**, before this supplier-only follow-up; it is not a new verification of live Shopify state.
