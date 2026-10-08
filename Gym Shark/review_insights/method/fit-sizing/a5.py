import csv, sys, json, re, random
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

PAT = {
 'size_up_advice': r"\bsiz(e|ed|ing) ?up\b|\bgo(ing)? up (a|one|1|two|2) sizes?\b|\b(a|one|1|two|2) sizes? (up|bigger|larger)\b|\bsize (bigger|larger)\b|\border(ed)? (a|the next) (size )?(bigger|larger|up)\b",
 'size_down_advice': r"\bsiz(e|ed|ing) ?down\b|\bgo(ing)? down (a|one|1) sizes?\b|\b(a|one|1) sizes? (down|smaller)\b|\bsize smaller\b",
 'runs_small_tight': r"\bruns? (very |really |super |so )?small\b|\bfits? (very |really )?small\b|\btoo (small|tight)\b|\bsmall(er)? than (expected|usual|normal|my usual)\b|\bsuper tight\b|\bway too tight\b|\bcouldn.?t (get|pull) (them|it) (on|up)\b",
 'runs_big_loose': r"\bruns? (very |really )?(big|large)\b|\bfits? (big|large)\b|\btoo (big|loose|baggy)\b|\bbigger than (expected|usual)\b",
 'too_long_bunching': r"\btoo long\b|\bbunch(es|ing|ed|y)? (up )?(at|around|by) (the |my )?(ankle|bottom|calf|calves|feet|foot)|\bextra (fabric|material) at the (ankle|bottom)|\bstack(s|ing)? (at|around) (the |my )?ankle|\bdrag(s|ging)? (on|along) the (floor|ground)|\blong for (me|my|someone|a short|petite)|\bhad to (hem|roll|cut)|\bfold(ing)? (them |the bottoms? )?up\b",
 'too_short_length': r"\btoo short\b|\bnot long enough\b|\bshort (in|on) (the )?(leg|length)|\b(above|at) (my|the) ankles?\b.{0,40}\b(short|wanted|expected)|\bankle (length|biter)|\bcapri\b|\bwish (they|it) (were|was) longer\b",
 'petite_mention': r"\bpetite\b|\bshort (girl|girls|legs|people|women|ladies)\b|\bi.?m (only |quite |very )?short\b|\bshorter (girl|girls|people|legs)\b|\b4 ?'? ?(ft|foot)? ?1[01]\b|\b5 ?'? ?(ft|foot)? ?[0-2]\b(?!\d)",
 'tall_mention': r"\btall (girl|girls|women|people|ladies)\b|\bi.?m (very |quite |pretty |really )?tall\b|\blong legs\b|\blong torso\b|\b5 ?'? ?(ft|foot)? ?(9|10|11)\b|\b6 ?'? ?(ft|foot)\b|\b6 ?' ?[0-3]\b",
 'waistband_rolls_slips': r"\broll(s|ing|ed)? (down|over)\b|\bfold(s|ing)? (down|over)\b|\bslid(e|es|ing) down\b|\bfall(s|ing)? down\b|\bkeep(s)? (pulling|hiking|pull) (them |it )?up\b|\bconstantly (pulling|adjusting)\b|\bpull(ing)? (them|it) up\b",
 'front_seam_cameltoe': r"camel ?toe|\bfront seam\b|\bcrotch\b|\bgusset\b",
 'saggy_baggy_wrinkle': r"\bsag(gy|s|ging)?\b|\bbaggy\b|\bwrinkl|\bloose (at|around|in) the (knee|crotch|butt|bum|back|waist)|\bgap(s|ing)? (at|in) the (back|waist)",
 'size_guide_mention': r"\bsize (guide|chart)\b|\bsizing (guide|chart)\b",
 'inseam_or_length_option': r"\binseam\b|\b(short|tall|petite) (length|version|option|leg|sizes?|fit|range)\b",
 'waist_too_tight_or_digs': r"\bdig(s|ging)? (in|into)\b|\bmuffin top\b|\bwaist(band)? (is |was )?(too )?tight\b|\btight (on|around|at) the waist",
 'between_sizes': r"\bbetween sizes\b|\bin between (a |the )?(size|two)",
 'size_inconsistent': r"\binconsistent\b|\bdifferent sizes? (than|from)\b|\bsame size.{0,40}(different|smaller|bigger|tighter|looser)|\b(colou?rs?|colorways?).{0,40}(fit|size) (different|differently)",
}
CP = {k: re.compile(v, re.I) for k, v in PAT.items()}
N = len(R)
hits = defaultdict(list)
for r in R:
    t = (r['title'] + ' . ' + r['text'])
    for k, c in CP.items():
        if c.search(t): hits[k].append(r)
print('N', N)
for k in PAT:
    rs = hits[k]
    siz = Counter(r['sizing_1tight_2tts_3loose'] for r in rs)
    ln = Counter(r['length_1short_2spot_3long'] for r in rs)
    seg = Counter(r['segment'] for r in rs)
    print(f"{k}: {len(rs)} ({round(100*len(rs)/N,1)}%) stars {mean([f(r['stars']) for r in rs])} sizing {dict(siz)} length {dict(ln)} seg {dict(seg)}")
json.dump({k: [r['review_id'] for r in v] for k, v in hits.items()}, open(BASE + r'\_agent_scratch\fit-sizing\hits.json', 'w'))
