import csv,sys,json,collections,re
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/pat.py',encoding='utf-8').read())
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
per=lambda r:'pre_2025-07' if r['date']<'2025-07' else 'since_2025-07'
pc=collections.Counter(per(r) for r in R); print(pc)
for per_name in pc:
    g=[r for r in R if per(r)==per_name]
    print(per_name,'stars',round(sum(int(r['stars']) for r in g)/len(g),2),'pct45',round(100*sum(int(r['stars'])>=4 for r in g)/len(g),1),
      'value',round(sum(float(r['value_1to5']) for r in g if r['value_1to5'])/max(1,sum(1 for r in g if r['value_1to5'])),2),
      'seg',collections.Counter(r['segment'] for r in g))
    for k in ['price_neg','version_change','multi_pair','sale_discount','value_pos']:
        rx=re.compile(PAT[k],re.I); h=sum(bool(rx.search(r['title']+' '+r['text'])) for r in g)
        print('   ',k,h,round(100*h/len(g),1))
# see-through co-occurrence with price_neg
st_rx=re.compile(r"see[- ]?(through|thru)|sheer|transparent|squat[- ]?proof|show(s|ed)? (my )?(underwear|everything|skin)",re.I)
rx=re.compile(PAT['price_neg'],re.I)
h=[r for r in R if rx.search(r['title']+' '+r['text'])]
co=sum(bool(st_rx.search(r['title']+' '+r['text'])) for r in h)
dur=re.compile(r"\b(pill\w*|bobbl\w*|holes?|ripped|rip|tore|torn|split|fray\w*|stitch\w*|seams? (came|come|ripp|split|undone))\b",re.I)
co2=sum(bool(dur.search(r['title']+' '+r['text'])) for r in h)
print('price_neg',len(h),'with see-through/squat',co,round(100*co/len(h),1),'with durability',co2,round(100*co2/len(h),1))
base=sum(bool(st_rx.search(r['title']+' '+r['text'])) for r in R if int(r['stars'])<=3); nn=sum(int(r['stars'])<=3 for r in R)
print('see-through share among all 1-3 star',base,nn,round(100*base/nn,1))
# example ids for themes
for k in PAT:
    rx=re.compile(PAT[k],re.I)
    ids=[r['review_id'] for r in R if rx.search(r['title']+' '+r['text'])]
    print(k,ids[:3], ids[-3:])
