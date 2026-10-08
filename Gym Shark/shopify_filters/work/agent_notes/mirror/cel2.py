import json, sys
sys.stdout.reconfigure(encoding='utf-8')
prods = {p['handle']:p for p in json.load(open('shopify_filters/work/celeste_leggings_products.json', encoding='utf-8'))}
pv = json.load(open('shopify_filters/work/proposed_values_corrected.json', encoding='utf-8'))['products']
print(list(next(iter(prods.values())).keys()))
i=0
for p in pv:
    if not p.get('include_in_leggings_filters'): continue
    i+=1
    c = prods.get(p['handle'])
    print(f"\n######## {i}. {p['handle']}\nTITLE: {p['title']} [{p['status']}]")
    for k in ['waist_rise','pants_length_type','fit','activity','activewear_clothing_features','leggings_waistband_style','pocket_type','size_type','fabric','custom_product_line','custom_legging_style','custom_legging_benefits','custom_inseam_length']:
        print(f'  PV.{k}: {p.get(k)}')
    print('  PV.evidence:', p.get('evidence'))
    print('  PV.needs:', p.get('needs_human_check'))
    if c:
        for k in ['tags','sizes','collections','fit_features','designed_for','feature_tags','materials','fabric_title']:
            print(f'  C.{k}: {c.get(k)}')
        print('  C.desc:', (c.get('description_text') or '')[:1500])
    else:
        print('  NO CELESTE RECORD')
