import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
data = d['data']
for k,v in data.items():
    print(k, type(v), json.dumps(v, ensure_ascii=False)[:600])
d2 = json.load(open('shopify_filters/store_snapshot/leggings_detail_raw.json', encoding='utf-8'))
print('DETAIL', type(d2), json.dumps(d2, ensure_ascii=False)[:1500])
