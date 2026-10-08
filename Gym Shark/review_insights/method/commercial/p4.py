import csv,sys,json,collections,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
def f(x):
    try: return float(x)
    except: return None
def mean(l):
    l=[x for x in l if x is not None]; return round(sum(l)/len(l),2) if l else None
def spearman(x,y):
    pairs=[(a,b) for a,b in zip(x,y) if a is not None and b is not None]
    n=len(pairs)
    def rank(v):
        s=sorted(range(n),key=lambda i:v[i]); r=[0]*n; i=0
        while i<n:
            j=i
            while j+1<n and v[s[j+1]]==v[s[i]]: j+=1
            for k in range(i,j+1): r[s[k]]=(i+j)/2+1
            i=j+1
        return r
    a=rank([p[0] for p in pairs]); b=rank([p[1] for p in pairs])
    ma=sum(a)/n; mb=sum(b)/n
    cov=sum((a[i]-ma)*(b[i]-mb) for i in range(n)); va=sum((x-ma)**2 for x in a); vb=sum((x-mb)**2 for x in b)
    return round(cov/(va*vb)**.5,3), n
for r in P:
    r['full']=f(r['compare_at_price']) or f(r['price']); r['p']=f(r['price'])
    r['sale']=r['labels']=='sale'
# price clusters
print('current price counts', collections.Counter(r['p'] for r in P).most_common())
print('full price counts', sorted(collections.Counter(r['full'] for r in P).items()))
fp=[r['full'] for r in P]; print('full median',st.median(fp),'mean',mean(fp))
nonsale=[r for r in P if not r['sale']]
print('non-sale n',len(nonsale),'price counts',sorted(collections.Counter(r['p'] for r in nonsale).items()), 'median',st.median([r['p'] for r in nonsale]))
bands=collections.Counter()
for r in nonsale:
    p=r['p']; b='<40' if p<40 else '40-49' if p<50 else '50-59' if p<60 else '60-64' if p<=64 else '>64'
    bands[b]+=1
print('nonsale bands',bands)
print('sale current price median',st.median([r['p'] for r in P if r['sale']]))
# sale stats
S=[r for r in P if r['sale']]; N=[r for r in P if not r['sale']]
for name,g in [('sale',S),('nonsale',N)]:
    print(name,len(g),'star(prod-level)',mean([f(r['star_rating']) for r in g]),'pctstock',mean([f(r['percent_in_stock']) for r in g]),'core',mean([f(r['percent_in_stock_core_sizes']) for r in g]),'pop',mean([f(r['popularity']) for r in g]),'season',collections.Counter(r['season'] for r in g).most_common(), 'default view',sum(r['in_default_collection_view']=='True' for r in g))
    print('  disc',collections.Counter(r['discount_percentage'] for r in g), 'stock<=28', sum(f(r['percent_in_stock'])<=28 for r in g), 'core0', sum(f(r['percent_in_stock_core_sizes'])==0 for r in g), 'star<3.5', sum((f(r['star_rating']) or 5)<3.5 for r in g))
    print('  canon',collections.Counter(r['canonical_colour'] for r in g).most_common())
# old season def: season not in ss26/aw26
for name,g in [('sale',S),('nonsale',N)]:
    old=sum(r['season'] not in ('ss26','aw26') for r in g); print(name,'old season (pre-ss26)',old,len(g))
# sizes in stock for sale
print(collections.Counter(r['sizes_in_stock'] for r in S).most_common())
print(collections.Counter(r['sizes_in_stock'] for r in N).most_common(6))
# style level sale share
sty=collections.defaultdict(list)
for r in P: sty[r['style_sku']].append(r)
print()
for s,g in sty.items():
    ns=sum(r['sale'] for r in g)
    if ns: print('STYLE with sale',s,g[0]['title'],f'{ns}/{len(g)}','star',g[0]['star_rating'][:4],'cnt',g[0]['rating_count'],'seasons',sorted(set(r['season'] for r in g)))
