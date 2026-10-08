import csv, sys, json, re, random
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = list(csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8')))
P = list(csv.DictReader(open(BASE + r'\output\leggings_womens\csv\products.csv', encoding='utf-8-sig')))
def f(x):
    try: return float(x)
    except: return None
def pct(a, b): return round(100*a/b, 1) if b else None
# within-style star gap
def within(col, a, b):
    by = defaultdict(lambda: {a: [], b: []})
    for r in R:
        if r[col] in (a, b): by[r['style_sku']][r[col]].append(f(r['stars']))
    num = 0; w = 0
    for s, d in by.items():
        if d[a] and d[b]:
            n = min(len(d[a]), len(d[b]))
            diff = sum(d[a])/len(d[a]) - sum(d[b])/len(d[b])
            num += diff * n; w += n
    return round(num / w, 2)
print('within-style star gap tight-TTS', within('sizing_1tight_2tts_3loose', '1', '2'))
print('within-style star gap loose-TTS', within('sizing_1tight_2tts_3loose', '3', '2'))
print('within-style star gap short-spot', within('length_1short_2spot_3long', '1', '2'))
print('within-style star gap long-spot', within('length_1short_2spot_3long', '3', '2'))
# composition of low-star reviews
both = [r for r in R if r['sizing_1tight_2tts_3loose'] in '123' and r['sizing_1tight_2tts_3loose'] and r['length_1short_2spot_3long'] in '123' and r['length_1short_2spot_3long']]
low = [r for r in both if f(r['stars']) <= 2]; hi = [r for r in both if f(r['stars']) >= 4]
off = lambda r: r['sizing_1tight_2tts_3loose'] != '2' or r['length_1short_2spot_3long'] != '2'
print('1-2 star w/ both ratings', len(low), 'fit/length off', sum(1 for r in low if off(r)), pct(sum(1 for r in low if off(r)), len(low)), 'tight', pct(sum(1 for r in low if r['sizing_1tight_2tts_3loose']=='1'), len(low)))
print('4-5 star', len(hi), 'off', pct(sum(1 for r in hi if off(r)), len(hi)), 'tight', pct(sum(1 for r in hi if r['sizing_1tight_2tts_3loose']=='1'), len(hi)))
# share of all 1-2* reviews that are tight-rated
low_all = [r for r in R if f(r['stars']) <= 2]
print('all 1-2*', len(low_all), 'tight-rated', sum(1 for r in low_all if r['sizing_1tight_2tts_3loose']=='1'), pct(sum(1 for r in low_all if r['sizing_1tight_2tts_3loose']=='1'), len(low_all)))
# model heights
def inches(h):
    m = re.search(r"(\d)\s*['’]\s*(\d{1,2})", h)
    return int(m.group(1))*12 + int(m.group(2)) if m else None
mh = [inches(p['model_height']) for p in P]
mh = [x for x in mh if x]
print('model heights n', len(mh), '>=5ft8', sum(1 for x in mh if x >= 68), pct(sum(1 for x in mh if x >= 68), len(mh)), '<=5ft3', sum(1 for x in mh if x <= 63))
print('model sizes', Counter(p['model_wears_size'] for p in P))
H = [r for r in R if r['height']]
pet = sum(1 for r in H if r['height'] in ('<5ft (152cm)', '5ft-5ft3 (153cm-162cm)'))
tal = sum(1 for r in H if r['height'] in ('5ft8-5ft11 (173cm - 182cm)', '6ft-6ft3 (183cm-192)', '6ft4+(193cm)'))
print('reviewers with height', len(H), 'petite<=5ft3', pet, pct(pet, len(H)), 'tall>=5ft8', tal, pct(tal, len(H)))
US = [r for r in R if r['usual_size']]
print('usual size dist', {k: pct(v, len(US)) for k, v in Counter(r['usual_size'] for r in US).items()})
# products with size-up note in copy
for p in P:
    if re.search(r'siz(e|ing) up|size up|one size up', p['size_and_fit'] + p['description_text'], re.I):
        print('SIZE-UP NOTE', p['style_sku'], p['title'])
# products that mention inseam
print('products w inseam in size_and_fit', len(set(p['style_sku'] for p in P if 'inseam' in p['size_and_fit'].lower())), 'of', len(set(p['style_sku'] for p in P)))
# size run small in XS vs L by style Vital
for s in ['B1A2B','B7A3L','B2A1B','B1A2Q']:
    out = {}
    for us in ['XS','S','M','L','XL']:
        rs = [r for r in R if r['style_sku']==s and r['usual_size']==us and r['sizing_1tight_2tts_3loose']]
        out[us] = (len(rs), pct(sum(1 for r in rs if r['sizing_1tight_2tts_3loose']=='1'), len(rs)))
    print('tight% by usual size', s, out)
# usual size grouped tight % within-style adjusted
for lab, g in [('XXS-XS', ['XXS','XS']), ('S-M', ['S','M']), ('L-XXL', ['L','XL','XXL','XXXL'])]:
    rs=[r for r in R if r['usual_size'] in g and r['sizing_1tight_2tts_3loose']]
    print(lab, len(rs), 'tight', pct(sum(1 for r in rs if r['sizing_1tight_2tts_3loose']=='1'), len(rs)), 'loose', pct(sum(1 for r in rs if r['sizing_1tight_2tts_3loose']=='3'), len(rs)))
