import csv, sys, re
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\review_insights\data\reviews_all.csv',encoding='utf-8')))
f=lambda x: float(x) if x not in ('',None) else None
def m(rs,c='stars'):
    v=[f(r[c]) for r in rs if f(r[c]) is not None]; return (round(sum(v)/len(v),2), len(v))
S='sizing_1tight_2tts_3loose'; L='length_1short_2spot_3long'
rated=[r for r in R if r[S] and r[L]]
off=[r for r in rated if r[S]!='2' or r[L]!='2']; ok=[r for r in rated if r[S]=='2' and r[L]=='2']
print('both rated', len(rated), 'off', len(off), round(100*len(off)/len(rated),1), m(off), 'ok', m(ok))
print('rec off', round(100*sum(1 for r in off if r['recommends']=='True')/sum(1 for r in off if r['recommends'] in('True','False')),1), 'rec ok', round(100*sum(1 for r in ok if r['recommends']=='True')/sum(1 for r in ok if r['recommends'] in('True','False')),1))
x=[r for r in R if r['usual_size'] in('XXS','XS') and r[S]]; print('XXS-XS tight', sum(1 for r in x if r[S]=='1'), len(x))
for sku in ['B1A2B','B7A3L','B1A2Q']:
    for us in ['XS','M','XL']:
        x=[r for r in R if r['style_sku']==sku and r['usual_size']==us and r[S]]
        print(sku, us, sum(1 for r in x if r[S]=='1'), len(x))
print('B1A2B tight', sum(1 for r in R if r['style_sku']=='B1A2B' and r[S]=='1'))
x=[r for r in R if r['segment']=='cut-and-sew' and r[S]]; print('c&s loose', sum(1 for r in x if r[S]=='3'), len(x))
PET=('<5ft (152cm)','5ft-5ft3 (153cm-162cm)'); TALL=('5ft8-5ft11 (173cm - 182cm)','6ft-6ft3 (183cm-192)','6ft4+(193cm)')
p=[r for r in R if r['height'] in PET and r[L]]; print('petite too long', sum(1 for r in p if r[L]=='3'), len(p))
pf=[r for r in p if re.search('flare',r['style_name'],re.I)]; print('petite flared too long', sum(1 for r in pf if r[L]=='3'), len(pf), Counter(r['style_name'] for r in pf))
t=[r for r in R if r['height'] in TALL and r[L]]; print('tall too short', sum(1 for r in t if r[L]=='1'), len(t))
ts=[r for r in t if r['segment']=='scrunch']; print('tall scrunch too short', sum(1 for r in ts if r[L]=='1'), len(ts))
for sku in ['B2A1B','B3C6K','B4A6Q','B1A2B','B9A9I']:
    x=[r for r in t if r['style_sku']==sku]; print('tall', sku, sum(1 for r in x if r[L]=='1'), len(x))
for sku in ['B4C1S','B3C8S','B4B8H','B4B8F']:
    x=[r for r in p if r['style_sku']==sku]; print('pet', sku, sum(1 for r in x if r[L]=='3'), len(x))
for v in '13':
    x=[r for r in R if r[L]==v]; print('len',v,len(x), m(x), 'rec', round(100*sum(1 for r in x if r['recommends']=='True')/sum(1 for r in x if r['recommends'] in('True','False')),1))
NF=[r for r in R if r['date']>='2024-10-21' and r['squat_proof_1to5']]
x=[r for r in NF if r[S]=='1']; print('NF tight sq<=2', sum(1 for r in x if r['squat_proof_1to5'] in '12'), len(x))
h=[r for r in NF if r['body_type']=='Hourglass']; print('hourglass sq<=2', sum(1 for r in h if r['squat_proof_1to5'] in ('1','2')), len(h))
pe=[r for r in R if r['body_type']=='Shoulders narrower than hips' and r['comfort_1to5']]; print('pear comf<=3', sum(1 for r in pe if r['comfort_1to5'] in ('1','2','3')), len(pe), m(pe,'comfort_1to5'))
hh=[r for r in R if r['body_type']=='Hourglass' and r['date']<'2024-10-21']; print('hourglass pre-date', len(hh))
vm=[r for r in R if r['body_type']=='Very Muscular' and r[L]]; print('VM too long', sum(1 for r in vm if r[L]=='3'), len(vm))
low=[r for r in R if f(r['stars'])<=2]; print('low', len(low), 'tight', sum(1 for r in low if r[S]=='1'))
tightseg=[r for r in R if r['segment']=='scrunch' and r[S]]; print('scrunch tight', sum(1 for r in tightseg if r[S]=='1'), len(tightseg))
