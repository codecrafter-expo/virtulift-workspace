import sys, json
sys.stdout.reconfigure(encoding='utf-8')
q = json.load(open('review_insights/data/quant_summary.json', encoding='utf-8'))
print(q.keys())
print(json.dumps(q['overall'], indent=1)[:2000])
print(json.dumps(q['by_segment'], indent=1)[:4000])
bs = q['by_style']
print(type(bs))
items = bs.items() if isinstance(bs, dict) else enumerate(bs)
for k,v in items:
    s = json.dumps(v)
    if 'seamless' in s.lower() and ('"segment": "seamless"' in s):
        print(k, json.dumps(v, indent=0)[:1500]); print('---')
