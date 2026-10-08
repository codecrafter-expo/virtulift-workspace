import csv, sys, json, re, random
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = {r['review_id']: r for r in csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8'))}
H = json.load(open(BASE + r'\_agent_scratch\fit-sizing\hits.json'))
key = sys.argv[1]; n = int(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
ids = H[key]
random.seed(seed)
for i in random.sample(ids, min(n, len(ids))):
    r = R[i]
    print(f"[{i}] {r['style_name']} | {r['stars']}* | siz {r['sizing_1tight_2tts_3loose']} len {r['length_1short_2spot_3long']} | h {r['height'][:9]} us {r['usual_size']} bt {r['body_type']} :: {(r['title']+' / '+r['text'])[:330]}")
