import csv,sys,json,collections
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/p4.py',encoding='utf-8').read().split('# price clusters')[0])
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
cmap={r['colour_sku'].upper():r['canonical_colour'] for r in P}
print(collections.Counter(r['reviewed_product_name'] for r in R).most_common(15))
m=sum(r['reviewed_colour_sku'].upper() in cmap for r in R); print('upper mapped',m)
# reviewed_product_name colour words
sm=collections.defaultdict(list)
for r in R: sm[r['style_sku']].append(int(r['stars']))
smean={k:sum(v)/len(v) for k,v in sm.items()}
agg=collections.defaultdict(lambda: dict(n=0,d=0.0,s=0,hi=0,styles=collections.Counter()))
for r in R:
    c=cmap.get(r['reviewed_colour_sku'].upper())
    if not c: continue
    a=agg[c]; a['n']+=1; a['d']+=int(r['stars'])-smean[r['style_sku']]; a['s']+=int(r['stars']); a['hi']+=int(r['stars'])>=4; a['styles'][r['style_name']]+=1
for c,a in sorted(agg.items(),key=lambda x:-x[1]['n']):
    print(c,a['n'],'raw',round(a['s']/a['n'],3),'pct45',round(100*a['hi']/a['n'],1),'style-adj delta',round(a['d']/a['n'],3),a['styles'].most_common(3))
# within style: non-black vs black per style with both >=15
print()
by=collections.defaultdict(lambda: collections.defaultdict(list))
for r in R:
    c=cmap.get(r['reviewed_colour_sku'].upper())
    if c: by[r['style_name']]['black' if c=='black' else 'nonblack'].append(int(r['stars']))
for s,d in by.items():
    if len(d['black'])>=15 and len(d['nonblack'])>=15:
        print(s,'black',len(d['black']),round(sum(d['black'])/len(d['black']),2),'nonblack',len(d['nonblack']),round(sum(d['nonblack'])/len(d['nonblack']),2))
# review colour sku level: top sku by count
cnt=collections.Counter(r['reviewed_colour_sku'].upper() for r in R)
pr={r['colour_sku'].upper():r for r in P}
print()
for k,v in cnt.most_common(12):
    if k in pr: print(k,pr[k]['title'],pr[k]['colour'],v,pr[k]['labels'],pr[k]['season'],pr[k]['popularity'],pr[k]['percent_in_stock'])
    else: print(k,'NOT IN DATASET',v)
