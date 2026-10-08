import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = {e['node']['handle']: e['node'] for e in d['data']['leggings']['edges']}
n = nodes['lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings']
for e in n['metafields']['edges']:
    m=e['node']
    if m['key'] in ('pdp_key_attributes','pdp_fabric_feature','fit_features','designed_for_list','feature_tags','size_guide'):
        print(m['namespace'], m['key'], m['value'][:2000])
print(open('shopify_filters/store_snapshot/category_metaobjects.json', encoding='utf-8').read()[:3400])
# search all raw for metaobject ids
s = open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8').read()
for gid in ['162336768051','162336800819','162336931891','162336964659']:
    print(gid, s.count(gid))
s2 = open('shopify_filters/store_snapshot/leggings_detail_raw.json', encoding='utf-8').read()
import re
i = s2.find('162336768051')
print(s2[i-500:i+1500] if i>=0 else 'not in detail')
