import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = [e['node'] for e in d['data']['leggings']['edges']]
n = [x for x in nodes if x['handle']=='celeste-everyday-leggings-high-rise-full-length-side-pocket'][0]
for k,v in n.items():
    print(k, '=>', json.dumps(v, ensure_ascii=False)[:1200])
