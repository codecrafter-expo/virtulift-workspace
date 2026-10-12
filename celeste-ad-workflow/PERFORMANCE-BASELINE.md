# Celeste historical advertising and store baseline

Read-only snapshot: August 22–October 12, 2026 inclusive; October 12 is partial. USD. Meta account 1197919442286046; Shopify 5k20rb-1r.myshopify.com. Retrieval timestamps are retained in sources. No campaign or store settings were changed.

## Measurement boundaries

- Meta uses America/Chicago; Shopify uses America/New_York. These are native platform calendar windows, offset by one hour, not an order-level attribution reconciliation.
- Meta uses each ad set’s unified attribution setting and impression-time reporting. Queried ad sets include 7-day click only, 7-day click + 1-day view, and 7-day click + 1-day view + 1-day engaged-video view. Historical attribution settings may have changed.
- Purchase counts/value use offsite_conversion.fb_pixel_purchase once per row. Overlapping purchase/omni_purchase actions are not added together. Meta attribution can mature after this snapshot.
- Shopify sales reports are storewide, not Meta-only or BOGO-specific. Sales reversals use Shopify event-date reporting; the order audit below is a created-order cohort and is not the same metric.
- Sessions explicitly exclude bots and The Bronx. This exclusion does not establish that every remaining session or purchase event is a paying customer.
- The planned two-pair $49.95 BOGO with free shipping is not the offer under which all these historical results were earned.

## Meta baseline

| Metric | Value |
|---|---|
| Spend | $9,623.86 |
| Website purchases attributed by Meta | 103 |
| Attributed website purchase value | $6,671.95 |
| Purchase ROAS | 0.69 |
| Cost per attributed website purchase | $93.44 |
| Impressions | 154,491 |
| All clicks / link clicks | 6,239 / 5,029 |
| Link CTR / link CPC / CPM | 3.26% / $1.91 / $62.29 |

## Monthly Meta delivery

| Period | Spend | Purchases | Purchase value | ROAS |
|---|---|---|---|---|
| Aug 22–31 | $918.66 | 20 | $1,025.23 | 1.12 |
| Sep 1–30 | $5,361.88 | 64 | $4,429.14 | 0.83 |
| Oct 1–12, partial final day | $3,343.32 | 19 | $1,217.58 | 0.36 |

## Campaign results

| Campaign | Spend | Purchases | Value | CPA | ROAS |
|---|---|---|---|---|---|
| Creative Testing - Bronny Method | $5,872.86 | 61 | $4,061.02 | $96.28 | 0.69 |
| Interest Testing - Chase Method | $1,823.84 | 27 | $1,583.38 | $67.55 | 0.87 |
| Landing Page Testing / Broad Winning CTR | $1,050.82 | 12 | $813.81 | $87.57 | 0.77 |
| Interest Test | $676.29 | 3 | $213.74 | $225.43 | 0.32 |
| Gym Creative Testing - Bronny | $160.77 | 0 | $0.00 | — | 0.00 |
| Creative Testing (Img) / 5 Interest (Lulu/Legging/Spanx/Tights/Yoga | $39.28 | 0 | $0.00 | — | 0.00 |

## Ten largest-spend ad objects

These are account names and measured delivery, not a visual inspection or rights approval. Separate ad objects with the same name remain separate. No low-spend ad is declared a winner. All 527 returned ad rows are in meta-ads-performance.csv.

| Ad ID / name | Spend | Purchases | CPA | ROAS |
|---|---|---|---|---|
| 120249500843840073 — UGC - Latina Testimonial via Halara | $1,468.74 | 32 | $45.90 | 1.38 |
| 120249810851500073 — UGC - Latina Testimonial via Halara | $489.45 | 9 | $54.38 | 1.18 |
| 120249438556660073 — UGC - Latina Testimonial via Halara | $331.69 | 9 | $36.85 | 1.49 |
| 120249964620570073 — WK3-CA-06 / 7601616411261275447 | $314.00 | 1 | $314.00 | 0.25 |
| 120249964620620073 — WK3-CA-04 / 7571680182533229837 | $241.60 | 0 | — | 0.00 |
| 120249964620800073 — WK3-CA-11 / 7593907960024272158 | $240.84 | 2 | $120.42 | 0.59 |
| 120249964620720073 — WK3-CA-02 / 7542540834751794462 | $221.62 | 3 | $73.87 | 1.14 |
| 120249964003950073 — UGC - Latina Testimonial via Halara | $202.36 | 2 | $101.18 | 0.79 |
| 120249729334900073 — UGC - ASMR Sound Test Angle | $194.49 | 2 | $97.25 | 1.01 |
| 120249964620710073 — WK3-CA-12 / 7631245770020195597 | $193.04 | 2 | $96.52 | 0.63 |

## Shopify baseline

| Metric | Value |
|---|---|
| orders | 171 |
| gross_sales | $10,186.78 |
| discounts | $-2,758.58 |
| sales_reversals | $-238.59 |
| net_sales | $7,189.61 |
| shipping_charges | $629.85 |
| taxes | $29.57 |
| total_sales | $7,853.53 |
| average_order_value | $43.44 |
| Human sessions excluding The Bronx | 9,937 |
| Sessions adding to cart | 651 (6.55%) |
| Sessions reaching checkout | 284 (2.86%) |
| Sessions completing checkout | 128 (1.29%) |
| Customer metrics in sales report | 167 new; 4 returning; 167 distinct total; 2.40% returning rate |

Customer categories can overlap over the period; do not add new and returning counts as distinct customers. Shopify AOV is its own defined metric, not total sales divided by orders. Shipping, taxes and other adjustments mean net sales and total sales differ.

The priority product ID 7990595289139 has 12 orders and $770.30 net sales in this window. It was created September 30. Other UltraSculpt names/IDs are not silently merged into this product. Top-20 product-title results are a partial catalogue ranking, with possible multi-product order overlap.

Shopify referrer reporting assigns 47 orders / $3,167.96 total sales to Instagram and 50 orders / $3,110.68 to Facebook. These are referral categories, not proof of paid-ad causation or a substitute for Meta attribution.

## Practical implications

- Largest-spend ad 120249500843840073, named UGC - Latina Testimonial via Halara, generated 32 purchases on $1,468.74 spend, $2,025.93 value, $45.90 CPA and 1.38 ROAS. Study the testimonial structure using original, approved assets; the name does not establish a license to reuse footage.
- Women aged 35–54 accounted for 78 of 103 attributed purchases. This is historical delivery evidence, not a representative survey or automatic targeting instruction.
- The historical $93.44 account CPA and even the leading high-spend ad’s $45.90 CPA leave little or no room against $49.95 BOGO merchandise revenue before two garments, shipping and fees. Establish actual contribution before setting CPA/ROAS targets.
- The snapshot contains 527 delivered ad rows and 109 queried ad sets. None of those ad sets returned effective_status ACTIVE. This is a snapshot, not proof every historical/deleted object is retrievable, nor a reason to change status.
- Contribution margin, profitability and incremental advertising impact are not established by ROAS. Current supplier listings or incomplete Shopify costs are not substituted for actual landed BOGO cost.

## Order and customer audit

All 171 orders returned for the created-date window were paginated. 0 test orders excluded; 171 non-test orders, including 142 with positive customer receipts and 29 with no receipts. Zero-receipt orders may include samples or other free orders; their purpose was not inferred.

Positive-receipt orders: $8,109.90 received, $218.93 refunded, $7,890.97 net receipts as of extraction. Net receipts per positive-receipt order: $55.57; this includes shipping/tax and is not Shopify’s AOV. Canceled paid orders are retained in cash totals, not assumed refunded.

Shopify customer database: 673 records (EXACT). This is not the number of marketing-consented subscribers. No names, emails, addresses or order IDs are saved in the audit summary.
