import csv,sys,re
sys.stdout.reconfigure(encoding='utf-8')
rows=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
seen=set()
pats={'quick':r'quick[- ]dr','wick':r'wick','adjust':r'adjust|drawcord|drawstring','light':r'lightweight|light-weight','pocket':r'pocket','squat':r'squat','dance':r'danc','hik':r'hik|outdoor|walk','yoga':r'yoga|pilates','gym':r'\bgym\b|workout|training','casual':r'casual|everyday|errand|lounge|rest day'}
for r in rows:
    if r['title'] in seen: continue
    seen.add(r['title'])
    txt=' '.join([r['description_intro'],r['description_intro_bullets'],r['size_and_fit'],r['description_text'],r['feature_cards'],r['designed_for']])
    hits=[]
    for k,p in pats.items():
        for mm in re.finditer(p,txt,re.I):
            s=max(0,mm.start()-50); hits.append(f"{k}:{txt[s:mm.end()+50]!r}")
            break
    print(f"== {r['title']} | F={r['filter_features']} | A={r['filter_activities']} | PT={r['product_type_filters']}")
    for h in hits:
        if h.split(':')[0] in ('quick','adjust','dance','hik','casual','light'): print('    ',h[:170])
