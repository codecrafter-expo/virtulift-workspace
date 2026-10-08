import csv,sys,collections,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
fr={}
for r in R:
    if r['date'] and (r['style_sku'] not in fr or r['date']<fr[r['style_sku']]): fr[r['style_sku']]=r['date']
g=lambda r: 'old' if fr[r['style_sku']][:4]<='2023' else ('new' if fr[r['style_sku']][:4] in ('2024','2025') else '2026')
for per,f in [('all',lambda r:True),('pre 2025-07',lambda r:r['date']<'2025-07'),('since 2025-07',lambda r:r['date']>='2025-07')]:
    out={}
    for k in ('old','new','2026'):
        rs=[r for r in R if f(r) and g(r)==k]
        # style-level unweighted
        by=collections.defaultdict(list)
        for r in rs: by[r['style_sku']].append(int(r['stars']))
        out[k]=(round(st.mean(int(r['stars']) for r in rs),2) if rs else None, len(rs), len(by), round(st.mean(st.mean(v) for v in by.values()),2) if by else None)
    print(per,out)
