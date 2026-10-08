import csv,sys,json,re,statistics
from collections import Counter,defaultdict
sys.stdout.reconfigure(encoding='utf-8')
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
SZ='sizing_1tight_2tts_3loose'; LN='length_1short_2spot_3long'
def dist(rs,col):
    c=Counter(r[col] for r in rs if r[col] in ('1','2','3')); n=sum(c.values())
    return n,{k:round(100*c[k]/n,1) if n else None for k in '123'}
for s in ['Adapt Animal Seamless Leggings','Adapt Camo Seamless Leggings','Training Cropped Leggings','Gymshark Power X Leggings','Vital Regular Leggings','Legacy Logo Leggings','Training Leggings 2.0','Adapt Animal Leggings','Training Straight Leg Short Leggings']:
    rs=[r for r in R if r['style_name']==s]
    print(s, dist(rs,SZ), dist(rs,LN))
for seg in ['scrunch','seamless','cut-and-sew']:
    rs=[r for r in R if r['segment']==seg]; print(seg, dist(rs,SZ), dist(rs,LN))
# star cost within style
def within(col,v,base='2'):
    num=0;den=0
    diffs=[]
    for s in set(r['style_sku'] for r in R):
        rs=[r for r in R if r['style_sku']==s]
        a=[int(r['stars']) for r in rs if r[col]==v]; b=[int(r['stars']) for r in rs if r[col]==base]
        if a and b:
            d=statistics.mean(a)-statistics.mean(b); num+=d*len(a); den+=len(a)
    return round(num/den,2), den
print('tight',within(SZ,'1'),'loose',within(SZ,'3'),'short',within(LN,'1'),'long',within(LN,'3'))
# raw diffs
for col,v in [(SZ,'1'),(SZ,'3'),(LN,'1'),(LN,'3')]:
    a=[int(r['stars']) for r in R if r[col]==v]; b=[int(r['stars']) for r in R if r[col]=='2']
    print('raw',col,v,round(statistics.mean(a)-statistics.mean(b),2))
# recommend by sizing
for v in '123':
    rs=[r for r in R if r[SZ]==v and r['recommends'] in ('True','False')]
    print('rec sizing',v,len(rs), round(100*sum(r['recommends']=='True' for r in rs)/len(rs),1))
for seg in ['scrunch']:
    for v in '123':
        rs=[r for r in R if r['segment']==seg and r[SZ]==v and r['recommends'] in ('True','False')]
        print('rec scrunch sizing',v,len(rs), round(100*sum(r['recommends']=='True' for r in rs)/len(rs),1))
# height table
HO=['<5ft (152cm)','5ft-5ft3 (153cm-162cm)','5ft4-5ft7 (163cm-172cm)','5ft8-5ft11 (173cm - 182cm)','6ft-6ft3 (183cm-192)']
for h in HO:
    rs=[r for r in R if r['height']==h]; print(h, len(rs), dist(rs,LN))
tot_h=sum(1 for r in R if r['height'])
print('height coverage',tot_h,'<=5ft3 share', round(100*sum(1 for r in R if r['height'] in HO[:2])/tot_h,1))
# petites flares
pet=[r for r in R if r['height'] in HO[:2]]
flares=Counter(r['style_name'] for r in pet if 'lare' in r['style_name'])
print(flares)
for s in flares: print('  petite',s,dist([r for r in pet if r['style_name']==s],LN))
regflare=[r for r in pet if 'lare' in r['style_name'] and 'Short' not in r['style_name']]
print('petite all regular flares',dist(regflare,LN))
glen={p['style_sku']:p['garment_length'] for p in P}
print(Counter((p['title'],p['garment_length']) for p in P if 'lare' in p['title']))
regflare2=[r for r in pet if 'lare' in r['style_name'] and glen.get(r['style_sku'])=='regular']
print('petite regular-length flares (garment_length)',dist(regflare2,LN), Counter(r['style_name'] for r in regflare2))
# tall
tall=[r for r in R if r['height'] in HO[3:]+['6ft4+(193cm)']]
tall2=[r for r in R if r['height'] in HO[3:]]
for T,lab in [(tall,'tall incl 6ft4'),(tall2,'tall 5ft8-6ft3')]:
    print(lab,'Vital Tall',dist([r for r in T if r['style_name']=='Vital Seamless Tall Leggings'],LN),'Vital Regular',dist([r for r in T if r['style_name']=='Vital Regular Leggings'],LN),'scrunch',dist([r for r in T if r['segment']=='scrunch'],LN))
print(Counter(r['height'] for r in R))
