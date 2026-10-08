import csv, json, sys, collections, re
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('output/leggings_womens/csv/products.csv', encoding='utf-8-sig')))
def split(v): return [x.strip() for x in v.split('|') if x.strip()]
by = collections.defaultdict(list)
for r in rows: by[r['title']].append(r)
for t, rs in sorted(by.items()):
    def u(col):
        c = collections.Counter()
        for r in rs:
            c[' | '.join(split(r[col])) or '-'] += 1
        return dict(c)
    r0 = rs[0]
    txt = (r0['description_text'] + ' ' + r0['designed_for'] + ' ' + r0['feature_cards']).lower()
    kw = [k for k in ['squat proof','squat-proof','scrunch','pocket','reflective','drawstring','adjustable','sweat','wick','breathab','lightweight','seamless','yoga','pilates','run','studio','lift','hybrid','high-waisted','high waisted','mid rise','mid-rise','flare','petite','tall','inseam'] if k in txt]
    print(f'### {t} (n={len(rs)})')
    print('  PT:', u('product_type_filters'))
    print('  FEAT:', u('filter_features'), 'FIT:', u('filter_fit'), 'RISE:', u('filter_garmentRise'))
    print('  ACT:', u('filter_activities'), 'RANGE:', u('filter_range'), 'SEG:', u('segmentation'), 'LEN:', u('garment_length'))
    print('  DESIGNED_FOR:', r0['designed_for'][:250])
    print('  SIZE_FIT:', r0['size_and_fit'][:150])
    print('  CARDS:', r0['feature_cards'][:300])
    print('  KW:', kw)
