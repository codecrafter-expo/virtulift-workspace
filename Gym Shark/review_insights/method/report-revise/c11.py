import csv,sys,collections,re
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
print(collections.Counter(r['height'] for r in R))
L='length_1short_2spot_3long'
PET=[h for h in set(r['height'] for r in R) if h.lower().startswith(('under','5ft-5ft3','<','4ft'))]
print(PET)
pet=[r for r in R if r['height'] in PET and r[L]]
fl=[r for r in pet if re.search('flare',r['style_name'],re.I)]
by=collections.defaultdict(lambda:[0,0])
for r in fl:
    by[r['style_name']][1]+=1
    if r[L]=='3': by[r['style_name']][0]+=1
for k,v in by.items(): print(k,v, round(100*v[0]/v[1],1))
ns=[r for r in fl if 'Short' not in r['style_name']]
print('non-short flares', sum(r[L]=='3' for r in ns), len(ns))
ss=[r for r in fl if 'Short' in r['style_name']]
print('short flares', sum(r[L]=='3' for r in ss), len(ss))
