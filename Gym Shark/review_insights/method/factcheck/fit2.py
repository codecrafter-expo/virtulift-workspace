import csv,sys,json,re,statistics
from collections import Counter,defaultdict
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
SZ='sizing_1tight_2tts_3loose'; LN='length_1short_2spot_3long'; SQ='squat_proof_1to5'
def dist(rs,col):
    c=Counter(r[col] for r in rs if r[col] in ('1','2','3')); n=sum(c.values())
    return n,{k:round(100*c[k]/n,1) if n else None for k in '123'}
# usual size tight
for s in ['Vital Regular Leggings','Everyday Seamless Leggings']:
    for us in ['XXS','XS','S','M','L','XL','XXL']:
        rs=[r for r in R if r['style_name']==s and r['usual_size']==us]
        print(s,us,dist(rs,SZ))
# model height
def inches(h):
    m=re.search(r"(\d)'\s*(\d+)",h)
    return int(m.group(1))*12+int(m.group(2)) if m else None
mh=[inches(p['model_height']) for p in P]
known=[x for x in mh if x]
print('model heights known',len(known),'of',len(P),'>=68', sum(1 for x in known if x>=68), round(100*sum(1 for x in known if x>=68)/len(known),1), round(100*sum(1 for x in known if x>=68)/len(P),1))
am=[p['all_models'] for p in P]
print(Counter(p['model_height'] for p in P).most_common(20))
# any model 5'8+ in all_models
def anytall(s):
    hs=[int(a)*12+int(b) for a,b in re.findall(r"(\d)'\s*(\d+)",s)]
    return hs
print('all_models any>=68', sum(1 for p in P if any(h>=68 for h in anytall(p['all_models']+' '+p['model_info']))), 'with any', sum(1 for p in P if anytall(p['all_models']+' '+p['model_info'])))
# inseam
ins=defaultdict(bool)
for p in P:
    t=(p['description_text']+' '+p['size_and_fit']+' '+p['materials_and_care']+' '+p['feature_cards']+' '+p['description_intro_bullets']).lower()
    if re.search(r'inseam|inside leg|leg length\s*:?\s*\d|\d+(\.\d+)?\s*("|in\b|inch|cm)',t): ins[p['style_sku']]=True
    else: ins[p['style_sku']]|=False
print('styles stating inseam-like', sum(ins.values()), 'of', len(ins))
print('inseam word', len({p['style_sku'] for p in P if re.search(r'inseam',(p['description_text']+p['size_and_fit']).lower())}))
# too tight waist mention
WA=re.compile(r"\b(waist\w*|stomach|tummy|belly|muffin)\b",re.I)
for v in '12':
    rs=[r for r in R if r[SZ]==v]
    h=sum(bool(WA.search(r['title']+' '+r['text'])) for r in rs); print('waist mention sizing',v,h,len(rs),round(100*h/len(rs),1))
# post 2024-10-21 squat by sizing
new=[r for r in R if r['date']>='2024-10-21']
print('dates sample',R[0]['date'], 'n new', len(new))
for v in '123':
    rs=[r for r in new if r[SZ]==v and r[SQ]]
    print('new sizing',v,len(rs), round(100*sum(int(r[SQ])<=2 for r in rs)/len(rs),1))
old=[r for r in R if r['date']<'2024-10-21' and r[SQ]]
print('old squat=1 avg stars', round(statistics.mean(int(r['stars']) for r in old if r[SQ]=='1'),2), sum(1 for r in old if r[SQ]=='1'))
print('new squat=1 avg stars', round(statistics.mean(int(r['stars']) for r in new if r[SQ]=='1'),2))
# body type table new
for b in ['Hourglass','Slim/Athletic','Shoulders narrower than hips','Curvy','Rounded Torso','Hips narrower than shoulders','Very Muscular']:
    rs=[r for r in new if r['body_type']==b and r[SQ]]
    allb=[r for r in R if r['body_type']==b]
    print(b, len(rs), round(statistics.mean(int(r[SQ]) for r in rs),2), round(100*sum(int(r[SQ])<=2 for r in rs)/len(rs),1), 'bt total',len(allb),'bt before cutoff',sum(1 for r in allb if r['date']<'2024-10-21'))
print('body type earliest', min(r['date'] for r in R if r['body_type']))
# seamless median chars
import statistics as st
for seg in ['seamless','scrunch','cut-and-sew']:
    print(seg,'median text len', st.median(len(r['text']) for r in R if r['segment']==seg))
