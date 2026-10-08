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
SEE = re.compile(r'see[\s-]?(through|thru)|sheer|transparent|not squat[\s-]?proof|isn.?t squat[\s-]?proof|show(s|ed)? (my )?(underwear|everything)', re.I)
SQOK = re.compile(r'(?<!not )(?<!isn.t )squat[\s-]?proof', re.I)
for lab, cond in [('old form (no body_type)', lambda r: not r['body_type']), ('new form (body_type filled)', lambda r: bool(r['body_type']))]:
    rs = [r for r in R if cond(r)]
    print(lab, len(rs))
    for v in '12345':
        rr = [r for r in rs if r['squat_proof_1to5']==v]
        see = sum(1 for r in rr if SEE.search(r['text'] + ' ' + r['title']))
        print('  sq', v, len(rr), 'stars', mean([f(r['stars']) for r in rr]), 'see-through mention %', round(100*see/len(rr),1) if rr else None)
# alternative split by date 2024-10-21
for lab, cond in [('pre 2024-10-21', lambda r: r['date'] < '2024-10-21'), ('post', lambda r: r['date'] >= '2024-10-21')]:
    rs=[r for r in R if cond(r)]
    print(lab, len(rs), 'bt filled', sum(1 for r in rs if r['body_type']), 'rom filled', sum(1 for r in rs if r['range_of_movement_1to5']), 'conf filled', sum(1 for r in rs if r['confidence_1to5']), 'sq', mean([f(r['squat_proof_1to5']) for r in rs]), 'sizing filled', sum(1 for r in rs if r['sizing_1tight_2tts_3loose']))
    for v in '12345':
        rr=[r for r in rs if r['squat_proof_1to5']==v]
        see=sum(1 for r in rr if SEE.search(r['text']+' '+r['title']))
        print('  sq', v, len(rr), 'stars', mean([f(r['stars']) for r in rr]), 'see%', round(100*see/len(rr),1) if rr else None)
# new form post-date without body type
rs=[r for r in R if r['date']>='2024-10-21' and not r['body_type']]
print('post-date blank bt', len(rs), 'sq', mean([f(r['squat_proof_1to5']) for r in rs]))
# Does sizing scale behave consistently between forms? stars by sizing in old vs new
for lab, cond in [('old', lambda r: not r['body_type']), ('new', lambda r: bool(r['body_type']))]:
    rs=[r for r in R if cond(r)]
    for col in ['sizing_1tight_2tts_3loose','length_1short_2spot_3long']:
        c=Counter(r[col] for r in rs if r[col])
        n=sum(c.values())
        print(lab, col, n, {k: round(100*c[k]/n,1) for k in '123'}, {k: mean([f(r['stars']) for r in rs if r[col]==k]) for k in '123'})
