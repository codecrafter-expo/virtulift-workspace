import csv,sys,json,collections,re,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/p4.py',encoding='utf-8').read().split('# price clusters')[0])
S=[r for r in P if r['sale']]
print('lowest<price among sale',sum(f(r['lowest_price'])<r['p'] for r in S),len(S), 'min lowest/compare',min(f(r['lowest_price'])/r['full'] for r in S))
print('full 54-64',sum(r['full'] in (54,56,60,64) for r in P))
print('full 50-64',sum(50<=r['full']<=64 for r in P))
vis=[int(r['position']) for r in S if r['position']]; print('visible sale positions',vis,'max pos',max(int(r['position']) for r in P if r['position']))
print('sale pre-ss26',sum(r['season'] not in('ss26','aw26') for r in S))
# scrunch sale prices
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8')); QS={s['style_sku']:s for s in q['by_style']}
sc=[r for r in P if QS[r['style_sku']]['segment']=='scrunch']
print('scrunch products',len(sc),'sale',sorted((r['p'],r['title'][:20]) for r in sc if r['sale']))
print('scrunch nonsale current',sorted(collections.Counter(r['p'] for r in sc if not r['sale']).items()))
pp=[r for r in P if r['canonical_colour'] in ('pink','purple')]
print('pink+purple',len(pp),'sale',sum(r['sale'] for r in pp),'page1',sum(r['site_page_param']=='0' and r['in_default_collection_view']=='True' for r in pp),'current season',sum(r['season'] in ('ss26','aw26') for r in pp))
rev=sum(q['by_style'][i]['n'] for i in range(len(q['by_style'])) if q['by_style'][i]['style_sku'] in ('B1A2B','B7A3L','B2A1B')); print('top3 reviews',rev,round(100*rev/9073,1))
for name,per in [('2-pack',71.95/2),('3-pack',99.95/3),('4-pack',129.95/4),('5-pack',149.95/5),('b2g1 @39.95',39.95*2/3),('b2 for 59',59/2),('b2 for 69',69/2),('b3 for 99',99/3)]: print(name,round(per,2))
