import csv,sys,json,collections,re
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/pat.py',encoding='utf-8').read())
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
st_rx=re.compile(r"see[- ]?(through|thru)|sheer|transparent|squat[- ]?proof|show(s|ed)? (my )?(underwear|everything|skin)",re.I)
rx=re.compile(PAT['price_neg'],re.I)
T=lambda r:r['title']+' . '+r['text']
h=[r for r in R if rx.search(T(r))]
print('price_neg',len(h),collections.Counter(r['segment'] for r in h),'4-5',sum(int(r['stars'])>=4 for r in h))
co=[r for r in h if st_rx.search(T(r))]
print('co',len(co),round(100*len(co)/len(h),1))
sh=[r for r in h if r['segment']=='seamless']; shc=[r for r in sh if st_rx.search(T(r))]
print('seamless',len(shc),len(sh),round(100*len(shc)/len(sh),1))
# restrict: 1-3 star seamless, complaint-only opacity (exclude negated)
NEG=re.compile(r"(not|n't|never|no|isn'?t|aren'?t|wasn'?t|weren'?t)\s+(\w+\s+){0,2}(see[- ]?(through|thru)|sheer|transparent)|(completely|totally|very|super|100%|fully|really|actually|are|is|and|so|pretty|definitely)?\s*squat[- ]?proof(?!\s*\?)",re.I)
for r in co:
    t=T(r).replace('\n',' '); m=st_rx.search(t)
    print(r['review_id'],r['stars'],r['segment'][:4],'|',t[max(0,m.start()-100):m.end()+60])
print('=====')
T=lambda r:r['title']+' '+r['text']
h=[r for r in R if rx.search(T(r))]
co=[r for r in h if st_rx.search(T(r))]
print('space-join price_neg',len(h),'co',len(co),round(100*len(co)/len(h),1), collections.Counter(r['segment'] for r in h))
POS={'1184111758','1180100289','1182386931'}
neg=[r for r in h if int(r['stars'])<=3]
negc=[r for r in neg if st_rx.search(T(r)) and r['review_id'] not in POS]
print('1-3 star price_neg',len(neg),collections.Counter(r['segment'] for r in neg),'complaint opacity',len(negc),round(100*len(negc)/len(neg),1))
sn=[r for r in neg if r['segment']=='seamless']; snc=[r for r in negc if r['segment']=='seamless']
print('seamless 1-3',len(sn),len(snc),round(100*len(snc)/len(sn),1))
extra=[r for r in co if r['review_id'] not in {x['review_id'] for x in []}]
T1=lambda r:r['title']+' . '+r['text']
A={r['review_id'] for r in R if rx.search(T1(r)) and st_rx.search(T1(r))}
for r in co:
    if r['review_id'] not in A:
        t=T(r); m=st_rx.search(t); print('EXTRA',r['review_id'],r['stars'],r['segment'],t[:300])
