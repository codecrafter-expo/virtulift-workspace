import csv, sys, re, random
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\review_insights\data\reviews_all.csv',encoding='utf-8')))
T=lambda r: r['title']+' . '+r['text']
INC=re.compile(r"\b(previous|older|old|other|last|original|earlier|past)\s+(pairs?|ones|versions?|leggings|vitals?|adapts?|collections?|gymshark|colou?rs?|styles?|sizes?|purchases?)\b|\bsiz(e|es|ing)\s+(have|has)\s+(changed|gone)|\bsame size\b|\bnew (version|ones|release|drop|collection)s?\b|\b(always|usually|normally)\s+(been\s+)?(an?\s+)?(xxs|xs|small|medium|large|s|m|l|xl)\b(?=[^.!?]{0,60}(but|however|these|this))", re.I)
for lab, v in [('tight','1'),('tts','2'),('loose','3')]:
    rs=[r for r in R if r['sizing_1tight_2tts_3loose']==v]
    h=[r for r in rs if INC.search(T(r))]
    print(lab, len(rs), len(h), round(100*len(h)/len(rs),1))
rs=[r for r in R if r['sizing_1tight_2tts_3loose']=='1' and INC.search(T(r))]
random.seed(11)
for r in random.sample(rs, 14):
    print(f"[{r['review_id']}] {r['style_name']} | {r['stars']}* :: {(r['title']+' / '+r['text'])[:200]}")
