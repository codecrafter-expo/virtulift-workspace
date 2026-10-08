import csv,sys,json,collections,re,random
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
exec(open('_agent_scratch/commercial/pat.py',encoding='utf-8').read())
seg_n=collections.Counter(r['segment'] for r in R)
pol=lambda r:'pos' if int(r['stars'])>=4 else 'neg'
pol_n=collections.Counter(pol(r) for r in R)
print('N',len(R),seg_n,pol_n)
out={}
for k,p in PAT.items():
    rx=re.compile(p,re.I)
    hits=[r for r in R if rx.search(r['title']+' '+r['text'])]
    c_pol=collections.Counter(pol(r) for r in hits)
    c_seg=collections.Counter(r['segment'] for r in hits)
    c_sty=collections.Counter(r['style_name'] for r in hits)
    sty_tot=collections.Counter(r['style_name'] for r in R)
    rate={s:(v,round(100*v/sty_tot[s],1)) for s,v in c_sty.items() if sty_tot[s]>=40}
    print(f"\n== {k}: {len(hits)} / {len(R)} = {100*len(hits)/len(R):.1f}% | pos {c_pol['pos']}/{pol_n['pos']}={100*c_pol['pos']/pol_n['pos']:.1f}% neg {c_pol['neg']}/{pol_n['neg']}={100*c_pol['neg']/pol_n['neg']:.1f}% | avg stars {sum(int(r['stars']) for r in hits)/max(1,len(hits)):.2f}")
    print('  seg', {s:(c_seg[s],round(100*c_seg[s]/seg_n[s],1)) for s in seg_n})
    print('  top styles by rate (n>=40)', sorted(rate.items(),key=lambda x:-x[1][1])[:6])
    print('  top styles by count', c_sty.most_common(5))
    out[k]=hits
json.dump({k:[r['review_id'] for r in v] for k,v in out.items()},open('_agent_scratch/commercial/hits.json','w'))
