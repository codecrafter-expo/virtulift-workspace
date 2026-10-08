import csv,sys,json,collections,statistics as st,re
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
print(len(R))
S='sizing_1tight_2tts_3loose'
def rec(rs):
    v=[r['recommends'] for r in rs if r['recommends'] in ('True','False')]
    return len(v), round(100*v.count('True')/len(v),1) if v else None
for seg in [None,'scrunch','seamless','cut-and-sew']:
    rs=[r for r in R if seg is None or r['segment']==seg]
    fit=[r for r in rs if r[S]]
    c=collections.Counter(r[S] for r in fit)
    print(seg, 'fit n',len(fit),{k:round(100*v/len(fit),1) for k,v in c.items()}, 'rec tight',rec([r for r in fit if r[S]=='1']),'rec tts',rec([r for r in fit if r[S]=='2']))
# within-style star cost tight for scrunch only
def cost(rs,val):
    num=den=0
    for sku in set(r['style_sku'] for r in rs):
        x=[r for r in rs if r['style_sku']==sku]
        a=[int(r['stars']) for r in x if r[S]==val]; b=[int(r['stars']) for r in x if r[S]=='2']
        if a and b: num+=(st.mean(a)-st.mean(b))*len(a); den+=len(a)
    return round(num/den,2), den
print('tight cost all', cost(R,'1'), 'scrunch', cost([r for r in R if r['segment']=='scrunch'],'1'))
# median length
for seg in ['seamless','scrunch','cut-and-sew']:
    rs=[r for r in R if r['segment']==seg]
    print(seg,'median text',st.median(len(r['text']) for r in rs),'with title',st.median(len(r['title'])+len(r['text']) for r in rs),
      '4-5',st.median(len(r['text']) for r in rs if int(r['stars'])>=4),'1-3',st.median(len(r['text']) for r in rs if int(r['stars'])<=3))
# green on sale
g=[p for p in P if p['canonical_colour']=='green']
for p in g: print('green',p['title'],p['colour'],p['price'],p['compare_at_price'],p['labels'])
print(collections.Counter(p['canonical_colour'] for p in P))
