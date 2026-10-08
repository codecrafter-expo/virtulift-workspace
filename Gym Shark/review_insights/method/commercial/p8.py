import csv,sys,json,collections
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/p4.py',encoding='utf-8').read().split('# price clusters')[0])
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
QS={s['style_sku']:s for s in q['by_style']}
for b,v in q['by_price_band'].items(): print(b,{k:v[k] for k in ('styles','n','avg_stars','pct_4_5','pct_recommend','avg_value','avg_quality','avg_popularity')})
print(collections.Counter(r['site_page_param'] for r in P if r['position']))
pg0=[r for r in P if r['site_page_param']=='0' and r['in_default_collection_view']=='True']
print('page0 n',len(pg0))
for name,g in [('page0',pg0),('rest',[r for r in P if r['in_default_collection_view']=='True' and r['site_page_param']!='0'])]:
    print(name,len(g),'new',sum(r['labels']=='new' for r in g),'aw26',sum(r['season']=='aw26' for r in g),'pop',mean([f(r['popularity']) for r in g]),'stk',mean([f(r['percent_in_stock']) for r in g]),'star',mean([f(r['star_rating']) for r in g]),'price',mean([r['full'] for r in g]),'median price',st.median([r['full'] for r in g]),'canon',collections.Counter(r['canonical_colour'] for r in g).most_common(), 'scrunch',sum('bum-scrunch' in r['features'] for r in g),'seamless',sum(r['seam_type']=='seamless' for r in g))
# new label
for name,g in [('new',[r for r in P if r['labels']=='new']),('unlabelled',[r for r in P if r['labels']==''])]:
    print(name,len(g),'pop',mean([f(r['popularity']) for r in g]),'stk',mean([f(r['percent_in_stock']) for r in g]),'avgpos',mean([int(r['position']) for r in g if r['position']]),'price',mean([r['full'] for r in g]),collections.Counter(r['title'] for r in g).most_common(8))
# segment price
seg=collections.defaultdict(list)
for r in P: seg[QS[r['style_sku']]['segment']].append(r)
for s,g in seg.items():
    ns=[r for r in g if not r['sale']]
    print(s,'products',len(g),'styles',len(set(r['style_sku'] for r in g)),'full median',st.median([r['full'] for r in g]),'full min/max',min(r['full'] for r in g),max(r['full'] for r in g),'sale',sum(r['sale'] for r in g),'hidden',sum(r['in_default_collection_view']=='False' for r in g),'pop',mean([f(r['popularity']) for r in g]), 'price counts',sorted(collections.Counter(r['full'] for r in g).items()))
# features bum-scrunch vs segment
print(collections.Counter((QS[r['style_sku']]['segment'],'bum-scrunch' in r['features']) for r in P))
# review year trend
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
for sname in ['Vital Regular Leggings','Everyday Seamless Leggings','Flex High Waisted Leggings','Adapt Fleck Seamless Leggings','Lift Seamless High-Rise Leggings','Legacy Logo Leggings','Whitney Regular Legging']:
    yy=collections.defaultdict(list)
    for r in R:
        if r['style_name']==sname: yy[r['date'][:4]].append(int(r['stars']))
    print(sname,{y:(len(v),round(sum(v)/len(v),2)) for y,v in sorted(yy.items())})
yy=collections.defaultdict(list)
for r in R: yy[r['date'][:4]].append(int(r['stars']))
print('ALL',{y:(len(v),round(sum(v)/len(v),2)) for y,v in sorted(yy.items())})
