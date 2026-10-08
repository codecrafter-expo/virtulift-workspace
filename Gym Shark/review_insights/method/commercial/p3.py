import csv,sys,json,collections,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
def f(x):
    try: return float(x)
    except: return None
# sale vs default view overlap
c=collections.Counter((r['labels'],r['in_default_collection_view'],r['discount_percentage']) for r in P)
for k,v in sorted(c.items()): print(k,v)
print()
# lowest price vs price
for r in P:
    if f(r['lowest_price']) is not None and f(r['price']) is not None and f(r['lowest_price'])<f(r['price']):
        print('LOWEST<PRICE',r['colour_sku'],r['title'],r['price'],r['compare_at_price'],r['lowest_price'],r['lowest_price_updated_at'],r['labels'])
print()
# products not in default view
for r in P:
    if r['in_default_collection_view']=='False':
        print('HIDDEN',r['colour_sku'],r['title'][:40],r['colour'],r['season'],r['price'],r['compare_at_price'],r['discount_percentage'],r['labels'],'stk',r['percent_in_stock'],r['percent_in_stock_core_sizes'],'inv',r['total_inventory'],'pop',r['popularity'],'rt',r['star_rating'][:4],r['rating_count'],'fit',r['fit'],'disc_pos',r['sort_pos_highest_discount'])
print()
for r in P:
    if r['labels']=='sale' and r['in_default_collection_view']=='True':
        print('SALE-VISIBLE',r['colour_sku'],r['title'][:40],r['colour'],r['season'],r['price'],r['compare_at_price'],r['discount_percentage'],'stk',r['percent_in_stock'],r['percent_in_stock_core_sizes'],'pop',r['popularity'],'rt',r['star_rating'][:4],r['rating_count'],'pos',r['position'])
