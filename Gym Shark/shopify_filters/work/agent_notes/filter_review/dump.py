import json,sys
sys.stdout.reconfigure(encoding='utf-8')
base='C:/Users/keita/OneDrive/Desktop/Gym Shark/shopify_filters/work/'
s=json.load(open(base+'celeste_leggings_products.json',encoding='utf-8'))
p=json.load(open(base+'proposed_values_v1.json',encoding='utf-8'))
a=json.load(open(base+'allowed_values_activewear_leggings.json',encoding='utf-8'))['attributes']
ph={x['handle']:x for x in p['products']}
start,end=int(sys.argv[1]),int(sys.argv[2])
for i,r in enumerate(s[start:end],start):
    print('='*100)
    print(i, r['handle'])
    for k in ['title','status','productType','category','tags','price_min','price_max','sizes','collections','fit_features','designed_for','feature_tags','materials','fabric_title','care']:
        print(f'  {k}: {r.get(k)}')
    print('  ncolours:', len(r.get('colours') or []), (r.get('colours') or [])[:40])
    d=(r.get('description_text') or ''); print('  desc:', '[SHARED SCULPT DESC]' if d.startswith('🍑 Lifts and rounds') else d)
    q=ph.get(r['handle'])
    print('  --- PROPOSAL ---')
    if not q: print('  MISSING'); continue
    for k,v in q.items():
        if k in ('handle','title','status','proposed_category'): continue
        print(f'  {k}: {v}')
