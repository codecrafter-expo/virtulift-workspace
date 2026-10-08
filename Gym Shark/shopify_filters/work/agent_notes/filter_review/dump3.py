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
def strip(h): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h or '')))
KEEP={'pdp_fabric_description','pdp_designed_for_items','pdp_brand_name','pdp_title_override','pdp_fabric_title','product_line','fabric_name','collection_promo_text','short_description','pdp_size_chart_body_measurements'}
for i,r in enumerate(s[int(sys.argv[1]):int(sys.argv[2])],int(sys.argv[1])):
    h=r['handle']
    print('='*90); print(i, h)
    for k in ['title','status','productType','category','tags','sizes','collections','feature_tags','materials','fabric_title','designed_for']:
        print(f'  {k}: {r.get(k)}')
    if r.get('fit_features') and r.get('feature_tags'):
        ff=[x.strip() for x in r['fit_features'].split(',')]
        if ff!=json.loads(r['feature_tags']): print('  fit_features DIFFERS:', r['fit_features'])
    elif r.get('fit_features'): print('  fit_features:', r['fit_features'])
    print('  colours(%d):'%len(r.get('colours') or []), r.get('colours'))
    dn=detm.get(h,{})
    for k in ['productLine','fabricName','colorPattern','activity','waistRise','lengthType','fit','activewearFeatures','fabric']:
        if dn.get(k): print(f'  det.{k}:', json.dumps(dn.get(k),ensure_ascii=False)[:300])
    d=strip(dn.get('descriptionHtml'))
    print('  desc:', '[SHARED SCULPT DESC]' if 'Lifts and rounds your body instantly' in d else d[:3000])
    an=audm.get(h,{})
    print('  inv:', an.get('totalInventory'))
    for e in (an.get('metafields') or {}).get('edges',[]):
        m=e['node']; v=m['value']
        if m['key']=='pdp_fabric_features':
            try: print('  mf.fabric_features:', [x.get('text') for x in json.loads(v)])
            except Exception: print('  mf.fabric_features RAW:', v[:300])
        elif m['key']=='pdp_highlight_cards':
            try: print('  mf.highlights:', [(x.get('title'),x.get('description')) for x in json.loads(v)])
            except Exception: print('  mf.highlights RAW:', v[:300])
        elif m['key']=='pdp_size_chart_body_measurements':
            try: print('  mf.inseams:', sorted(set(x.get('inseam') or x.get('inseam_in') or '' for x in json.loads(v))))
            except Exception: print('  mf.sizechart RAW:', v[:300])
        elif m['key'] in KEEP or m['namespace']=='shopify':
            print(f"  mf {m['namespace']}.{m['key']}: {v[:400]}")
        elif 'size' in m['key'] and 'guide' in m['key']:
            print(f"  mf {m['namespace']}.{m['key']}: {v[:600]}")
    q=ph.get(h)
    print('  --- PROPOSAL ---')
    for k,v in q.items():
        if k in ('handle','title','status','proposed_category','evidence'): continue
        if k=='cleanup_flags': v=' | '.join(v)
        if k=='needs_human_check': v=' | '.join(v)
        if v in ([],'') : continue
        print(f'  P.{k}: {v}')
    print('  P.EMPTY:', [k for k,v in q.items() if v in ([],'')])
