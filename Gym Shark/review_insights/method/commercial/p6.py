import csv,sys,json,collections
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/p4.py',encoding='utf-8').read().split('# price clusters')[0])
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
tot_inv=sum(int(f(r['total_inventory']) or 0) for r in P)
print('total inventory',tot_inv)
inv=collections.Counter()
for r in P: inv[r['title']]+=int(f(r['total_inventory']) or 0)
for k,v in inv.most_common(8): print(' ',k,v,round(100*v/tot_inv,1))
# colour assortment
cc=collections.defaultdict(lambda: collections.Counter())
for r in P:
    c=r['canonical_colour']
    cc[c]['products']+=1
    cc[c]['default']+= r['in_default_collection_view']=='True'
    cc[c]['sale']+= r['sale']
    cc[c]['new']+= r['labels']=='new'
    cc[c]['inv']+= int(f(r['total_inventory']) or 0)
    cc[c]['top24']+= bool(r['position']) and int(r['position'])<=24
    cc[c]['aw26']+= r['season']=='aw26'
    cc[c]['ss26']+= r['season']=='ss26'
print('colour products default sale new top24 aw26 ss26 inv inv% pop stock reviewsN stars pct45')
for c,v in sorted(cc.items(),key=lambda x:-x[1]['products']):
    dp=q['dataset_colour_popularity'].get(c,{}); rv=q['by_canonical_colour_reviewed'].get(c,{})
    print(c,v['products'],round(100*v['products']/169,1),v['default'],v['sale'],v['new'],v['top24'],v['aw26'],v['ss26'],v['inv'],round(100*v['inv']/tot_inv,1),dp.get('avg_popularity'),dp.get('avg_pct_in_stock'),rv.get('n'),rv.get('avg_stars'),rv.get('pct_4_5'),rv.get('pct_recommend'))
print(sum(v.get('n',0) for v in q['by_canonical_colour_reviewed'].values()))
# reviews style-adjusted colour
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
print(len(R), R[0].keys())
cmap={r['colour_sku']:r['canonical_colour'] for r in P}
mapped=sum(r['reviewed_colour_sku'] in cmap for r in R); print('reviews mapped to dataset colour sku',mapped)
print(collections.Counter(r['reviewed_colour_sku'][:12] for r in R if r['reviewed_colour_sku'] not in cmap).most_common(5))
