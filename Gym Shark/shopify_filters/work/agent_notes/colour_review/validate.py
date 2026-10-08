import json,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
fam=json.load(open('shopify_filters/work/colour_families_v1.json',encoding='utf-8'))
allowed=json.load(open('shopify_filters/work/allowed_values_activewear_leggings.json',encoding='utf-8'))['attributes']
F=set(allowed['Color']); P=set(allowed['Pattern'])
names=[c['colour_name'] for c in fam['colours']]
print('dupes', [n for n,k in collections.Counter(names).items() if k>1])
for c in fam['colours']:
    if c['color_family'] not in F: print('BAD fam', c['colour_name'], repr(c['color_family']))
    if c['secondary_family'] and c['secondary_family'] not in F: print('BAD sec', c['colour_name'], repr(c['secondary_family']))
    if c['secondary_family']==c['color_family']: print('SAME', c['colour_name'])
    if c['pattern'] not in P: print('BAD pat', c['colour_name'], repr(c['pattern']))
    for k in ('color_family','secondary_family','pattern'):
        if c[k]!=c[k].strip(): print('WS', c['colour_name'], k)
cnt=collections.Counter(c['color_family'] for c in fam['colours'])
print('by_family calc', dict(cnt)); print('by_family file', fam['summary']['by_family'])
print('pattern calc', dict(collections.Counter(c['pattern'] for c in fam['colours'])), fam['summary']['by_pattern'])
print('conf calc', dict(collections.Counter(c['confidence'] for c in fam['colours'])), fam['summary']['by_confidence'])
prods=json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))
allc=set(x for p in prods for x in p['colours'])
print('in products not mapped', allc-set(names)); print('mapped not in products', set(names)-allc)
use=collections.Counter(x for p in prods for x in p['colours'])
for c in fam['colours']:
    if use[c['colour_name']]!=c['products_using']: print('use mismatch', c['colour_name'], use[c['colour_name']], c['products_using'])
pv=json.load(open('shopify_filters/work/proposed_values_v1.json',encoding='utf-8'))
for p in pv['products']:
    print(p.get('include_in_leggings_filters'), '|', p['title'][:40], '| pattern=', p.get('pattern'))
