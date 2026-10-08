import json, sys
sys.stdout.reconfigure(encoding='utf-8')
prods = json.load(open('shopify_filters/work/celeste_leggings_products.json', encoding='utf-8'))
pv = json.load(open('shopify_filters/work/proposed_values_corrected.json', encoding='utf-8'))
print(type(pv), pv.keys() if isinstance(pv, dict) else len(pv))
pl = pv['products']
print(len(prods), len(pl))
inc = [p for p in pl if p.get('include_in_leggings_filters')]
print('included', len(inc))
print(json.dumps({k:v for k,v in pv.items() if k!='products'}, ensure_ascii=False, indent=1)[:3000])
print(json.dumps(inc[0], ensure_ascii=False, indent=1))
