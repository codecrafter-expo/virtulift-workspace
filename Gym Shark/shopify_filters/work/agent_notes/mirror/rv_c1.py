import json,sys
sys.stdout.reconfigure(encoding='utf-8')
c=json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))
p=json.load(open('shopify_filters/work/proposed_values_corrected.json',encoding='utf-8'))
print(type(c), len(c) if not isinstance(c,dict) else list(c.keys())[:10])
print(type(p), len(p) if not isinstance(p,dict) else list(p.keys())[:10])
c0 = c[0] if isinstance(c,list) else None
print(json.dumps(c0,ensure_ascii=False,indent=1)[:5000])
