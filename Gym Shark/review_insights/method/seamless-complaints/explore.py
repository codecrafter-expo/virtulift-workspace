import csv,sys,random,json
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
r=list(csv.DictReader(open('review_insights/data/seamless_negative_1_3.csv',encoding='utf-8')))
fields=['sizing_1tight_2tts_3loose','length_1short_2spot_3long','squat_proof_1to5','comfort_1to5','value_1to5','quality_1to5','confidence_1to5','range_of_movement_1to5','recommends','age','height','usual_size','body_type','activity']
for f in fields:
    c=Counter(x[f] for x in r)
    print(f, sum(v for k,v in c.items() if k!=''), c.most_common(8))
print(Counter(x['date'][:4] for x in r))
L=[len(x['text']) for x in r]; L.sort(); print('median len',L[len(L)//2], 'empty', sum(1 for x in r if not x['text'].strip()))
# all reviews seamless
a=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8')))
s=[x for x in a if x['segment']=='seamless']
print('seamless all',len(s))
for f in ['squat_proof_1to5','sizing_1tight_2tts_3loose','length_1short_2spot_3long','quality_1to5']:
    vals=[int(x[f]) for x in r if x[f]]
    valsa=[int(x[f]) for x in s if x[f] and int(x['stars'])>=4]
    print(f,'neg n',len(vals),'avg',round(sum(vals)/len(vals),3), Counter(vals), '| pos n',len(valsa),'avg',round(sum(valsa)/len(valsa),3))
