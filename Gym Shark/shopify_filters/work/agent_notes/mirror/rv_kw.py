import json, sys, re, html
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = {e['node']['handle']: e['node'] for e in d['data']['leggings']['edges']}
m=json.load(open('shopify_filters/work/gymshark_mirror_values_v1.json',encoding='utf-8'))['products']
c={x['handle']:x for x in json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))}
pat=re.compile(r'squat|opaque|see-through|scrunch|ruch|seamless|wick|quick|lightweight|weightless|drawstring|adjust|tall|petite|inseam|lift|gym|run|hiit|flare|bootcut|straight', re.I)
for i,x in enumerate(m):
    h=x['handle']; n=nodes[h]
    print(f"\n## {i} {x['title']}")
    print("   options:", json.dumps(n.get('options'),ensure_ascii=False)[:300])
    print("   store collections:", c[h].get('collections'))
    hits=set()
    for e in n['metafields']['edges']:
        mm=e['node']
        if mm['namespace'] in ('judgeme','air_reviews_product'): continue
        if any(s in mm['key'] for s in ('size_chart','swatch','image','media')): continue
        v=html.unescape(re.sub(r'<[^>]+>',' ',mm['value']))
        for q in pat.finditer(v):
            s=max(0,q.start()-40); t=v[s:q.end()+40].replace('\n',' ')
            if 'http' in t or 'gid://' in t: continue
            hits.add(f"{mm['key']}: {t}")
    for t in sorted(hits): print("   ", t[:160])
