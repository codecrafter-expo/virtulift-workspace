import csv,sys,json,collections,re
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/p4.py',encoding='utf-8').read().split('# price clusters')[0])
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
QS={s['style_sku']:s for s in q['by_style']}
tot=sum(int(f(r['total_inventory']) or 0) for r in P)
ip=collections.Counter()
for r in P: ip[r['full']]+=int(f(r['total_inventory']) or 0)
print('inventory by full price',[(k,v,round(100*v/tot,1)) for k,v in sorted(ip.items())])
lt45=sum(v for k,v in ip.items() if k<45); print('units full<45',lt45,round(100*lt45/tot,1))
ipc=collections.Counter()
for r in P: ipc[r['p']]+=int(f(r['total_inventory']) or 0)
lt45=sum(v for k,v in ipc.items() if k<45); print('units current<45',lt45,round(100*lt45/tot,1))
# products share at full price <45
print('products full<45',sum(r['full']<45 for r in P),'nonsale current<45',sum(r['p']<45 for r in P if not r['sale']))
# value vs price style-level
S=[s for s in q['by_style'] if s['n']>=20]
full={}
for r in P: full[r['style_sku']]=max(full.get(r['style_sku'],0),r['full'])
print('styles n>=20',len(S),'price~value',spearman([full[s['style_sku']] for s in S],[s['avg_value'] for s in S]),'price~stars',spearman([full[s['style_sku']] for s in S],[s['avg_stars'] for s in S]),'value~stars',spearman([s['avg_value'] for s in S],[s['avg_stars'] for s in S]),'squat~stars',spearman([s['avg_squat_proof'] for s in S],[s['avg_stars'] for s in S]))
# bundle / multi-buy language in gymshark data
for fn in ['products.csv','content_blocks.csv','collection_page.csv']:
    txt=open('output/leggings_womens/csv/'+fn,encoding='utf-8-sig').read()
    for pat in [r'buy \d', r'bundle', r'multi-?pack', r'\d-pack', r'2 for', r'3 for', r'free shipping', r'afterpay|klarna|clearpay']:
        m=re.findall(pat,txt,re.I); print(fn,pat,len(m))
# Celeste price summary
d=json.load(open('shopify_filters/work/celeste_leggings_products.json',encoding='utf-8'))
act=[p for p in d if p['status']=='ACTIVE']
single=[p for p in act if 'pack' not in p['title'].lower()]
prices=[float(p['price_max']) for p in single]
import statistics as st
print('celeste active',len(act),'single',len(single),'median',st.median(prices),'min',min(prices),'max',max(prices),collections.Counter(prices).most_common())
packs=[(p['title'],p['price_max']) for p in act if 'pack' in p['title'].lower()]; print(packs)
coll=collections.Counter(c for p in act for c in p['collections'] if re.search('buy|for-',c)); print(coll)
print('active with a bundle collection', sum(any(re.search('buy|for-',c) for c in p['collections']) for p in single), len(single))
scr=[float(p['price_max']) for p in single if re.search('scrunch|ultrasculpt|sculpt',p['title'],re.I)]; print('celeste sculpt/scrunch titles',len(scr),st.median(scr),sorted(scr))
