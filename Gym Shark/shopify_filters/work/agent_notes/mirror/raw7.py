import json, sys, re, html
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('shopify_filters/store_snapshot/store_audit_raw.json', encoding='utf-8'))
nodes = {e['node']['handle']: e['node'] for e in d['data']['leggings']['edges']}
pv = json.load(open('shopify_filters/work/proposed_values_corrected.json', encoding='utf-8'))['products']
cel = {p['handle']:p for p in json.load(open('shopify_filters/work/celeste_leggings_products.json', encoding='utf-8'))}
pat = re.compile(r'squat|reflect|adjust|jog|hiit|barre|\btall\b|petite|inseam|wick|quick|lightweight|weightless|seamless|scrunch|ruch|mesh|drawstring|buckle|breath|running|\blift', re.I)
for i,p in enumerate([x for x in pv if x['include_in_leggings_filters']],1):
    n = nodes[p['handle']]
    texts = []
    for e in n['metafields']['edges']:
        m = e['node']
        if m['namespace'] in ('judgeme','air_reviews_product') : continue
        if 'size_chart' in m['key'] or 'swatch' in m['key']: continue
        v = html.unescape(re.sub(r'<[^>]+>',' ', m['value']))
        for mm in pat.finditer(v):
            s = max(0, mm.start()-60); t = v[s:mm.end()+60].replace('\n',' ')
            if 'halaracdn' in t: continue
            texts.append(f"{m['key']}: ...{t}...")
    dt = cel[p['handle']].get('description_text') or ''
    for mm in pat.finditer(dt):
        s=max(0,mm.start()-60); texts.append('desc: ...'+dt[s:mm.end()+60]+'...')
    print(f'\n## {i}. {p["title"]}')
    for t in sorted(set(texts)): print('  ', t[:220])
