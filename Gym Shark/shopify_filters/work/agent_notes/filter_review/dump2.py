import json,sys,re,html
sys.stdout.reconfigure(encoding='utf-8')
root='C:/Users/keita/OneDrive/Desktop/Gym Shark/shopify_filters/'
s=json.load(open(root+'work/celeste_leggings_products.json',encoding='utf-8'))
p=json.load(open(root+'work/proposed_values_v1.json',encoding='utf-8'))
aud=json.load(open(root+'store_snapshot/store_audit_raw.json',encoding='utf-8'))
det=json.load(open(root+'store_snapshot/leggings_detail_raw.json',encoding='utf-8'))
audm={e['node']['handle']:e['node'] for e in aud['data']['leggings']['edges']}
detm={e['node']['handle']:e['node'] for e in det['data']['products']['edges']}
ph={x['handle']:x for x in p['products']}
SKIPNS={'judgeme','air_reviews_product','allProduct','isEmpty','isOptimize','foxkit-discount','reviews','mm-google-shopping','mc-facebook','global'}
SKIPK={'celeste_reviews','pdp_community_points','pdp_size_chart_title','pdp_enable_size_chart','pdp_designed_for_title'}
def strip(h): return html.unescape(re.sub(r'<[^>]+>',' ',h or '')).replace('\n',' ')
start,end=int(sys.argv[1]),int(sys.argv[2])
shared=None
for i,r in enumerate(s[start:end],start):
    h=r['handle']
    print('='*100)
    print(i, h)
    for k in ['title','status','productType','category','tags','sizes','collections','feature_tags','materials','fabric_title']:
        print(f'  {k}: {r.get(k)}')
    if r.get('fit_features') and r.get('feature_tags') and json.dumps([x.strip() for x in r['fit_features'].split(',')])!=r['feature_tags']:
        print('  fit_features:', r['fit_features'])
    print('  designed_for:', r.get('designed_for'), '| ncolours:', len(r.get('colours') or []))
    dn=detm.get(h,{})
    for k in ['productLine','fabricName','colorPattern','activity','waistRise','lengthType','fit','activewearFeatures','fabric']:
        if dn.get(k): print(f'  det.{k}:', json.dumps(dn.get(k),ensure_ascii=False)[:400])
    d=strip(dn.get('descriptionHtml'))
    if 'Lifts and rounds your body instantly' in d:
        print('  desc: [SHARED SCULPT DESC, len %d]'%len(d))
    else:
        print('  desc:', d[:3000])
    an=audm.get(h,{})
    print('  totalInventory:', an.get('totalInventory'))
    for e in (an.get('metafields') or {}).get('edges',[]):
        m=e['node']
        if m['namespace'] in SKIPNS or m['key'] in SKIPK: continue
        v=m['value']
        if 'size_chart' in m['key'] and len(v)>200: v=v[:200]
        print(f"  mf {m['namespace']}.{m['key']}: {v[:int(sys.argv[3]) if len(sys.argv)>3 else 500]}")
    q=ph.get(h)
    print('  --- PROPOSAL ---')
    if not q: print('  MISSING'); continue
    for k,v in q.items():
        if k in ('handle','title','status','proposed_category','evidence'): continue
        if k=='cleanup_flags': v='; '.join(v)
        print(f'  P.{k}: {v}')
