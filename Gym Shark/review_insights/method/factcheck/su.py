import csv,sys,re
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
T=lambda r: r['title']+' . '+r['text']
SU = re.compile(r"\bsiz(e|ed|ing) ?up\b|\bgo(ing)? up (a|one|1|two|2) sizes?\b|\b(a|one|1|two|2) sizes? (up|bigger|larger)\b|\bsize (bigger|larger)\b|\border(ed)? (a|the next) (size )?(bigger|larger|up)\b|\bsizes? bigger than\b", re.I)
COV = re.compile(r"see[\s-]?(through|thru)|sheer|squat[\s-]?proof|coverage|transparen", re.I)
su=[r for r in R if SU.search(T(r))]; cov=[r for r in su if COV.search(T(r))]
print(len(su),len(cov),round(100*len(cov)/len(su),1))
tight=[r for r in R if r['sizing_1tight_2tts_3loose']=='1']; tts=[r for r in R if r['sizing_1tight_2tts_3loose']=='2']
p=r"\bwaist|waistband|stomach|tummy|belly"
print(round(100*sum(1 for r in tight if re.search(p,T(r),re.I))/len(tight),1), round(100*sum(1 for r in tts if re.search(p,T(r),re.I))/len(tts),1))
# read 15 coverage size-up examples
import random; random.seed(1)
for r in random.sample(cov,15):
    t=T(r); m=COV.search(t); print(r['review_id'],r['stars'],'|',t[max(0,m.start()-120):m.end()+60].replace('\n',' '))
