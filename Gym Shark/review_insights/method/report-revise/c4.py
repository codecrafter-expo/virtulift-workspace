import csv,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
d=collections.defaultdict(set)
for p in P:
    if p['seam_type']!='seamless': d[(p['style_sku'],p['title'])].add((p['seam_type'],p['material_composition'],p['features']))
for k,v in sorted(d.items(), key=lambda x:x[0][1]): print(k,v)
