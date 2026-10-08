import sys, csv, random
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('review_insights/data/seamless_positive_4_5.csv', encoding='utf-8')))
random.seed(7)
long = [r for r in rows if len(r['text'])>300]
print(len(long))
for r in random.sample(long, 60):
    print(r['review_id'], r['style_name'][:18], r['stars'], '|', r['title'], '|', r['text'].replace('\n',' ')[:700])
