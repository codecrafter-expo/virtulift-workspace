import csv,sys,collections,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
sp=lambda s:[x.strip() for x in s.split('|') if x.strip()]
for lab,grp in [('sale',[p for p in P if 'sale' in p['labels']]),('nonsale',[p for p in P if 'sale' not in p['labels']])]:
    off=collections.Counter(); oos=collections.Counter()
    for p in grp:
        for z in sp(p['sizes_all']): off[z]+=1
        for z in sp(p['sizes_out_of_stock']): oos[z]+=1
    print(lab,len(grp),{z:f"{oos[z]}/{off[z]}={round(100*oos[z]/off[z],1)}" for z in ['XXS','XS','S','M','L','XL','XXL']})
# launch year by style = min created_at
first={}
for p in P:
    y=p['created_at'][:4]
    if y and (p['style_sku'] not in first or y<first[p['style_sku']]): first[p['style_sku']]=y
print(collections.Counter(first.values()))
def avg(rs): return (round(st.mean(int(r['stars']) for r in rs),2),len(rs)) if rs else None
old=[r for r in R if first.get(r['style_sku'],'9')<='2023']; new=[r for r in R if first.get(r['style_sku'],'0') in ('2024','2025')]
print('old all',avg(old),'new all',avg(new))
for per,f in [('pre 2025-07',lambda r:r['date']<'2025-07'),('since 2025-07',lambda r:r['date']>='2025-07')]:
    print(per,'old',avg([r for r in old if f(r)]),'new',avg([r for r in new if f(r)]))
