import csv, sys, json, re
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = list(csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8')))
def f(x):
    try: return float(x)
    except: return None
def mean(xs):
    xs = [x for x in xs if x is not None]
    return (round(sum(xs)/len(xs), 2), len(xs)) if xs else (None, 0)

# form version check
print('=== form version: body_type filled vs blank by year ===')
yr = defaultdict(Counter)
for r in R:
    y = r['date'][:4]
    yr[y]['n'] += 1
    yr[y]['bt'] += bool(r['body_type'])
    yr[y]['rom'] += bool(r['range_of_movement_1to5'])
    yr[y]['sq'] += bool(r['squat_proof_1to5'])
    yr[y]['siz'] += bool(r['sizing_1tight_2tts_3loose'])
    yr[y]['ht'] += bool(r['height'])
for y in sorted(yr): print(y, dict(yr[y]))

# squat-proof within-style by body type (style-adjusted delta)
print('\n=== style-adjusted squat/comfort delta by body type (reviews with body_type) ===')
bt_rows = [r for r in R if r['body_type']]
style_mean = defaultdict(lambda: defaultdict(list))
for r in bt_rows:
    for c in ['squat_proof_1to5','comfort_1to5','stars','confidence_1to5']:
        v = f(r[c])
        if v is not None: style_mean[r['style_sku']][c].append(v)
sm = {s: {c: sum(v)/len(v) for c, v in d.items()} for s, d in style_mean.items()}
delta = defaultdict(lambda: defaultdict(list))
for r in bt_rows:
    for c in ['squat_proof_1to5','comfort_1to5','stars','confidence_1to5']:
        v = f(r[c])
        if v is not None: delta[r['body_type']][c].append(v - sm[r['style_sku']][c])
for b, d in delta.items():
    print(b, {c: (round(sum(v)/len(v), 3), len(v)) for c, v in d.items()})

# body type within the top styles
print('\n=== squat-proof & comfort by body type within top styles ===')
for s in ['B1A2B','B7A3L','B2A1B','B1A2Q','B6A9C','B7A4E']:
    rs = [r for r in bt_rows if r['style_sku']==s]
    out = []
    for b in ['Slim/Athletic','Hourglass','Curvy','Shoulders narrower than hips','Hips narrower than shoulders','Very Muscular']:
        rr = [r for r in rs if r['body_type']==b]
        sq = [f(r['squat_proof_1to5']) for r in rr]; sqn=[x for x in sq if x is not None]
        out.append((b[:12], mean(sq), round(100*sum(1 for x in sqn if x<=2)/len(sqn)) if sqn else None, mean([f(r['comfort_1to5']) for r in rr])))
    print(s, out)

# squat by usual size within style (adjusted)
print('\n=== style-adjusted squat delta by usual size ===')
us_rows=[r for r in R if r['usual_size'] and f(r['squat_proof_1to5']) is not None]
smu=defaultdict(list)
for r in us_rows: smu[r['style_sku']].append(f(r['squat_proof_1to5']))
smu={s: sum(v)/len(v) for s,v in smu.items()}
du=defaultdict(list)
for r in us_rows: du[r['usual_size']].append(f(r['squat_proof_1to5'])-smu[r['style_sku']])
for k in ['XXS','XS','S','M','L','XL','XXL','XXXL']:
    v=du[k]; print(k, round(sum(v)/len(v),3), len(v))
# blank-bt squat is style mix?
print('\nblank body type share per style (top):')
for s in ['B1A2B','B7A3L','B2A1B','B1A2Q','B6A9C','B7A4E','B3C6K','B4A6Q']:
    rs=[r for r in R if r['style_sku']==s]
    bl=[r for r in rs if not r['body_type']]; fl=[r for r in rs if r['body_type']]
    print(s, len(rs), 'blank', len(bl), mean([f(r['squat_proof_1to5']) for r in bl]), 'filled', len(fl), mean([f(r['squat_proof_1to5']) for r in fl]), 'dates blank', min((r['date'] for r in bl), default=''), max((r['date'] for r in bl), default=''), 'filled', min((r['date'] for r in fl), default=''), max((r['date'] for r in fl), default=''))
