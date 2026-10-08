import csv,sys,re
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
T=lambda r: r['title']+' . '+r['text']
SU = re.compile(r"\bsiz(e|ed|ing) ?up\b|\bgo(ing)? up (a|one|1|two|2) sizes?\b|\b(a|one|1|two|2) sizes? (up|bigger|larger)\b|\bsize (bigger|larger)\b|\border(ed)? (a|the next) (size )?(bigger|larger|up)\b|\bsizes? bigger than\b", re.I)
COV = re.compile(r"see[\s-]?(through|thru)|sheer|squat[\s-]?proof|coverage|transparen", re.I)
su=[r for r in R if SU.search(T(r))]; cov=[r for r in su if COV.search(T(r))]
print(len(su),len(cov))
for r in cov:
    t=T(r).replace('\n',' ')
    if len(t)>520:
        a=SU.search(t); b=COV.search(t); s=max(0,min(a.start(),b.start())-150); t='…'+t[s:s+520]
    print(r['review_id'],r['stars'],r['sizing_1tight_2tts_3loose'],'|',t)
