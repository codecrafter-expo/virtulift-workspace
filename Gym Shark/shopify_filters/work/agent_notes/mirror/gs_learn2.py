import csv, json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('output/leggings_womens/csv/products.csv', encoding='utf-8-sig')))
def split(v): return [x.strip() for x in v.split('|') if x.strip()]
for col in ['product_type_filters','filter_features','filter_fit','filter_garmentRise','filter_activities','filter_range','garment_length','leg_length_options','fabric_feature_pockets','fabric_feature_scrunch','seam_type','segmentation','subcategory','filter_garmentLength','fabric_sweatManagement','fabric_breathability','fabric_fabricWeight','fabric_feature_activity']:
    c = collections.Counter()
    titles = collections.defaultdict(set)
    for r in rows:
        for v in split(r[col]) or ['<empty>']:
            c[v]+=1; titles[v].add(r['title'])
    print('==', col)
    for v,n in c.most_common():
        t = sorted(titles[v])
        print(f'  {v!r}: {n} products, {len(t)} titles: {t[:12]}')
