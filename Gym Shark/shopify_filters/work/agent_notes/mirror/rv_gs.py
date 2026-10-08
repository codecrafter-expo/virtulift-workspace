import csv,sys,json,collections
sys.stdout.reconfigure(encoding='utf-8')
rows=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
cols=['title','in_default_collection_view','product_type_filters','filter_features','filter_fit','filter_garmentRise','filter_activities','filter_range','garment_length','designed_for']
seen=set()
for r in rows:
    key=r['title']
    if key in seen: continue
    seen.add(key)
    print(' | '.join(f"{r.get(c,'')[:90]}" for c in cols))
