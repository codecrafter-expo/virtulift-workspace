import json,sys
sys.stdout.reconfigure(encoding='utf-8')
c={x['handle']:x for x in json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))}
p=json.load(open('shopify_filters/work/proposed_values_corrected.json',encoding='utf-8'))
print(json.dumps(p['vocabulary'],ensure_ascii=False)[:3000])
pp=p['products']
print(type(pp), len(pp))
first = pp[0] if isinstance(pp,list) else list(pp.items())[0]
print(json.dumps(first,ensure_ascii=False,indent=1))
m=json.load(open('shopify_filters/work/gymshark_mirror_values_v1.json',encoding='utf-8'))['products']
inc=[x for x in (pp if isinstance(pp,list) else [dict(handle=k,**v) for k,v in pp.items()]) if x.get('include_in_leggings_filters') is True]
print('included',len(inc))
mh={x['handle'] for x in m}
ih={x['handle'] for x in inc}
print('missing',ih-mh); print('extra',mh-ih)
print('dup', len(m)-len(mh))
print('not in celeste', [h for h in ih if h not in c])
