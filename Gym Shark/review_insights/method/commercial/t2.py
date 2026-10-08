import csv,sys,json,re,random
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/pat.py',encoding='utf-8').read())
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
key=sys.argv[1]; k=int(sys.argv[2]) if len(sys.argv)>2 else 30
rx=re.compile(PAT[key],re.I)
hits=[r for r in R if rx.search(r['title']+' '+r['text'])]
random.seed(7); S=random.sample(hits,min(k,len(hits)))
for r in S:
    t=r['title']+' | '+r['text']; m=rx.search(t); a=max(0,m.start()-110); b=min(len(t),m.end()+110)
    print(r['review_id'],r['stars'],r['style_name'][:25],'::',t[a:b].replace('\n',' '),'\n')
