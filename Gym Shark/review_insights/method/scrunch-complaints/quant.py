import sys, re
from collections import Counter, defaultdict
sys.argv.append('NOREPORT')
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-complaints')
from themes import *

def dist(rows, f):
    v = [r[f] for r in rows if r[f] != '']
    c = Counter(v)
    return len(v), {k: round(100 * n / len(v), 1) for k, n in sorted(c.items())}

def avg(rows, f):
    v = [int(r[f]) for r in rows if r[f] != '']
    return len(v), round(sum(v) / len(v), 2) if v else None

print('N neg', len(neg), 'N pos', len(pos), 'N scrunch all', len(allr), 'neg share', round(100*len(neg)/len(allr),1))
print('stars neg', Counter(r['stars'] for r in neg))
for f in ['sizing_1tight_2tts_3loose', 'length_1short_2spot_3long', 'squat_proof_1to5']:
    print(f, 'NEG', dist(neg, f), 'POS', dist(pos, f))
for f in ['squat_proof_1to5', 'comfort_1to5', 'value_1to5', 'quality_1to5', 'confidence_1to5']:
    print(f, 'NEG avg', avg(neg, f), 'POS avg', avg(pos, f))

# Vital Sculpt squat-proof field
vs = [r for r in allr if r['style_name'].startswith('Vital Sculpt')]
print('Vital Sculpt all squat_proof', dist(vs, 'squat_proof_1to5'))
aas = [r for r in allr if r['style_name'].startswith('Adapt Animal Seamless')]
print('Adapt Animal Seamless all sizing', dist(aas, 'sizing_1tight_2tts_3loose'))

# style negative share
sa = Counter(r['style_name'] for r in allr); sn = Counter(r['style_name'] for r in neg)
for s, n in sa.most_common():
    print(f'  {s}: neg {sn[s]}/{n} = {100*sn[s]/n:.0f}%  share of all scrunch negatives {100*sn[s]/len(neg):.0f}%')

# duplicates (identical text, different review_id)
tc = Counter(r['text'].strip() for r in neg)
dups = {t: n for t, n in tc.items() if n > 1}
print('duplicate texts:', len(dups), 'extra rows:', sum(n - 1 for n in dups.values()))
for t, n in dups.items():
    print('   ', n, [r['review_id'] for r in neg if r['text'].strip() == t], t[:60])

# see-through by colour family (all scrunch reviews; theme regex applied to all reviews incl. positives)
BRIGHT = re.compile(r'pink|red|coral|fuchsia|yellow|peach|lilac|sorbet|berry|magenta', re.I)
def fam(r):
    c = colour(r)
    if c.lower().startswith('black'): return 'black'
    if BRIGHT.search(c): return 'bright/light (pink/red/coral/yellow)'
    return 'other (blue/green/brown/grey/purple/navy/teal)'
see = CRE['see_through']
for label, rows in [('Vital Sculpt', vs), ('non-Vital-Sculpt scrunch', [r for r in allr if not r['style_name'].startswith('Vital Sculpt')])]:
    tot = Counter(fam(r) for r in rows)
    hit = Counter(fam(r) for r in rows if see.search(STRIP.sub(' ', txt(r))))
    hitneg = Counter(fam(r) for r in rows if r['stars'] in ('1','2','3') and see.search(STRIP.sub(' ', txt(r))))
    print('see-through by colour family,', label)
    for k in tot:
        print(f'   {k}: {hit[k]} mentions (neg {hitneg[k]}) / {tot[k]} reviews = {100*hit[k]/tot[k]:.1f}%')

# rips rear vs crotch lists
rip = SCRE['dur_rip_only']
rr = [r for r in neg if rip.search(STRIP.sub(' ', txt(r)))]
print('rear/scrunch rips:', [(r['review_id'], r['style_name'][:14]) for r in rr if SCRE['rip_rear_scrunch'].search(txt(r))])
print('crotch rips:', [(r['review_id'], r['style_name'][:14]) for r in rr if SCRE['rip_crotch'].search(txt(r))])
# early failure: rips mentioning first/one/two wear(s), first time, first day
early = re.compile(r"first (time|day|wear|workout)|one wear|once|twice|two wears|couple (of )?(times|wears)|after (\w+ ){0,2}(wear|wash)|within|less than|a few (times|wears)|10 minutes|one hour|put(ting)? them on|didn't even wear|haven't even worn|tried to put")
print('rips with early-failure wording:', sum(1 for r in rr if early.search(txt(r))), 'of', len(rr))

# sweat marks colours; odour colour
print('odour-only pattern:', [(r['review_id'], colour(r)) for r in neg if re.search(r'smell|odou?r|mothball', txt(r))])
# Velocity Red share
vr = [r for r in allr if r['style_name'].startswith('Vital Sculpt') and 'Velocity' in colour(r)]
print('Vital Sculpt Velocity Red reviews', len(vr), 'odour mentions', sum(1 for r in vr if re.search(r'smell|odou?r|mothball', txt(r))))
print('Vital Sculpt colour counts all', Counter(colour(r) for r in vs))
print('Adapt Camo colour counts all', Counter(colour(r) for r in allr if r['style_name'].startswith('Adapt Camo')))
print('Adapt Camo rips by colour', Counter(colour(r) for r in rr if r['style_name'].startswith('Adapt Camo')))
print('Adapt Animal Seamless rips by colour', Counter(colour(r) for r in rr if r['style_name'].startswith('Adapt Animal Seamless')), Counter(colour(r) for r in aas))
# length field among length theme
