import csv, sys, json, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = list(csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8')))
P = list(csv.DictReader(open(BASE + r'\output\leggings_womens\csv\products.csv', encoding='utf-8-sig')))
N = len(R)
print('N', N)

def f(x):
    try: return float(x)
    except: return None

def mean(xs):
    xs = [x for x in xs if x is not None]
    return (round(sum(xs)/len(xs), 3), len(xs)) if xs else (None, 0)

def dist(rows, col):
    c = Counter(r[col] for r in rows if r[col] in ('1','2','3'))
    n = sum(c.values())
    return n, {k: round(100*c[k]/n, 1) if n else None for k in '123'}, c

# overall
print('sizing', dist(R, 'sizing_1tight_2tts_3loose'))
print('length', dist(R, 'length_1short_2spot_3long'))

# style attributes
style_attr = {}
for p in P:
    s = p['style_sku']
    if s not in style_attr:
        style_attr[s] = dict(title=p['title'], glen=p['garment_length'], comp=p['fabric_compression'], stretch=p['fabric_stretch'], seam=p['seam_type'], sf=p['size_and_fit'], review_family=p['review_family'], price=p['price'])
print('review style_skus', Counter(r['style_sku'] for r in R).most_common(60))
print('styles with reviews not in products', set(r['style_sku'] for r in R) - set(style_attr))

# by style sizing
print('\n=== SIZING BY STYLE (n sizing>=40) ===')
by_style = defaultdict(list)
for r in R: by_style[r['style_sku']].append(r)
rows = []
for s, rs in by_style.items():
    n, d, c = dist(rs, 'sizing_1tight_2tts_3loose')
    nl, dl, cl = dist(rs, 'length_1short_2spot_3long')
    st = mean([f(r['stars']) for r in rs])
    rows.append((s, rs[0]['style_name'], rs[0]['segment'], len(rs), n, d['1'], d['2'], d['3'], c['1'], c['3'], nl, dl['1'], dl['3'], st[0], style_attr.get(s, {}).get('comp'), style_attr.get(s, {}).get('glen')))
rows.sort(key=lambda x: -(x[5] or 0) if x[4] >= 40 else 999)
for x in rows:
    if x[4] >= 40: print(x)
print('--- small n styles')
for x in rows:
    if x[4] < 40: print(x)

# stars by sizing / length outcome
print('\n=== STARS BY SIZING OUTCOME ===')
for col, lab in [('sizing_1tight_2tts_3loose', 'sizing'), ('length_1short_2spot_3long', 'length')]:
    for v in ['1','2','3','']:
        rs = [r for r in R if r[col] == v]
        st = [f(r['stars']) for r in rs]
        rec = [r for r in rs if r['recommends'] in ('True','False','true','false','1','0','yes','no','Yes','No')]
        p45 = round(100*sum(1 for x in st if x and x >= 4)/len(st), 1)
        p12 = round(100*sum(1 for x in st if x and x <= 2)/len(st), 1)
        print(lab, v or 'blank', len(rs), mean(st), 'pct45', p45, 'pct12', p12, 'rec', Counter(r['recommends'] for r in rs).most_common(4))
# combined: both TTS & spot on vs any issue
both_ok = [r for r in R if r['sizing_1tight_2tts_3loose']=='2' and r['length_1short_2spot_3long']=='2']
any_issue = [r for r in R if (r['sizing_1tight_2tts_3loose'] in ('1','3')) or (r['length_1short_2spot_3long'] in ('1','3'))]
rated = [r for r in R if r['sizing_1tight_2tts_3loose'] in ('1','2','3') and r['length_1short_2spot_3long'] in ('1','2','3')]
anyiss_rated = [r for r in rated if r['sizing_1tight_2tts_3loose']!='2' or r['length_1short_2spot_3long']!='2']
print('both ok', len(both_ok), mean([f(r['stars']) for r in both_ok]))
print('any issue (either rated off)', len(any_issue), mean([f(r['stars']) for r in any_issue]))
print('rated both', len(rated), 'any issue among', len(anyiss_rated), round(100*len(anyiss_rated)/len(rated),1))

# segment x sizing stars
print('\n=== SEGMENT x SIZING ===')
for seg in ['scrunch','seamless','cut-and-sew']:
    rs = [r for r in R if r['segment']==seg]
    print(seg, len(rs), dist(rs,'sizing_1tight_2tts_3loose')[:2], dist(rs,'length_1short_2spot_3long')[:2])
    for v in '123':
        x=[f(r['stars']) for r in rs if r['sizing_1tight_2tts_3loose']==v]
        print('   sizing', v, mean(x))
