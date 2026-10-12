"""Build aggregate, source-labelled brief research from read-only account exports."""
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
meta = json.loads((ROOT/'sources/meta-performance-2026-08-22_to_2026-10-12.json').read_text())
shop = json.loads((ROOT/'sources/shopify-performance-2026-08-22_to_2026-10-12.json').read_text())
def action(row, field):
    return next((float(x['value']) for x in row.get(field, []) if x['action_type']=='offsite_conversion.fb_pixel_purchase'), 0)
def normalized(row):
    spend=float(row.get('spend',0)); purchases=action(row,'actions'); revenue=action(row,'action_values')
    return {k:row.get(k,'') for k in ['date_start','date_stop','campaign_id','campaign_name','adset_id','adset_name','ad_id','ad_name']} | {'spend':spend,'impressions':int(row.get('impressions',0)), 'all_clicks':int(row.get('clicks',0)), 'link_clicks':int(row.get('inline_link_clicks',0)), 'website_purchases':purchases,'website_purchase_value':revenue,'cpa':round(spend/purchases,2) if purchases else None,'roas':round(revenue/spend,4) if spend else None}
def money(v): return f'${v:,.2f}'
def clean(v): return str(v).replace('|','/').replace('\n',' ')
total=normalized(meta['total'][0])
campaigns=sorted(map(normalized,meta['campaigns']),key=lambda r:r['spend'],reverse=True)
ads=sorted(map(normalized,meta['ads']),key=lambda r:r['spend'],reverse=True)
for key,rows in [('campaigns',campaigns),('ads',ads),('daily',list(map(normalized,meta['daily'])))]:
    with (ROOT/f'meta-{key}-performance.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
monthly=defaultdict(lambda:defaultdict(float))
for raw in meta['daily']:
    row=normalized(raw)
    for k in ['spend','website_purchases','website_purchase_value','impressions','link_clicks']: monthly[row['date_start'][:7]][k]+=row[k]
lines=['# Celeste historical advertising and store baseline','',
       'Read-only snapshot: August 22–October 12, 2026 inclusive; October 12 is partial. USD. Meta account 1197919442286046; Shopify 5k20rb-1r.myshopify.com. Retrieval timestamps are retained in sources. No campaign or store settings were changed.','',
       '## Measurement boundaries','',
       '- Meta uses America/Chicago; Shopify uses America/New_York. These are native platform calendar windows, offset by one hour, not an order-level attribution reconciliation.',
       '- Meta uses each ad set’s unified attribution setting and impression-time reporting. Queried ad sets include 7-day click only, 7-day click + 1-day view, and 7-day click + 1-day view + 1-day engaged-video view. Historical attribution settings may have changed.',
       '- Purchase counts/value use offsite_conversion.fb_pixel_purchase once per row. Overlapping purchase/omni_purchase actions are not added together. Meta attribution can mature after this snapshot.',
       '- Shopify sales reports are storewide, not Meta-only or BOGO-specific. Sales reversals use Shopify event-date reporting; the order audit below is a created-order cohort and is not the same metric.',
       '- Sessions explicitly exclude bots and The Bronx. This exclusion does not establish that every remaining session or purchase event is a paying customer.',
       '- The planned two-pair $49.95 BOGO with free shipping is not the offer under which all these historical results were earned.','',
       '## Meta baseline','',
       '| Metric | Value |','|---|---|',
       f'| Spend | {money(total["spend"])} |',f'| Website purchases attributed by Meta | {total["website_purchases"]:g} |',
       f'| Attributed website purchase value | {money(total["website_purchase_value"])} |',f'| Purchase ROAS | {total["roas"]:.2f} |',
       f'| Cost per attributed website purchase | {money(total["cpa"])} |',f'| Impressions | {total["impressions"]:,} |',
       f'| All clicks / link clicks | {total["all_clicks"]:,} / {total["link_clicks"]:,} |',
       f'| Link CTR / link CPC / CPM | {total["link_clicks"]/total["impressions"]*100:.2f}% / {money(total["spend"]/total["link_clicks"])} / {money(total["spend"]/total["impressions"]*1000)} |','',
       '## Monthly Meta delivery','', '| Period | Spend | Purchases | Purchase value | ROAS |','|---|---|---|---|---|']
for month,row in sorted(monthly.items()):
    period={'2026-08':'Aug 22–31','2026-09':'Sep 1–30','2026-10':'Oct 1–12, partial final day'}[month]
    lines.append(f'| {period} | {money(row["spend"])} | {row["website_purchases"]:g} | {money(row["website_purchase_value"])} | {row["website_purchase_value"]/row["spend"]:.2f} |')
lines+=['','## Campaign results','','| Campaign | Spend | Purchases | Value | CPA | ROAS |','|---|---|---|---|---|---|']
for r in campaigns: lines.append(f'| {clean(r["campaign_name"])} | {money(r["spend"])} | {r["website_purchases"]:g} | {money(r["website_purchase_value"])} | {money(r["cpa"]) if r["cpa"] else "—"} | {r["roas"]:.2f} |')
lines+=['','## Ten largest-spend ad objects','','These are account names and measured delivery, not a visual inspection or rights approval. Separate ad objects with the same name remain separate. No low-spend ad is declared a winner. All 527 returned ad rows are in meta-ads-performance.csv.','','| Ad ID / name | Spend | Purchases | CPA | ROAS |','|---|---|---|---|---|']
for r in ads[:10]: lines.append(f'| {r["ad_id"]} — {clean(r["ad_name"])} | {money(r["spend"])} | {r["website_purchases"]:g} | {money(r["cpa"]) if r["cpa"] else "—"} | {r["roas"]:.2f} |')
lines+=['','## Shopify baseline','','| Metric | Value |','|---|---|']
for col,val in zip(shop['reports']['sales']['columns'],shop['reports']['sales']['rows'][0]):
    lines.append(f'| {col["name"]} | {int(val) if col["dataType"]=="INTEGER" else money(float(val))} |')
lines+=['| Human sessions excluding The Bronx | 9,937 |','| Sessions adding to cart | 651 (6.55%) |','| Sessions reaching checkout | 284 (2.86%) |','| Sessions completing checkout | 128 (1.29%) |','| Customer metrics in sales report | 167 new; 4 returning; 167 distinct total; 2.40% returning rate |','',
       'Customer categories can overlap over the period; do not add new and returning counts as distinct customers. Shopify AOV is its own defined metric, not total sales divided by orders. Shipping, taxes and other adjustments mean net sales and total sales differ.','',
       'The priority product ID 7990595289139 has 12 orders and $770.30 net sales in this window. It was created September 30. Other UltraSculpt names/IDs are not silently merged into this product. Top-20 product-title results are a partial catalogue ranking, with possible multi-product order overlap.','',
       'Shopify referrer reporting assigns 47 orders / $3,167.96 total sales to Instagram and 50 orders / $3,110.68 to Facebook. These are referral categories, not proof of paid-ad causation or a substitute for Meta attribution.','',
       '## Practical implications','',
       '- Largest-spend ad 120249500843840073, named UGC - Latina Testimonial via Halara, generated 32 purchases on $1,468.74 spend, $2,025.93 value, $45.90 CPA and 1.38 ROAS. Study the testimonial structure using original, approved assets; the name does not establish a license to reuse footage.',
       '- Women aged 35–54 accounted for 78 of 103 attributed purchases. This is historical delivery evidence, not a representative survey or automatic targeting instruction.',
       '- The historical $93.44 account CPA and even the leading high-spend ad’s $45.90 CPA leave little or no room against $49.95 BOGO merchandise revenue before two garments, shipping and fees. Establish actual contribution before setting CPA/ROAS targets.',
       '- The snapshot contains 527 delivered ad rows and 109 queried ad sets. None of those ad sets returned effective_status ACTIVE. This is a snapshot, not proof every historical/deleted object is retrievable, nor a reason to change status.',
       '- Contribution margin, profitability and incremental advertising impact are not established by ROAS. Current supplier listings or incomplete Shopify costs are not substituted for actual landed BOGO cost.','']
audit=ROOT/'sources/shopify-order-audit-summary.json'
if audit.exists():
    a=json.loads(audit.read_text());lines+=['## Order and customer audit','',f'All {a["all_orders"]} orders returned for the created-date window were paginated. {a["test_orders"]} test orders excluded; {a["non_test_orders"]} non-test orders, including {a["positive_receipts_orders"]} with positive customer receipts and {a["zero_receipts_orders"]} with no receipts. Zero-receipt orders may include samples or other free orders; their purpose was not inferred.', '',f'Positive-receipt orders: {money(a["received"])} received, {money(a["refunded"])} refunded, {money(a["net_receipts"])} net receipts as of extraction. Net receipts per positive-receipt order: {money(a["net_receipts_per_positive_receipts_order"])}; this includes shipping/tax and is not Shopify’s AOV. Canceled paid orders are retained in cash totals, not assumed refunded.', '',f'Shopify customer database: {a["customer_database"]["count"]} records ({a["customer_database"]["precision"]}). This is not the number of marketing-consented subscribers. No names, emails, addresses or order IDs are saved in the audit summary.','']
(ROOT/'PERFORMANCE-BASELINE.md').write_text('\n'.join(lines),encoding='utf-8')
assert abs(sum(r['spend'] for r in campaigns)-total['spend'])<.02
assert abs(sum(r['spend'] for r in ads)-total['spend'])<.02
assert abs(sum(r['website_purchases'] for r in ads)-total['website_purchases'])<.01
print('Created performance report and CSVs; campaign/ad spend and ad purchases reconcile to account totals.')
