import csv,sys,json,re,statistics
from collections import Counter,defaultdict
sys.stdout.reconfigure(encoding='utf-8')
P=list(csv.DictReader(open('output/leggings_womens/csv/products.csv',encoding='utf-8-sig')))
R=list(csv.DictReader(open('review_insights/data/reviews_all.csv',encoding='utf-8-sig')))
q=json.load(open('review_insights/data/quant_summary.json',encoding='utf-8'))
S={s['style_sku']:s for s in q['by_style']}
bystyle=defaultdict(list)
for p in P: bystyle[p['style_sku']].append(p)
for sku,s in S.items():
    if s['segment']=='scrunch':
        ps=bystyle[sku]
        print(s['style_name'], 'seam', Counter(p['seam_type'] for p in ps), 'feat_seamless',Counter(p['fabric_feature_seamless'] for p in ps), 'scrunch', Counter(p['fabric_feature_scrunch'] for p in ps), 'fabric', s.get('fabric'), 'n', s.get('n'), s.get('avg_stars'))
# scrunch star by construction
def stars(rs): return round(sum(int(r['stars']) for r in rs)/len(rs),3), len(rs)
sc=[r for r in R if r['segment']=='scrunch']
knit={'Vital Sculpt Seamless Legging','Adapt Animal Seamless Leggings','Adapt Camo Seamless Leggings','Relay Seamless High-Rise Leggings','Lift Seamless 2.0 Mid-Rise Leggings','Gymshark x Bratz Leggings'}
cs={'Legacy Logo Leggings','Whitney Regular Legging','Gymshark Power X Leggings','Whitney Regular Flared Legging','Whitney Short Flared Legging','Whitney Mid-High Rise Leggings'}
print('knit6', stars([r for r in sc if r['style_name'] in knit]))
print('knit6+AAL', stars([r for r in sc if r['style_name'] in knit|{'Adapt Animal Leggings'}]))
print('cs', stars([r for r in sc if r['style_name'] in cs]))
print('cs+AAL', stars([r for r in sc if r['style_name'] in cs|{'Adapt Animal Leggings'}]))
print(Counter(r['style_name'] for r in sc))
# style-average (unweighted)
for lab,grp in [('knit6',knit),('knit7',knit|{'Adapt Animal Leggings'}),('cs',cs)]:
    v=[S[k]['avg_stars'] for k in S if S[k]['style_name'] in grp and S[k].get('n')]
    print(lab,'unweighted style mean', round(statistics.mean(v),3))
# multi-buy offers
pm=Counter(p['promotional_messaging'] for p in P); print(pm)
print(Counter(p['labels'] for p in P))
print([ (p['promotion_title'],p['promotion_copy'][:80]) for p in P if re.search(r'buy|bundle|pack|multi|\d for',p['promotion_title']+p['promotion_copy']+p['promotional_messaging'],re.I)][:10])
