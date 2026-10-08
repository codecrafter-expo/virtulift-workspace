import csv, sys, json, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = list(csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8')))
P = list(csv.DictReader(open(BASE + r'\output\leggings_womens\csv\products.csv', encoding='utf-8-sig')))

def f(x):
    try: return float(x)
    except: return None
def mean(xs):
    xs = [x for x in xs if x is not None]
    return (round(sum(xs)/len(xs), 2), len(xs)) if xs else (None, 0)
def dist(rows, col):
    c = Counter(r[col] for r in rows if r[col] in ('1','2','3'))
    n = sum(c.values())
    return n, {k: round(100*c[k]/n, 1) if n else None for k in '123'}

HORDER = ['<5ft (152cm)', '5ft-5ft3 (153cm-162cm)', '5ft4-5ft7 (163cm-172cm)', '5ft8-5ft11 (173cm - 182cm)', '6ft-6ft3 (183cm-192)', '6ft4+(193cm)']
glen = {}
for p in P: glen.setdefault(p['style_sku'], p['garment_length'])
flare = lambda r: bool(re.search(r'flare', r['style_name'], re.I))
def lencat(r):
    s = r['style_sku']; g = glen.get(s, '')
    if g in ('short','tall','crop'): return g
    if flare(r): return 'flared-regular'
    if re.search(r'straight', r['style_name'], re.I): return 'straight-regular'
    return 'skinny-regular'

print('=== LENGTH BY HEIGHT (all) ===')
for h in HORDER + ['']:
    rs = [r for r in R if r['height'] == h]
    n, d = dist(rs, 'length_1short_2spot_3long')
    ls = [f(r['stars']) for r in rs if r['length_1short_2spot_3long'] in '13' and r['length_1short_2spot_3long']]
    print(h or 'blank', len(rs), n, d)
# grouped petite <5'4, avg 5'4-5'7, tall 5'8+
grp = {'petite(<5ft4)': HORDER[:2], 'average(5ft4-5ft7)': [HORDER[2]], 'tall(5ft8+)': HORDER[3:]}
print('\n=== LENGTH BY HEIGHT GROUP x length category ===')
for g, hs in grp.items():
    rs = [r for r in R if r['height'] in hs]
    print(g, len(rs), dist(rs, 'length_1short_2spot_3long'))
    for lc in ['skinny-regular','flared-regular','straight-regular','short','tall','crop']:
        rr = [r for r in rs if lencat(r) == lc]
        n, d = dist(rr, 'length_1short_2spot_3long')
        if n: print('    ', lc, n, d)
print('\n=== LENGTH by height group x segment ===')
for g, hs in grp.items():
    for seg in ['scrunch','seamless','cut-and-sew']:
        rr=[r for r in R if r['height'] in hs and r['segment']==seg]
        print(g, seg, dist(rr,'length_1short_2spot_3long'))
print('\n=== LENGTH by height group x top styles ===')
for s in ['B1A2B','B7A3L','B2A1B','B1A2Q','B6A9C','B7A4E','B3C6K','B4A6Q','B2C7T','B4B8H','B7A4N','B3C4P','B3C8S','B4B8F','B4B7Y','B9A9I','B4C1S','B1A1U']:
    out=[]
    for g, hs in grp.items():
        rr=[r for r in R if r['height'] in hs and r['style_sku']==s]
        n,d=dist(rr,'length_1short_2spot_3long')
        out.append((g, n, d['1'], d['3']))
    print(s, [r['style_name'] for r in R if r['style_sku']==s][0], out)

# stars when length off by height group
print('\n=== STARS by length outcome within height group ===')
for g, hs in grp.items():
    for v in '123':
        rr=[f(r['stars']) for r in R if r['height'] in hs and r['length_1short_2spot_3long']==v]
        print(g, v, mean(rr))

print('\n=== SIZING BY USUAL SIZE ===')
for us in ['XXS','XS','S','M','L','XL','XXL','XXXL','']:
    rs=[r for r in R if r['usual_size']==us]
    n,d=dist(rs,'sizing_1tight_2tts_3loose')
    print(us or 'blank', len(rs), n, d, 'sq', mean([f(r['squat_proof_1to5']) for r in rs]), 'comf', mean([f(r['comfort_1to5']) for r in rs]), 'stars', mean([f(r['stars']) for r in rs]), 'len', dist(rs,'length_1short_2spot_3long'))
# grouped
for lab, g in [('XXS-S',['XXS','XS','S']),('M',['M']),('L+',['L','XL','XXL','XXXL']),('XL+',['XL','XXL','XXXL'])]:
    rs=[r for r in R if r['usual_size'] in g]
    print(lab, len(rs), dist(rs,'sizing_1tight_2tts_3loose'), 'sq', mean([f(r['squat_proof_1to5']) for r in rs]), 'comf', mean([f(r['comfort_1to5']) for r in rs]), 'stars', mean([f(r['stars']) for r in rs]))
    for seg in ['scrunch','seamless','cut-and-sew']:
        rr=[r for r in rs if r['segment']==seg]
        print('    ', seg, dist(rr,'sizing_1tight_2tts_3loose'), 'sq', mean([f(r['squat_proof_1to5']) for r in rr]))

BT = ['Slim/Athletic','Hourglass','Curvy','Shoulders narrower than hips','Hips narrower than shoulders','Very Muscular','Rounded Torso','']
print('\n=== BODY TYPE: sizing, squat, comfort, stars ===')
for b in BT:
    rs=[r for r in R if r['body_type']==b]
    sq=[f(r['squat_proof_1to5']) for r in rs]
    sqn=[x for x in sq if x is not None]
    low=round(100*sum(1 for x in sqn if x<=2)/len(sqn),1) if sqn else None
    cm=[f(r['comfort_1to5']) for r in rs]; cmn=[x for x in cm if x is not None]
    lowc=round(100*sum(1 for x in cmn if x<=3)/len(cmn),1) if cmn else None
    print(b or 'blank', len(rs), 'sizing', dist(rs,'sizing_1tight_2tts_3loose'), 'len', dist(rs,'length_1short_2spot_3long'), 'sq', mean(sq), 'sq<=2%', low, 'comf', mean(cm), 'comf<=3%', lowc, 'conf', mean([f(r['confidence_1to5']) for r in rs]), 'rom', mean([f(r['range_of_movement_1to5']) for r in rs]), 'stars', mean([f(r['stars']) for r in rs]))
print('\n=== BODY TYPE x segment squat-proof ===')
for b in BT[:-1]:
    out=[]
    for seg in ['scrunch','seamless','cut-and-sew']:
        rr=[r for r in R if r['body_type']==b and r['segment']==seg]
        out.append((seg, mean([f(r['squat_proof_1to5']) for r in rr]), mean([f(r['comfort_1to5']) for r in rr])))
    print(b, out)

print('\n=== SQUAT/COMFORT by sizing outcome ===')
for v in '123':
    rs=[r for r in R if r['sizing_1tight_2tts_3loose']==v]
    sq=[f(r['squat_proof_1to5']) for r in rs]; sqn=[x for x in sq if x is not None]
    print(v, len(rs), 'sq', mean(sq), 'sq<=2%', round(100*sum(1 for x in sqn if x<=2)/len(sqn),1), 'comf', mean([f(r['comfort_1to5']) for r in rs]), 'conf', mean([f(r['confidence_1to5']) for r in rs]), 'qual', mean([f(r['quality_1to5']) for r in rs]))

print('\n=== AGE ===')
for a in ['17 or under','18 - 24','25 - 34','35 - 44','45 - 54','55 - 64','65 or over']:
    rs=[r for r in R if r['age']==a]
    print(a, len(rs), dist(rs,'sizing_1tight_2tts_3loose'), dist(rs,'length_1short_2spot_3long'), 'sq', mean([f(r['squat_proof_1to5']) for r in rs]), 'comf', mean([f(r['comfort_1to5']) for r in rs]), 'stars', mean([f(r['stars']) for r in rs]))

print('\n=== HEIGHT x sizing ===')
for h in HORDER:
    rs=[r for r in R if r['height']==h]
    print(h, dist(rs,'sizing_1tight_2tts_3loose'), 'stars', mean([f(r['stars']) for r in rs]))

# coverage of context fields
print('\ncoverage: height', sum(1 for r in R if r['height']), 'usual_size', sum(1 for r in R if r['usual_size']), 'body_type', sum(1 for r in R if r['body_type']), 'age', sum(1 for r in R if r['age']))
