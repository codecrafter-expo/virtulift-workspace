import json, sys, re, html
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = {e['node']['handle']: e['node'] for e in d['data']['leggings']['edges']}
pv = json.load(open('shopify_filters/work/proposed_values_corrected.json', encoding='utf-8'))['products']
skip_ns = {'judgeme','air_reviews_product','mm-google-shopping','reviews','spr','seo','global','shopify--discovery--product_recommendation','bundles','app--','loox'}
def strip(v):
    v = re.sub(r'<[^>]+>', ' ', v)
    v = html.unescape(v)
    return re.sub(r'\s+', ' ', v).strip()
i=0
for p in pv:
    if not p.get('include_in_leggings_filters'): continue
    i+=1
    n = nodes.get(p['handle'])
    print(f"\n######## {i}. {p['title']} | {p['handle']}")
    if not n: print('  NO RAW'); continue
    for e in n['metafields']['edges']:
        m = e['node']
        if m['namespace'] in skip_ns or m['namespace'].startswith('app--') : continue
        val = m['value']
        if 'shopify.com' in val and len(strip(val))<5: continue
        s = strip(val)
        if s.startswith('gid://') : continue
        print(f"  {m['namespace']}.{m['key']}: {s[:700]}")
    for k in ['descriptionHtml','description']:
        if k in n: print('  DESC:', strip(n[k])[:1200])
