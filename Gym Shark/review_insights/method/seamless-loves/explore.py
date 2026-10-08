import sys, csv, json, collections
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('review_insights/data/seamless_positive_4_5.csv', encoding='utf-8')))
print(len(rows))
c = collections.Counter(r['style_name'] for r in rows)
for k,v in c.most_common(): print(v, k, collections.Counter(x['range'] for x in rows if x['style_name']==k).most_common(2))
print(collections.Counter(r['stars'] for r in rows))
print(collections.Counter(r['range'] for r in rows).most_common())
empty = sum(1 for r in rows if not (r['text'] or '').strip())
print('empty text', empty)
import statistics
print('median len', statistics.median(len(r['text']) for r in rows))
