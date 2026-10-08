import sys, csv, random
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('review_insights/data/seamless_positive_4_5.csv', encoding='utf-8')))
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
for r in random.sample(rows, 120):
    print(r['review_id'], r['style_name'][:18], r['stars'], '|', r['title'], '|', r['text'].replace('\n',' ')[:400])
