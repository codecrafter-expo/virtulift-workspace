import csv,sys,json,collections,re
sys.stdout.reconfigure(encoding='utf-8')
rows=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
seen=set()
for r in rows:
    if r['title'] in seen: continue
    seen.add(r['title'])
    txt=' '.join([r['description_intro'],r['description_intro_bullets'],r['size_and_fit'],r['description_text'],r['feature_cards']]).lower()
    pk='pocket' in txt
    sq='squat' in txt
    sw='wick' in txt
    scr=('scrunch' in txt or 'ruch' in txt)
    sm='seamless' in txt
    print(f"{r['title'][:40]:40} pocketTxt={pk} LWP={'Pockets' in r['product_type_filters']} ffp={r['fabric_feature_pockets']} | squatTxt={sq} SQ={'Squat' in r['product_type_filters']} | wickTxt={sw} SW={'sweat' in r['filter_features']} | scrTxt={scr} BS={'bum' in r['filter_features']} ffs={r['fabric_feature_scrunch']} | smTxt={sm} SM={'seamless' in r['filter_features']} seam_type={r['seam_type']} ffsm={r['fabric_feature_seamless']}")
