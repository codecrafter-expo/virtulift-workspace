import json,sys,csv
sys.stdout.reconfigure(encoding='utf-8')
d=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
for s in d['by_style']:
    print(s['style_sku'], s['style_name'], s['segment'], s['range'], 'col',s['colours_in_dataset'], 'p',s['price_min'],s['price_max'],s['price_band'],'pop',s['avg_popularity'],'stk',s['avg_pct_in_stock'],s.get('fabric'),'dv',s.get('in_default_view'),'n',s.get('n'),s.get('avg_stars'),s.get('pct_4_5'),s.get('pct_recommend'),'siz',s.get('sizing_pct'),'len',s.get('length_pct'))
print(json.dumps(d['by_price_band'],indent=0)[:3000])
print(json.dumps(d['by_canonical_colour_reviewed'],indent=0)[:3000])
print(json.dumps(d['dataset_colour_popularity'],indent=0)[:3000])
print([k for k in d['by_style'][0].keys()])
