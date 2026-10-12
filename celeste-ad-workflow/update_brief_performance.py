"""Apply the October 12 account research to the existing brief, preserving open decisions."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=ROOT/'CELESTE-BRIEF.md'
text=p.read_text(encoding='utf-8')
replacements={
'Main problem and prior attempts':'Generating strong ads that return strong ROAS — user-provided. Verified prior attempts: six Meta campaigns covering creative, interest, landing-page and gym testing; 527 delivered ad rows in the requested window. See PERFORMANCE-BASELINE.md.',
'Current page price':'Shopify Admin checked Oct 12: priority product active, 270 variants (tool returned first 50), displayed variants $49.95 each, existing B2G1 promo tag. Planned PDF offer: two pairs for $49.95 shipped free. Storefront/checkout BOGO behavior remains unverified.',
'Delivery timing':'Published shipping policy: processing 1–3 business days, up to 5 during high demand; economy transit 5–8 business days, standard 3–5. TO CONFIRM which service/promise applies to free BOGO shipping and whether supplier delivery supports it.',
'Average order value':'Shopify-reported historical AOV: $43.44 for Aug 22–Oct 12. Separate order audit: $55.57 net customer receipts per order with positive receipts, including shipping/tax; 142 such orders, excluding 29 zero-receipt orders. These are different definitions, not BOGO forecasts.',
'Returns / guarantees':'Live Shopify policy: 30 days after receipt, unworn/unused with tags and original packaging; accepted returns receive a label, but cost is not explicit. Policy also excludes sale items. PDF proposes free 30-day returns. TO CONFIRM BOGO eligibility despite sale exclusion, who pays return postage, partial-bundle refund rules and fit guarantee.',
'Current customers':'Verified historical signals: 78 of 103 Meta-attributed website purchases came from women aged 35–54; delivery-biased evidence, not a representative customer survey. Shopify reports 167 distinct customers in the period and 2.40% returning rate; free orders can affect customer counts. Customer motivations remain review-derived hypotheses.',
'Offer alignment':'Admin still labels the product B2G1; shipping policy still describes $75 free-shipping threshold. User-confirmed BOGO has free shipping without that threshold. Destination, shipping rules and policy copy must align before launch; no live changes made.',
'Customer database':'Shopify: 673 customer records (exact count, Oct 12). This is not a marketing-consented subscriber count. TO CONFIRM email/SMS platform and whether opted-in audience work is desired; no personal customer records included.',
'Campaign / platform / offer':'Meta / Facebook and Instagram; six campaigns in PERFORMANCE-BASELINE.md. Historical destinations and offers vary; these are not results for the planned $49.95 BOGO.',
'Dates / market / objective':'Aug 22–Oct 12, 2026 inclusive; Oct 12 partial. Meta account timezone America/Chicago, Shopify America/New_York. Brief market US; desired result website Purchase. Historical audience breakdown retained in source export.',
'Destination and definition of a result':'New destination: user-supplied UltraSculpt page. Historical Meta result: offsite_conversion.fb_pixel_purchase; overlapping purchase action types are not added. Shopify results are storewide and use different definitions.',
'Spend and currency':'Meta: $9,623.86 USD in the requested period.',
'Impressions / clicks and click type':'Meta: 154,491 impressions; 6,239 all clicks; 5,029 link clicks; link CTR 3.26%; link CPC $1.91; CPM $62.29.',
'Purchases / purchase revenue / refunds':'Meta: 103 attributed website purchases, $6,671.95 purchase value, 0.69 ROAS, $93.44 CPA. Shopify: $7,189.61 net sales, $7,853.53 total sales, -$238.59 sales reversals. Separate created-order audit: 142 positive-receipt orders, $8,109.90 received, $218.93 refunded, $7,890.97 net receipts. Not an order-level Meta reconciliation or profit calculation.',
'Leads / qualified leads / counting rules':'Not the success metric for this purchase brief. Do not mix lead events into purchase results.',
'Attribution window / data source':'Live read-only Meta Graph API, unified ad-set attribution, impression-time reporting; current queried settings vary between 7-day click, plus optional 1-day view / engaged-video view. ShopifyQL and fully paginated Admin order audit. Native timezone/date and metric differences documented in PERFORMANCE-BASELINE.md.',
'Existing ads / report links':'PERFORMANCE-BASELINE.md plus meta-campaigns-performance.csv, meta-ads-performance.csv and meta-daily-performance.csv. Largest-spend ad 120249500843840073: 32 purchases, $45.90 CPA, 1.38 ROAS. Account names are research references; footage was not visually reviewed or licensed by this data pull.',
'Meta ad account':'Existing connection verified read-only: account 1197919442286046, USD, America/Chicago. API account_status 1; none of the 109 queried ad sets returned effective_status ACTIVE at extraction. No status changes made.',
'Destination ready':'Not yet verified for new offer. Confirmed plan: two pairs for $49.95 shipped free, mixed sizes/colors, no additional discounts. Current B2G1 tag, shipping threshold policy, sale-return exclusion and actual BOGO checkout need alignment/verification before launch.',
'Current authorization':'Installation, document study, review research, brief preparation, and read-only Meta/Shopify account research. No store publishing, campaign launch or paid media generation performed.'
}
for key,value in replacements.items():
    prefix='| '+key+' |'
    matches=[line for line in text.splitlines() if line.startswith(prefix)]
    assert len(matches)==1, (key,len(matches))
    text=text.replace(matches[0],prefix+' '+value+' |')
text=text.replace('Complete one row-set per comparable campaign, or write Unknown. No historical performance was imported into this brief.','Historical performance imported from live Meta and Shopify on October 12. Campaign comparisons, source definitions and caveats are in PERFORMANCE-BASELINE.md; remaining decisions are in REMAINING-INPUTS.md.')
text=text.replace('your answers and UltraSculpt-PDP-simple-BOGO.pdf.','your answers, UltraSculpt-PDP-simple-BOGO.pdf and read-only Meta/Shopify research. **Verified** account results refer to the dated snapshot, not forecasts.')
p.write_text(text,encoding='utf-8')
state=json.loads((ROOT/'setup-state.json').read_text())
state['revision']=4
state['scope']+='; read-only Meta and Shopify performance research Aug 22–Oct 12, 2026'
state['performance_research']={'status':'complete for requested baseline','artifact':'PERFORMANCE-BASELINE.md','meta_account_id':'1197919442286046','window':{'since':'2026-08-22','until':'2026-10-12'},'last_day_partial':True,'shopify_orders_paginated':171,'personal_customer_data_saved':False,'reconciliation':'native platform windows; not order-level attribution or profitability'}
state['next_step']='Mory completes REMAINING-INPUTS.md or TO CONFIRM fields in CELESTE-BRIEF; no launch/production implied'
(ROOT/'setup-state.json').write_text(json.dumps(state,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
readme=ROOT/'README.md';r=readme.read_text(encoding='utf-8')
addition='\n- `PERFORMANCE-BASELINE.md`: live Meta and Shopify historical baseline, Aug 22–Oct 12, 2026.\n- `REMAINING-INPUTS.md`: decisions and missing business facts for Mory to fill in.\n- `meta-*-performance.csv`: campaign, ad and daily Meta results; exact aggregate source receipts under `sources/`.\n'
if '`PERFORMANCE-BASELINE.md`' not in r:r=r.replace('- `WORKFLOW.md`:',addition+'\n- `WORKFLOW.md`:')
readme.write_text(r,encoding='utf-8')
print('Brief, README and state updated.')
