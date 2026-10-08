import csv,sys,json,collections
sys.stdout.reconfigure(encoding='utf-8')
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
bs=q['by_style']
print(bs[0].keys())
bs=sorted(bs,key=lambda s:-s['n'])
print(f"{'sku':6} {'name':45} {'seg':11} {'cols':>4} {'pmin':>5} {'pmax':>5} {'pop':>5} {'stk':>5} {'n':>5} {'stars':>5} {'45':>5} {'rec':>5} def")
for s in bs:
    print(f"{s['style_sku']:6} {s['style_name'][:45]:45} {s['segment']:11} {s['colours_in_dataset']:>4} {s['price_min']:>5} {s['price_max']:>5} {s['avg_popularity']:>5} {s['avg_pct_in_stock']:>5} {s['n']:>5} {str(s['avg_stars']):>5} {str(s['pct_4_5']):>5} {str(s['pct_recommend']):>5} {s['in_default_view']} {s['price_band']} {s['range']}")
print(json.dumps(q['by_price_band'],indent=0)[:3000])
print(json.dumps(q['by_canonical_colour_reviewed']))
