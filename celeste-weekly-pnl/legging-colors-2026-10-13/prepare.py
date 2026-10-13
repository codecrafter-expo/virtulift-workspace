"""Sanitize the all-orders export and classify legging lines; no customer PII saved."""
import csv, json, re, sys
from pathlib import Path
from collections import Counter

out = Path(__file__).parent
rows = list(csv.DictReader(Path(sys.argv[1]).open(encoding='utf-8-sig', newline='')))
orders = {}
for r in rows:
    if r['Financial Status']:
        orders[r['Name']] = r
lines = []
for r in rows:
    o = orders[r['Name']]
    name = r['Lineitem name']
    # Historical aliases verified against Shopify's current product-title sales report.
    is_legging = bool(re.search(r'\bleggings?\b|UltraSculpt™ (?:Scrunch Capri|Bootcut|Pedal Pusher) - ', name, re.I))
    test = ('test-order' in o['Tags'].lower() or any(re.search(r'mory keita|test buyer|sandbox', o[k], re.I) for k in ['Billing Name','Shipping Name']) or 'bogus' in o['Payment Method'].lower())
    color = name.rsplit(' - ',1)[-1].split(' / ')[0].strip() if is_legging else ''
    assert not is_legging or (' - ' in name and ' / ' in name), name
    reason = 'test_or_owner' if test else 'cancelled' if o['Cancelled at'] else 'not_legging' if not is_legging else 'included'
    sample = bool(re.search(r'creator-sample|sample-request|trybe', o['Tags'], re.I))
    lines.append(dict(order=r['Name'], created_at=o['Created at'], item=name, color=color, quantity=int(r['Lineitem quantity']), legging=is_legging, status=o['Financial Status'], reason=reason, creator_sample=sample, order_total=float(o['Total'] or 0)))
(out/'sanitized_lines.json').write_text(json.dumps(lines,indent=2,ensure_ascii=False),encoding='utf-8')
counts = Counter()
for r in lines:
    if r['reason']=='included': counts[r['color']] += r['quantity']
summary = dict(order_count=len(orders),line_count=len(lines),first_order=min(o['Created at'] for o in orders.values()),last_order=max(o['Created at'] for o in orders.values()),included_units=sum(counts.values()),included_orders=len({r['order'] for r in lines if r['reason']=='included'}),ranked=counts.most_common(),excluded_legging_units=dict(Counter({reason:sum(r['quantity'] for r in lines if r['legging'] and r['reason']==reason) for reason in ['test_or_owner','cancelled']})),sample_units=sum(r['quantity'] for r in lines if r['reason']=='included' and r['creator_sample']))
(out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
print('Test/owner orders:', sorted({r['order'] for r in lines if r['reason']=='test_or_owner'}))
print('Cancelled legging orders:', sorted({r['order'] for r in lines if r['legging'] and r['reason']=='cancelled'}))
