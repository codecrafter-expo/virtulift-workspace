# All-time legging color ranking — October 13, 2026

Reviewed Shopify's complete **All orders** CSV: 209 orders, #1001–#1209, 375 item rows. Shop created November 2, 2025; first order December 5, 2025; latest order October 12, 2026. Export generated October 13, 2026. Timezone: America/New_York.

The report contains **252 legging units across 164 non-cancelled, non-test/owner orders**. Black leads with 165 units (65.5%). Counts include 54 creator-sample units and free promotional/bundle units. Refunds on non-cancelled orders are not subtracted; this measures quantities ordered, not net sales or revenue. Distinct shades are preserved. A bar chart is used because colors are categories.

| Color | Units |
|---|---:|
| Black | 165 |
| Carbon | 13 |
| Hot Fudge | 10 |
| Mood Indigo | 8 |
| Volcanic Ash | 8 |
| Aura Orange | 5 |
| Deep Woodland Green | 5 |

## Coverage and classification

- The connector lacks `read_all_orders` and directly exposes only 172 recent orders. It was not used as evidence of full-history coverage.
- ShopifyQL sales reports reached all 209 orders but omitted product/variant labels for 32 units from the first 21 orders. The complete Admin export resolves these original item names and colors.
- Include every item named legging/leggings, plus verified historical aliases `UltraSculpt™ Scrunch Capri`, `UltraSculpt™ Bootcut`, and `UltraSculpt™ Pedal Pusher`. Their classification is confirmed by the corresponding order/variant rows in the ShopifyQL report. Exclude shorts, bras, tops, dresses, loose pants, shipping protection, and non-legging shapewear.
- Sum `Lineitem quantity`. Do not deduplicate identical order-item rows: free bundle items can appear separately.
- Exclude 19 legging units in identified tests/owner orders and 18 legging units in cancelled orders. Test/owner evidence: `test-order` tag, owner/test/sandbox billing or shipping name, or bogus gateway. Order #1209 is the owner's $0 order.
- Keep creator samples because the request covers all legging orders. `colors.csv` separately shows creator-sample units and quantities excluding those samples. Excluding known samples does not independently establish that every remaining item was paid at full price.
- The all-history export has 289 legging units before those exclusions. The 262 units with identified legging labels in ShopifyQL plus 27 recovered early TikTok legging units reconcile to that total.

## Files and reproduction

`top-7-legging-colors.png` and `.svg` contain the chart; `colors.csv` contains all 25 colors, order counts, and sample splits. `sanitized_lines.json` retains only non-PII audit fields. `analytics_order_variants.json` is the historical reconciliation source. `summary.json` records coverage and totals.

Run `python prepare.py <all-orders-export.csv>` then `python render.py` from any directory. The raw export remains locally in Downloads and is not committed. No emails, customer names, addresses, phone numbers, or download-access links are retained in the report files.

The chart is a historical snapshot, not an inventory forecast.
