import csv, json, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('output/leggings_womens/csv/products.csv', encoding='utf-8-sig')))
print(len(rows), list(rows[0].keys()))
for r in rows[:2]:
    for k,v in r.items():
        print(k, '=>', v[:300])
    print('----')
