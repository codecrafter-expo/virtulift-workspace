import csv,sys,json,re,statistics as st
from collections import Counter,defaultdict
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
QS={s['style_sku']:s for s in q['by_style']}
def f(x):
    try: return float(x)
    except: return None
def spearman(x,y):
    pairs=[(a,b) for a,b in zip(x,y) if a is not None and b is not None]; n=len(pairs)
    def rank(v):
        s=sorted(range(n),key=lambda i:v[i]); r=[0]*n; i=0
        while i<n:
            j=i
            while j+1<n and v[s[j+1]]==v[s[i]]: j+=1
            for k in range(i,j+1): r[s[k]]=(i+j)/2+1
            i=j+1
        return r
    a=rank([p[0] for p in pairs]); b=rank([p[1] for p in pairs]); ma=sum(a)/n; mb=sum(b)/n
    return round(sum((a[i]-ma)*(b[i]-mb) for i in range(n))/(sum((x-ma)**2 for x in a)*sum((x-mb)**2 for x in b))**.5,3),n
def pearson(x,y):
    pairs=[(a,b) for a,b in zip(x,y) if a is not None and b is not None]; n=len(pairs)
    xs=[p[0] for p in pairs]; ys=[p[1] for p in pairs]; mx=st.mean(xs); my=st.mean(ys)
    return round(sum((a-mx)*(b-my) for a,b in pairs)/(sum((a-mx)**2 for a in xs)*sum((b-my)**2 for b in ys))**.5,3),n
for p in P:
    p['full']=f(p['compare_at_price']) or f(p['price']); p['p']=f(p['price']); p['sale']=p['labels']=='sale'
vis=[p for p in P if p['position']]
print('visible',len(vis), 'default view', sum(p['in_default_collection_view']=='True' for p in P))
pos=[int(p['position']) for p in vis]
print('pos~pop',spearman(pos,[f(p['popularity']) for p in vis]),'pos~stock',spearman(pos,[f(p['percent_in_stock']) for p in vis]),'pos~stars',spearman(pos,[f(p['star_rating']) for p in vis]),'pos~inv',spearman(pos,[f(p['total_inventory']) for p in vis]))
S=[s for s in q['by_style'] if s.get('n')]
full={}
for p in P: full[p['style_sku']]=max(full.get(p['style_sku'],0),p['full'])
print('price(full max)~stars pearson',pearson([full[s['style_sku']] for s in S],[s['avg_stars'] for s in S]),'spearman',spearman([full[s['style_sku']] for s in S],[s['avg_stars'] for s in S]))
print('price_min~stars pearson',pearson([s['price_min'] for s in S],[s['avg_stars'] for s in S]),'spearman',spearman([s['price_min'] for s in S],[s['avg_stars'] for s in S]))
S20=[s for s in S if s['n']>=20]
print('n>=20 value~stars', spearman([s['avg_value'] for s in S20],[s['avg_stars'] for s in S20]), pearson([s['avg_value'] for s in S20],[s['avg_stars'] for s in S20]))
print('all value~stars', pearson([s.get('avg_value') for s in S],[s['avg_stars'] for s in S]))
first={}
for p in P:
    d=p['created_at'][:10]
    if p['style_sku'] not in first or d<first[p['style_sku']]: first[p['style_sku']]=d
for lab,cond in [('<=2023',lambda y:y<='2023'),('2024-25',lambda y:y in('2024','2025')),('2026',lambda y:y=='2026')]:
    ss=[s for s in S if cond(first[s['style_sku']][:4])]
    if not ss: continue
    w=sum(s['avg_stars']*s['n'] for s in ss)/sum(s['n'] for s in ss)
    print(lab,'styles',len(ss),'unweighted',round(st.mean(s['avg_stars'] for s in ss),2),'review-weighted',round(w,2))
fr=defaultdict(str)
for r in R:
    if not fr[r['style_sku']] or r['date']<fr[r['style_sku']]: fr[r['style_sku']]=r['date']
for lab,cond in [('<=2023',lambda y:y<='2023'),('2024-25',lambda y:y in('2024','2025')),('2026',lambda y:y=='2026')]:
    ss=[s for s in S if cond(fr[s['style_sku']][:4])]
    if ss: print('by first review',lab,len(ss),round(st.mean(s['avg_stars'] for s in ss),2), round(sum(s['avg_stars']*s['n'] for s in ss)/sum(s['n'] for s in ss),2))
tot_inv=sum(f(p['total_inventory']) or 0 for p in P)
fam=defaultdict(list)
for p in P: fam[p['canonical_colour']].append(p)
page1=[p for p in P if p['site_page_param']=='0' and p['in_default_collection_view']=='True']
print('page1 n',len(page1))
smean=defaultdict(list)
for r in R: smean[r['style_sku']].append(int(r['stars']))
smean={k:st.mean(v) for k,v in smean.items()}
cmap={p['colour_sku'].upper():p['canonical_colour'] for p in P}
dev=defaultdict(list)
for r in R:
    c=cmap.get(r['reviewed_colour_sku'].upper())
    if c: dev[c].append(int(r['stars'])-smean[r['style_sku']])
for c,ps in sorted(fam.items(),key=lambda x:-len(x[1])):
    inv=sum(f(p['total_inventory']) or 0 for p in ps)
    print(c,len(ps),'inv%',round(100*inv/tot_inv,1),'pop',round(st.mean(f(p['popularity']) for p in ps),1),'sale%',round(100*sum(p['sale'] for p in ps)/len(ps),1),'new',sum(p['labels']=='new' for p in ps),'page1',sum(p in page1 for p in ps),'reviews',len(dev[c]),'dev',round(st.mean(dev[c]),2) if dev[c] else None)
pp=[p for p in page1 if p['canonical_colour'] in ('pink','purple')]
print('pink+purple page1',len(pp),round(100*len(pp)/len(page1),1),'new labels total',sum(p['labels']=='new' for p in P),'pp new',sum(p['labels']=='new' for p in P if p['canonical_colour'] in('pink','purple')))
ppall=[p for p in P if p['canonical_colour'] in ('pink','purple')]; print('pp sale', sum(p['sale'] for p in ppall), len(ppall), round(100*sum(p['sale'] for p in ppall)/len(ppall),1))
print('full 54-64 products', sum(54<=p['full']<=64 for p in P), round(100*sum(54<=p['full']<=64 for p in P)/len(P),1))
print('list price (current) 54-64', sum(54<=p['p']<=64 for p in P), round(100*sum(54<=p['p']<=64 for p in P)/len(P),1))
inv38=sum(f(p['total_inventory']) or 0 for p in P if p['p']==38); print('units at current $38',round(100*inv38/tot_inv,1), 'units full 38', round(100*sum(f(p['total_inventory']) or 0 for p in P if p['full']==38)/tot_inv,1))
Sp=[p for p in P if p['sale']]; Np=[p for p in P if not p['sale']]
print('sale',len(Sp),round(100*len(Sp)/len(P),1),'hidden',sum(p['in_default_collection_view']=='False' for p in Sp),'pre-ss26',round(100*sum(p['season'] not in('ss26','aw26') for p in Sp)/len(Sp),1),'stock<=28',round(100*sum(f(p['percent_in_stock'])<=28 for p in Sp)/len(Sp),1))
print('sale avg star',round(st.mean(f(p['star_rating']) for p in Sp if f(p['star_rating'])),2),'nonsale',round(st.mean(f(p['star_rating']) for p in Np if f(p['star_rating'])),2), 'nonsale with rating', sum(1 for p in Np if f(p['star_rating'])))
print('discount pct', Counter(p['discount_percentage'] for p in Sp))
sizes=['XXS','XS','S','M','L','XL','XXL']
for sz in sizes:
    have=[p for p in P if sz in [x.strip() for x in p['sizes_all'].split('|')]]
    oos=[p for p in have if sz in [x.strip() for x in p['sizes_out_of_stock'].split('|')]]
    print(sz,len(have),len(oos),round(100*len(oos)/len(have),1) if have else None)
print('sale sizes in stock',Counter(p['sizes_in_stock'] for p in Sp))
only_small=sum(1 for p in Sp if set(x.strip() for x in p['sizes_in_stock'].split('|') if x.strip())<= {'XXS','XS','S'})
print('sale only XXS-S left',only_small)
print('promo',Counter(p['promotional_messaging'] for p in P), sum(bool(re.search(r'\bbuy \d|bundle|\d-pack|\d for \$',p['description_text']+p['promotion_copy']+p['promotion_title'],re.I)) for p in P))
