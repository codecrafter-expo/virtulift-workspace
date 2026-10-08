import csv,sys,json,collections,re
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
Q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
print(Q.keys())
bs=Q['by_style']
print(type(bs))
items = bs.items() if isinstance(bs,dict) else [(x.get('style_sku'),x) for x in bs]
for k,v in list(items)[:1]: print(k, json.dumps(v)[:1500])
seg={}
for k,v in items:
    seg[k]=v.get('segment')
print(collections.Counter(seg.values()))
for k,v in items:
    if v.get('segment')=='cut-and-sew': print(k, v.get('style_name'), v.get('n') or v.get('reviews'))
print('seam types', collections.Counter(p['seam_type'] for p in P))
for p in P:
    if p['style_sku']=='B4B8G':
        for c in ['range_collection','segmentation','fit','features','description_intro','description_intro_bullets','size_and_fit','materials_and_care','feature_cards','description_text','product_type_path']:
            print(c,':',p[c][:600])
        break
