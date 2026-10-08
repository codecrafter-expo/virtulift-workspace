import csv,sys,json,collections,re
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
print(len(P))
print(repr(P[0]['sizes_all']),repr(P[0]['sizes_out_of_stock']))
def sp(s):
    s=s.strip()
    if not s: return []
    try:
        v=json.loads(s); return v
    except: return [x.strip() for x in re.split(r'[|;,]',s) if x.strip()]
off=collections.Counter(); oos=collections.Counter()
for p in P:
    for z in sp(p['sizes_all']): off[z]+=1
    for z in sp(p['sizes_out_of_stock']): oos[z]+=1
for z in off: print(z, oos[z], off[z], round(100*oos[z]/off[z],1))
# sale items with only XXS-S left
sale=[p for p in P if 'sale' in p['labels'].lower()]
print('sale',len(sale))
cnt=0
for p in sale:
    ins=set(sp(p['sizes_in_stock']))
    if ins and ins<= {'XXS','XS','S'}: cnt+=1
print('sale only XXS-S', cnt)
# XXS offered: in stock patterns
xxs=[p for p in P if 'XXS' in sp(p['sizes_all'])]
print('xxs products',len(xxs), 'sale among them', sum('sale' in p['labels'].lower() for p in xxs))
# Vital Regular B1A2B
for p in P:
    if p['style_sku']=='B1A2B': print(p['title'],p['colour'],p['price'],p['compare_at_price'],p['discount_percentage'],p['labels'],p['in_default_collection_view'])
print()
for p in P:
    if p['style_sku']=='B4B8G': print(p['title'],p['colour'],repr(p['seam_type']),p['material_composition'],p['features'][:200],p['labels'])
