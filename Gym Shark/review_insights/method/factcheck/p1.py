import csv,sys,json,re,statistics
from collections import Counter,defaultdict
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
seg={s['style_sku']:s['segment'] for s in q['by_style']}
print('styles in quant',len(q['by_style']), 'with reviews', sum(1 for s in q['by_style'] if s.get('n')), Counter(s['segment'] for s in q['by_style']))
print('scrunch styles', [s['style_name'] for s in q['by_style'] if s['segment']=='scrunch'])
def f(x):
    try: return float(x)
    except: return None
bystyle=defaultdict(list)
for p in P: bystyle[p['style_sku']].append(p)
names={s['style_sku']:s['style_name'] for s in q['by_style']}
for sku in ['B1A2B','B7A3L','B2A1B','B1A2Q','B6A9C','B7A4E','B3C6K','B4A6Q','B3C8S','B3C4P','B4B8C','B4B8E','B6B2K','B6B2M','B7B2N','B6B2Q','B6B2A','B4C1S']:
    ps=bystyle[sku]
    print('\n',sku,names.get(sku),seg.get(sku),'products',len(ps))
    for p in ps:
        print('   ',p['colour'],'| price',p['price'],'cmp',p['compare_at_price'],'disc',p['discount_percentage'],'low',p['lowest_price'],'| default',p['in_default_collection_view'],'onlydisc',p['only_in_discount_sort_view'],'pos',p['position'],'| pop',p['popularity'],'stk',p['percent_in_stock'],'| season',p['season'],'created',p['created_at'][:10],'| promo',p['promotional_messaging'][:60],'| labels',p['labels'])
