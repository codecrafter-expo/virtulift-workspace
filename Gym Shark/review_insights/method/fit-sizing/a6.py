import csv, sys, json, re, random
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
R = list(csv.DictReader(open(BASE + r'\review_insights\data\reviews_all.csv', encoding='utf-8')))
N = len(R)
def f(x):
    try: return float(x)
    except: return None
def mean(xs):
    xs = [x for x in xs if x is not None]
    return (round(sum(xs)/len(xs), 2), len(xs)) if xs else (None, 0)
def pct(a, b): return round(100*a/b, 1) if b else None
T = lambda r: r['title'] + ' . ' + r['text']
NEG = r"(?:don.?t|doesn.?t|didn.?t|do not|does not|did not|not|no|never|won.?t|without|zero|nor|isn.?t|aren.?t|wasn.?t)\b[^.!?]{0,25}"

# --- waistband roll/slip negative vs positive
WB = r"(roll(s|ing|ed)? (down|over)|fold(s|ing)? (down|over)|slid(e|es|ing) down|slip(s|ping)? down|fall(s|ing)? down|(pull|hike|hitch|tug)(ing)? (them |it |the waistband )?up|adjust(ing)?)"
wb_any = re.compile(WB, re.I)
wb_neg = re.compile(NEG + WB, re.I)
wb_stay = re.compile(r"stay(s|ed)? (up|put|in place)", re.I)
wb_pos, wb_bad = [], []
for r in R:
    t = T(r)
    m_all = len(wb_any.findall(t)); m_neg = len(wb_neg.findall(t))
    if m_all == 0: continue
    if m_all > m_neg: wb_bad.append(r)
    else: wb_pos.append(r)
# restrict "bad" to roll/slide/fall (not just "adjust")
WB2 = re.compile(r"roll(s|ing|ed)? (down|over)|fold(s|ing)? (down|over)|slid(e|es|ing) down|slip(s|ping)? down|fall(s|ing)? down|(pull|hike|hitch|tug)(ing)? (them |it |the waistband )?up", re.I)
wb_bad2 = [r for r in wb_bad if WB2.search(T(r)) and len(WB2.findall(T(r))) > len(re.findall(NEG + WB2.pattern, T(r), re.I))]
print('waistband roll/slip complaint (non-negated):', len(wb_bad2), pct(len(wb_bad2), N), 'stars', mean([f(r['stars']) for r in wb_bad2]), 'sizing', Counter(r['sizing_1tight_2tts_3loose'] for r in wb_bad2), 'seg', Counter(r['segment'] for r in wb_bad2))
seg_n = Counter(r['segment'] for r in R)
for s in seg_n: print('   ', s, pct(sum(1 for r in wb_bad2 if r['segment']==s), seg_n[s]))
bs = Counter(r['style_sku'] for r in wb_bad2); sn = Counter(r['style_sku'] for r in R)
print('   by style (n>=100):', sorted([(s, sn[s], pct(bs[s], sn[s])) for s in sn if sn[s] >= 100], key=lambda x: -x[2]))
print('   praise stays up (negated roll / stays put):', sum(1 for r in R if (wb_any.search(T(r)) and r not in wb_bad) or wb_stay.search(T(r))))
json.dump([r['review_id'] for r in wb_bad2], open(BASE + r'\_agent_scratch\fit-sizing\wb_bad.json', 'w'))

# --- camel toe (non-negated)
CT = r"camel ?toe"
ct_bad = [r for r in R if re.search(CT, T(r), re.I) and len(re.findall(CT, T(r), re.I)) > len(re.findall(r"(?:no|not|without|zero|any)\b[^.!?]{0,15}" + CT, T(r), re.I))]
print('\ncamel toe complaint:', len(ct_bad), pct(len(ct_bad), N), 'stars', mean([f(r['stars']) for r in ct_bad]), 'seg', {s: pct(sum(1 for r in ct_bad if r['segment']==s), seg_n[s]) for s in seg_n}, 'bt', Counter(r['body_type'] for r in ct_bad))
cs = Counter(r['style_sku'] for r in ct_bad)
print('   by style (n>=100):', sorted([(s, sn[s], pct(cs[s], sn[s])) for s in sn if sn[s] >= 100], key=lambda x: -x[2]))
EXC = re.compile(r"(extra|excess|too much|lots of|loose|baggy|sag\w*)\s+(fabric|material)?\s*(in|at|around)?\s*(the )?crotch|crotch (is |was |area is )?(too )?(loose|baggy|low|saggy)", re.I)
exc = [r for r in R if EXC.search(T(r))]
print('crotch excess/loose:', len(exc), pct(len(exc), N))
HOLE = re.compile(r"(hole|rip|ripped|tear|tore|split|ladder\w*|came apart|unravel\w*)[^.!?]{0,40}crotch|crotch[^.!?]{0,40}(hole|rip|ripped|tear|tore|split|ladder\w*|came apart|unravel\w*)", re.I)
print('crotch hole/rip (durability, excluded):', sum(1 for r in R if HOLE.search(T(r))))

# --- size up advice split: sizing vs coverage motive
SU = re.compile(r"\bsiz(e|ed|ing) ?up\b|\bgo(ing)? up (a|one|1|two|2) sizes?\b|\b(a|one|1|two|2) sizes? (up|bigger|larger)\b|\bsize (bigger|larger)\b|\border(ed)? (a|the next) (size )?(bigger|larger|up)\b|\bsizes? bigger than\b", re.I)
SD = re.compile(r"\bsiz(e|ed|ing) ?down\b|\bgo(ing)? down (a|one|1) sizes?\b|\b(a|one|1) sizes? (down|smaller)\b|\bsize smaller\b", re.I)
COV = re.compile(r"see[\s-]?(through|thru)|sheer|squat[\s-]?proof|coverage|transparen", re.I)
su = [r for r in R if SU.search(T(r))]; sd = [r for r in R if SD.search(T(r))]
su_cov = [r for r in su if COV.search(T(r))]
print('\nsize-up advice/mention:', len(su), pct(len(su), N), 'of which rated tight', sum(1 for r in su if r['sizing_1tight_2tts_3loose']=='1'), 'co-mention see-through/squat-proof', len(su_cov), pct(len(su_cov), len(su)))
print('size-down advice/mention:', len(sd), pct(len(sd), N), 'rated loose', sum(1 for r in sd if r['sizing_1tight_2tts_3loose']=='3'))
print('  ratio up:down', round(len(su)/len(sd), 2))
sus = Counter(r['style_sku'] for r in su)
print('   size-up by style (n>=50):', sorted([(s, sn[s], pct(sus[s], sn[s])) for s in sn if sn[s] >= 50], key=lambda x: -x[2]))
print('   size-up by segment:', {s: pct(sum(1 for r in su if r['segment']==s), seg_n[s]) for s in seg_n})

# --- tight-rated reviews: where is the tightness? waist vs thighs/hips/calves
tight = [r for r in R if r['sizing_1tight_2tts_3loose']=='1']
loc = {'waist/waistband/stomach': r"\bwaist|waistband|stomach|tummy|belly", 'thigh/hips/bum/glute': r"\bthigh|\bhip|\bbum\b|\bbutt\b|glute|booty", 'calf/ankle': r"\bcal(f|ves)\b|\bankle", 'couldn\'t get on / over': r"(couldn.?t|could not|can.?t|cannot|unable to|barely)[^.!?]{0,25}(get|pull|fit|squeeze)[^.!?]{0,20}(on|over|up|into)"}
print('\nTIGHT-rated reviews n=', len(tight))
for k, p in loc.items():
    c = sum(1 for r in tight if re.search(p, T(r), re.I))
    c2 = sum(1 for r in R if r['sizing_1tight_2tts_3loose']=='2' and re.search(p, T(r), re.I))
    print('  ', k, c, pct(c, len(tight)), '| TTS baseline', pct(c2, 6442))
# same size / other colour inconsistency
INC = re.compile(r"(same size|my usual size|always (been )?(a|an|in)? ?(xs|s|m|l|xl|small|medium|large)|my other (pair|gymshark|leggings|ones)|other colou?r|different colou?r|previous (pair|ones))[^.!?]{0,80}(small|tight|smaller|tighter|big|loose|bigger|looser|different|didn.?t fit|doesn.?t fit)|(small|tight|smaller|tighter|bigger|looser|different)[^.!?]{0,60}(same size|than my other|other colou?rs?|different colou?r|previous (pair|ones))|sizing (has|have) (changed|gone)|(new|recent)[^.!?]{0,30}(run|fit|are|feel)[^.!?]{0,10}(smaller|tighter)", re.I)
inc = [r for r in R if INC.search(T(r))]
inc_tight = [r for r in tight if INC.search(T(r))]
print('\ninconsistency vs usual/other pair/colour:', len(inc), pct(len(inc), N), 'among tight-rated', len(inc_tight), pct(len(inc_tight), len(tight)), 'stars', mean([f(r['stars']) for r in inc]))
json.dump({'su': [r['review_id'] for r in su], 'inc': [r['review_id'] for r in inc], 'ct': [r['review_id'] for r in ct_bad]}, open(BASE + r'\_agent_scratch\fit-sizing\hits2.json', 'w'))

# --- petite/tall length-option demand
PD = re.compile(r"petite (range|version|size|sizes|sizing|length|lengths|option|options|line|leg|fit|collection)|make (a )?petite|(shorter|short) (length|leg length|inseam|version|option)s?\b|for (us )?(short|petite|shorter) (girls|people|women|ladies|queens)|\bshorties\b|7/8|cropped version", re.I)
TD = re.compile(r"tall (range|version|size|sizes|sizing|length|lengths|option|options|line|leg|fit|collection)|for (us )?tall (girls|people|women|ladies)|longer (length|inseam|leg)|long legs|long-legged", re.I)
pd = [r for r in R if PD.search(T(r))]; td = [r for r in R if TD.search(T(r))]
print('\npetite/short-length demand:', len(pd), pct(len(pd), N), 'length', Counter(r['length_1short_2spot_3long'] for r in pd), 'stars', mean([f(r['stars']) for r in pd]))
print('tall/long-length mention:', len(td), pct(len(td), N), 'length', Counter(r['length_1short_2spot_3long'] for r in td), 'stars', mean([f(r['stars']) for r in td]))

# --- recommend by sizing/length outcome
print('\nRECOMMEND % (of reviews with True/False)')
for col in ['sizing_1tight_2tts_3loose','length_1short_2spot_3long']:
    for v in '123':
        rs = [r for r in R if r[col]==v and r['recommends'] in ('True','False')]
        print(col, v, len(rs), pct(sum(1 for r in rs if r['recommends']=='True'), len(rs)))

# --- squat-proof, NEW FORM only (date >= 2024-10-21 and squat rated)
NF = [r for r in R if r['date'] >= '2024-10-21' and f(r['squat_proof_1to5']) is not None]
print('\nNEW FORM squat rated n=', len(NF))
def sqstats(rs):
    v = [f(r['squat_proof_1to5']) for r in rs if f(r['squat_proof_1to5']) is not None]
    return (round(sum(v)/len(v), 2), len(v), pct(sum(1 for x in v if x <= 2), len(v))) if v else None
print('overall', sqstats(NF))
for s in ['scrunch','seamless','cut-and-sew']: print('  seg', s, sqstats([r for r in NF if r['segment']==s]))
for v in '123': print('  sizing', v, sqstats([r for r in NF if r['sizing_1tight_2tts_3loose']==v]))
for us in ['XXS','XS','S','M','L','XL','XXL']: print('  usual', us, sqstats([r for r in NF if r['usual_size']==us]))
for b in ['Slim/Athletic','Hourglass','Curvy','Shoulders narrower than hips','Hips narrower than shoulders','Very Muscular','Rounded Torso']:
    rs=[r for r in NF if r['body_type']==b]
    cm=[f(r['comfort_1to5']) for r in rs if f(r['comfort_1to5']) is not None]
    print('  bt', b, sqstats(rs), 'comfort', mean(cm), 'comf<=3%', pct(sum(1 for x in cm if x<=3), len(cm)))
# old form squat mean for contrast
OF = [r for r in R if r['date'] < '2024-10-21' and f(r['squat_proof_1to5']) is not None]
print('OLD form squat', sqstats(OF), 'stars at sq=1', mean([f(r['stars']) for r in OF if r['squat_proof_1to5']=='1']), 'stars at sq=5', mean([f(r['stars']) for r in OF if r['squat_proof_1to5']=='5']))
print('NEW form stars at sq=1', mean([f(r['stars']) for r in NF if r['squat_proof_1to5']=='1']), 'sq=5', mean([f(r['stars']) for r in NF if r['squat_proof_1to5']=='5']))

# body-type text: where fit problems are for hourglass / pear
print('\nBODY TYPE text signals (new form reviews with body_type)')
BTR = [r for r in R if r['body_type']]
sig = {'waist gap': r"gap(s|ping)? (at|in|around) the (back|waist)|waist(band)? gap|gap at the back|too big (in|at|around) the waist|loose (in|at|around) the waist",
       'thigh/hip tight': r"tight (on|around|in|at) (the |my )?(thigh|hip|bum|butt|glute)|(thigh|hip)s? (are |were )?(too )?tight",
       'see-through': r"see[\s-]?(through|thru)|sheer|transparen"}
for b in ['Slim/Athletic','Hourglass','Curvy','Shoulders narrower than hips','Hips narrower than shoulders','Very Muscular']:
    rs=[r for r in BTR if r['body_type']==b]
    print('  ', b, len(rs), {k: pct(sum(1 for r in rs if re.search(p, T(r), re.I)), len(rs)) for k, p in sig.items()})

# scrunch excluding Adapt seamless print styles
ex = {'B4B8C','B4B8E','B6B2Q'}
sc = [r for r in R if r['segment']=='scrunch' and r['style_sku'] not in ex]
c = Counter(r['sizing_1tight_2tts_3loose'] for r in sc if r['sizing_1tight_2tts_3loose'])
n = sum(c.values()); print('\nscrunch excl Adapt Animal Seamless/Adapt Camo Seamless/Bratz sizing', n, {k: pct(c[k], n) for k in '123'})
sc2 = [r for r in R if r['style_sku'] in ex]
c = Counter(r['sizing_1tight_2tts_3loose'] for r in sc2 if r['sizing_1tight_2tts_3loose'])
n = sum(c.values()); print('those 3 styles', n, {k: pct(c[k], n) for k in '123'}, 'stars', mean([f(r['stars']) for r in sc2]))
# tall reviewers scrunch too short by style
print('tall(5ft8+) too-short by segment already; scrunch styles:')
TALLH = ['5ft8-5ft11 (173cm - 182cm)', '6ft-6ft3 (183cm-192)', '6ft4+(193cm)']
for s in set(r['style_sku'] for r in R if r['segment']=='scrunch'):
    rs=[r for r in R if r['style_sku']==s and r['height'] in TALLH and r['length_1short_2spot_3long'] in ('1','2','3')]
    if len(rs)>=10: print('   ', s, rs[0]['style_name'], len(rs), pct(sum(1 for r in rs if r['length_1short_2spot_3long']=='1'), len(rs)))
# short-length variant check heights
for s in ['B6B6V','B4C1S','B9A9I','B6B6W']:
    rs=[r for r in R if r['style_sku']==s]
    print(s, rs[0]['style_name'], Counter(r['height'][:9] for r in rs).most_common(), Counter(r['length_1short_2spot_3long'] for r in rs))
