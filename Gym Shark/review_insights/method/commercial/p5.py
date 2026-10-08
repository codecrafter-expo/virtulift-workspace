import csv,sys,json,collections,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
exec(open('_agent_scratch/commercial/p4.py',encoding='utf-8').read().split('# price clusters')[0])
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
QS={s['style_sku']:s for s in q['by_style']}
sty=collections.defaultdict(list)
for r in P: sty[r['style_sku']].append(r)
rows=[]
for s,g in sty.items():
    d=dict(sku=s,name=g[0]['title'],seg=QS[s]['segment'],n_col=len(g),full=max(r['full'] for r in g),cur_min=min(r['p'] for r in g),
      star=f(g[0]['bv_average_rating_all_locales']),cnt=int(f(g[0]['bv_review_count_all_locales']) or 0),en_n=QS[s]['n'],en_stars=QS[s].get('avg_stars'),rec=QS[s].get('pct_recommend'),
      pop=mean([f(r['popularity']) for r in g]),stk=mean([f(r['percent_in_stock']) for r in g]),core=mean([f(r['percent_in_stock_core_sizes']) for r in g]),
      inv=sum(int(f(r['total_inventory']) or 0) for r in g),
      bestpos=min([int(r['position']) for r in g if r['position']] or [999]),
      n_default=sum(r['in_default_collection_view']=='True' for r in g),
      n_sale=sum(r['sale'] for r in g),n_new=sum(r['labels']=='new' for r in g),
      seasons=sorted(set(r['season'] for r in g)),scrunch=any('bum-scrunch' in r['features'] for r in g), range=g[0]['range_collection'],
      created=min(r['created_at'] for r in g)[:7])
    rows.append(d)
json.dump(rows,open('_agent_scratch/commercial/styles.json','w',encoding='utf-8'),indent=0)
rows.sort(key=lambda d:d['bestpos'])
print(f"{'sku':6}{'name':38}{'seg':9}{'col':>4}{'full':>5}{'cur':>6}{'star':>6}{'cnt':>6}{'rec':>6}{'pop':>6}{'stk':>6}{'core':>6}{'inv':>7}{'pos':>5}{'dflt':>5}{'sale':>5}{'new':>4} seasons")
for d in rows:
    print(f"{d['sku']:6}{d['name'][:37]:38}{d['seg'][:8]:9}{d['n_col']:>4}{d['full']:>5}{d['cur_min']:>6}{str(round(d['star'],2) if d['star'] else None):>6}{d['cnt']:>6}{str(d['rec']):>6}{d['pop']:>6}{d['stk']:>6}{d['core']:>6}{d['inv']:>7}{d['bestpos']:>5}{d['n_default']:>5}{d['n_sale']:>5}{d['n_new']:>4} {','.join(d['seasons'])} {d['created']}")
# correlations
for minc in (0,20,50):
    R=[d for d in rows if d['cnt']>=max(minc,1)]
    print('min ratings',minc,'styles',len(R),'price~star',spearman([d['full'] for d in R],[d['star'] for d in R]),'price~pop',spearman([d['full'] for d in R],[d['pop'] for d in R]),'star~pop',spearman([d['star'] for d in R],[d['pop'] for d in R]),'cnt~pop',spearman([d['cnt'] for d in R],[d['pop'] for d in R]),'star~bestpos',spearman([d['star'] for d in R],[d['bestpos'] for d in R]), 'pop~bestpos',spearman([d['pop'] for d in R],[d['bestpos'] for d in R]))
# product-level (non sale, default view)
D=[r for r in P if r['in_default_collection_view']=='True']
print('product default view n',len(D),'pop~position',spearman([f(r['popularity']) for r in D],[int(r['position']) for r in D]),'star~position',spearman([f(r['star_rating']) for r in D],[int(r['position']) for r in D]),'price~position',spearman([r['full'] for r in D],[int(r['position']) for r in D]), 'stock~position', spearman([f(r['percent_in_stock']) for r in D],[int(r['position']) for r in D]))
N=[r for r in P if not r['sale']]
print('nonsale products',len(N),'price~pop',spearman([r['p'] for r in N],[f(r['popularity']) for r in N]),'star~pop',spearman([f(r['star_rating']) for r in N],[f(r['popularity']) for r in N]))
