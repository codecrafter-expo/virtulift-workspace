import csv,sys,json,re,statistics as st
from collections import Counter,defaultdict
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
QS={s['style_sku']:s for s in q['by_style']}
# (a) overpriced
exec(open('_agent_scratch/commercial/pat.py',encoding='utf-8').read())
rx=re.compile(PAT['price_neg'],re.I)
st_rx=re.compile(r"see[- ]?(through|thru)|sheer|transparent|squat[- ]?proof|show(s|ed)? (my )?(underwear|everything|skin)",re.I)
h=[r for r in R if rx.search(r['title']+' '+r['text'])]
co=[r for r in h if st_rx.search(r['title']+' '+r['text'])]
print('price_neg',len(h),Counter(r['segment'] for r in h),Counter(int(r['stars'])>=4 for r in h))
print('co',len(co),Counter(r['segment'] for r in co))
seam=[r for r in h if r['segment']=='seamless']; seamco=[r for r in seam if st_rx.search(r['title']+' '+r['text'])]
print('seamless only', len(seamco), len(seam), round(100*len(seamco)/len(seam),1))
for r in co:
    t=(r['title']+' | '+r['text']).replace('\n',' '); m=st_rx.search(t)
    print('  ',r['review_id'],r['stars'],r['segment'][:4],'|',t[max(0,m.start()-90):m.end()+50])
# (b) AAS copy
for p in P:
    if p['style_sku'] in ('B4B8C',):
        print('AAS copy:', p['description_text'][:1500])
# (c) cut-and-sew seam types
for k,s in QS.items():
    if s['segment']=='cut-and-sew':
        print('C&S',s['style_name'],Counter(p['seam_type'] for p in P if p['style_sku']==k),Counter(p['features'] for p in P if p['style_sku']==k).most_common(1))
# (w) long cost precise
LN='length_1short_2spot_3long'
num=0;den=0
for sku in set(r['style_sku'] for r in R):
    rs=[r for r in R if r['style_sku']==sku]
    a=[int(r['stars']) for r in rs if r[LN]=='3']; b=[int(r['stars']) for r in rs if r[LN]=='2']
    if a and b: num+=(st.mean(a)-st.mean(b))*len(a); den+=len(a)
print('long cost precise', num/den)
