import json,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
fam={c['colour_name']:c for c in json.load(open('shopify_filters/work/colour_families_v1.json',encoding='utf-8'))['colours']}
prods={p['handle']:p for p in json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))}
pv=json.load(open('shopify_filters/work/proposed_values_v1.json',encoding='utf-8'))['products']
for p in pv:
    if not p.get('include_in_leggings_filters'): continue
    cols=prods[p['handle']]['colours']
    src=collections.defaultdict(list)
    for n in cols:
        m=fam[n]; src[m['color_family']].append(n+'(P)')
        if m['secondary_family']: src[m['secondary_family']].append(n+'(S)')
    only_sec={f:v for f,v in src.items() if all(x.endswith('(S)') for x in v)}
    print(p['title'][:32], '| fams:', sorted(src), '| secondary-only:', only_sec)
