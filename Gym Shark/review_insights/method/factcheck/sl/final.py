import csv, sys, re, json, io, contextlib, statistics
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\factcheck\sl")
import v2
class _S(io.StringIO):
    def reconfigure(self, **k): pass
with contextlib.redirect_stdout(_S()):
    sys.argv = ['x']
    import booty

FINAL = ['comfort', 'flattering_looks_good', 'fit_true_to_size', 'soft_buttery_feel', 'favourite_best_ever',
         'repurchase_multiple_pairs', 'stretch_compression_support', 'stays_up_high_waist', 'booty_shaping_scrunch_praise',
         'squat_proof_opaque', 'quality_durability', 'colour_love', 'versatile_gym_to_everyday', 'length_options_fit_height',
         'value_worth_price', 'confidence_compliments']

def code(rows):
    out = v2.classify(rows)
    out['booty_shaping_scrunch_praise'] = [r for r in rows if booty.booty_hit(v2.txt(r))]
    out['subtle_scrunch'] = [r for r in rows if re.search(booty.SUBTLE, v2.txt(r))]
    out['bum_scrunch_any_mention'] = [r for r in rows if re.search(booty.BODY, v2.txt(r))]
    out['scrunch_surprise'] = [r for r in rows if re.search(booty.BODY, v2.txt(r)) and re.search(booty.SURPRISE, v2.txt(r))]
    return out

files = {'scrunch_pos': 'scrunch_positive_4_5.csv', 'seamless_pos': 'seamless_positive_4_5.csv', 'cutsew_pos': 'cut-and-sew_positive_4_5.csv'}
data = {k: v2.load(f) for k, f in files.items()}
coded = {k: code(rows) for k, rows in data.items()}

rows = data['scrunch_pos']; N = len(rows)
out = coded['scrunch_pos']
sc = Counter(r['style_name'] for r in rows)
print('N scrunch pos', N, {k: len(v) for k, v in data.items()})
print()
for name in FINAL + ['subtle_scrunch', 'bum_scrunch_any_mention', 'scrunch_surprise']:
    hits = out[name]
    other = '  '.join(f"{k}:{100*len(coded[k][name])/len(data[k]):.1f}%" for k in ['seamless_pos', 'cutsew_pos'])
    print(f"{name:30s} {len(hits):4d} {100*len(hits)/N:5.1f}%   | {other}")
    c = Counter(r['style_name'] for r in hits)
    base = len(hits) / N
    parts = []
    for s, n in sc.most_common():
        if n >= 12:
            rate = c[s] / n
            parts.append(f"{s}: {c[s]}/{n} ({100*rate:.0f}%, idx {rate/base if base else 0:.2f})")
    print('    ' + '\n    '.join(parts))
    print('    share of hits:', ', '.join(f"{s} {100*c[s]/len(hits):.0f}%" for s, _ in c.most_common(4)))

# structured fields among scrunch positives
print('\nSTRUCTURED (scrunch positive 4-5)')
def avg(col, rs):
    v = [float(r[col]) for r in rs if r[col] not in ('', None)]
    return (round(sum(v)/len(v), 2), len(v)) if v else (None, 0)
for col in ['squat_proof_1to5', 'comfort_1to5', 'value_1to5', 'quality_1to5', 'confidence_1to5', 'range_of_movement_1to5']:
    print(col, 'all', avg(col, rows), '| by style:', {s.split(' ')[0] + ('-' + s.split(' ')[1] if s.split(' ')[0] in ('Whitney', 'Adapt', 'Gymshark') else '') + ('F' if 'Flared' in s else ''): avg(col, [r for r in rows if r['style_name'] == s])[0] for s, n in sc.most_common() if n >= 20})
for col in ['sizing_1tight_2tts_3loose', 'length_1short_2spot_3long', 'body_type', 'activity', 'age', 'recommends']:
    c = Counter(r[col] for r in rows if r[col])
    tot = sum(c.values())
    print(col, tot, [(k[:40], f"{100*v/tot:.0f}%") for k, v in c.most_common(7)])
# squat proof score distribution
c = Counter(r['squat_proof_1to5'] for r in rows if r['squat_proof_1to5'])
print('squat dist', c)
# compare structured ratings for positives by segment
for k in data:
    print(k, 'squat', avg('squat_proof_1to5', data[k]), 'conf', avg('confidence_1to5', data[k]), 'comfort', avg('comfort_1to5', data[k]))
# booty praise reviewers vs not: confidence score
bid = {r['review_id'] for r in out['booty_shaping_scrunch_praise']}
print('confidence booty-praise', avg('confidence_1to5', [r for r in rows if r['review_id'] in bid]), 'others', avg('confidence_1to5', [r for r in rows if r['review_id'] not in bid]))
# body type of booty praise
c1 = Counter(r['body_type'] for r in rows if r['review_id'] in bid and r['body_type'])
c0 = Counter(r['body_type'] for r in rows if r['body_type'])
print('body type booty praise', c1.most_common(), 'all', c0.most_common())
# co-occurrence
ids = {n: {r['review_id'] for r in out[n]} for n in FINAL}
print('comfort or soft', len(ids['comfort'] | ids['soft_buttery_feel']), f"{100*len(ids['comfort'] | ids['soft_buttery_feel'])/N:.1f}%")
print('fav or repurchase', len(ids['favourite_best_ever'] | ids['repurchase_multiple_pairs']), f"{100*len(ids['favourite_best_ever'] | ids['repurchase_multiple_pairs'])/N:.1f}%")
print('squat & stays', len(ids['squat_proof_opaque'] & ids['stays_up_high_waist']))
print('any of booty/flattering', len(ids['booty_shaping_scrunch_praise'] | ids['flattering_looks_good']), f"{100*len(ids['booty_shaping_scrunch_praise'] | ids['flattering_looks_good'])/N:.1f}%")
print('no theme matched', sum(1 for r in rows if not any(r['review_id'] in ids[n] for n in FINAL)))
json.dump({n: [r['review_id'] for r in out[n]] for n in out}, open(r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\factcheck\sl\theme_ids.json", 'w'), indent=0)
