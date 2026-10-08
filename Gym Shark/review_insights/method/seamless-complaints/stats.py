import sys, re, json, csv
from collections import Counter, defaultdict
sys.path.insert(0, r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints')
import final as F
sys.stdout.reconfigure(encoding='utf-8')
r = F.r; N = F.N
for x in r:
    x['_t'] = F.txt(x)
    x['_th'] = {k for k in F.T if F.match(k, x['_t'])}
    x['_col'] = F.colour_family(x['reviewed_product_name'])
    x['_raw_col'] = x['reviewed_product_name'].split(' - ')[-1].strip()

style_total = Counter(x['style_name'] for x in F.seam_all)
style_neg = Counter(x['style_name'] for x in r)
big_styles = [s for s, c in style_neg.most_common() if c >= 29]
print('style neg counts / total / neg share of style reviews')
for s in big_styles:
    print(f"  {s:36s} neg={style_neg[s]:4d} total={style_total[s]:5d} neg%={100*style_neg[s]/style_total[s]:.1f}")

print('\n=== theme x style: count, % of that style\'s 1-3* reviews, per-100 all reviews of style')
for k in F.T:
    row = []
    for s in big_styles:
        c = sum(1 for x in r if x['style_name'] == s and k in x['_th'])
        row.append(f"{s.split()[0][:6]}{'Fl' if 'Flared' in s else ''}:{c}({100*c/style_neg[s]:.0f}%|{100*c/style_total[s]:.1f})")
    print(k, ' '.join(row))

# Style share of theme hits
print('\n=== share of theme hits by style (top 4)')
for k in F.T:
    h = [x for x in r if k in x['_th']]
    c = Counter(x['style_name'] for x in h)
    print(k, len(h), [(s, v, round(100*v/len(h))) for s, v in c.most_common(4)])

# colour
print('\n=== colour family (neg reviews) and see-through share')
colN = Counter(x['_col'] for x in r)
for fam, n in colN.most_common():
    st = sum(1 for x in r if x['_col'] == fam and 'see_through' in x['_th'])
    pl = sum(1 for x in r if x['_col'] == fam and 'pilling' in x['_th'])
    print(f"  {fam:14s} n={n:4d} see={st:4d} ({100*st/n:.0f}%)  pill={pl}")
# all seamless reviews by colour family -> see-through complaint rate per 100 reviews
allcol = Counter(F.colour_family(x['reviewed_product_name']) for x in F.seam_all)
print('\n=== see-through negative complaints per 100 ALL seamless reviews of that colour family')
for fam, n in allcol.most_common():
    st = sum(1 for x in r if x['_col'] == fam and 'see_through' in x['_th'])
    print(f"  {fam:14s} all={n:5d} see_neg={st:4d} per100={100*st/n:.1f}")

# style x colour for see-through: Everyday & Vital
for s in ['Everyday Seamless Leggings', 'Vital Regular Leggings', 'Flex High Waisted Leggings', 'Lift Seamless High-Rise Leggings', 'Soft Sculpt Leggings', 'Adapt Fleck Seamless Leggings']:
    print('\n---', s)
    allc = Counter(x['reviewed_product_name'].split(' - ')[-1].strip() for x in F.seam_all if x['style_name'] == s)
    negc = Counter(x['_raw_col'] for x in r if x['style_name'] == s)
    for col, n in allc.most_common(8):
        st = sum(1 for x in r if x['style_name'] == s and x['_raw_col'] == col and 'see_through' in x['_th'])
        print(f"   {col:34s} all={n:4d} neg={negc[col]:4d} see_neg={st:4d} per100all={100*st/n:.1f} share_of_neg={100*st/max(1,negc[col]):.0f}%")

# structured fields
def avg(v):
    v = [int(a) for a in v if a]
    return (round(sum(v)/len(v), 2), len(v)) if v else (None, 0)
print('\n=== squat_proof field')
st = [x for x in r if 'see_through' in x['_th']]
nst = [x for x in r if 'see_through' not in x['_th']]
print(' see-through mentioners', avg(x['squat_proof_1to5'] for x in st), Counter(x['squat_proof_1to5'] for x in st if x['squat_proof_1to5']))
print(' others', avg(x['squat_proof_1to5'] for x in nst), Counter(x['squat_proof_1to5'] for x in nst if x['squat_proof_1to5']))
print(' seamless all', avg(x['squat_proof_1to5'] for x in F.seam_all))
print(' seamless 4-5*', avg(x['squat_proof_1to5'] for x in F.seam_all if x['stars'] in ('4', '5')))
print('\n=== sizing field (neg)', Counter(x['sizing_1tight_2tts_3loose'] for x in r if x['sizing_1tight_2tts_3loose']))
print('=== length field (neg)', Counter(x['length_1short_2spot_3long'] for x in r if x['length_1short_2spot_3long']))
for s in big_styles:
    sz = Counter(x['sizing_1tight_2tts_3loose'] for x in r if x['style_name'] == s and x['sizing_1tight_2tts_3loose'])
    ln = Counter(x['length_1short_2spot_3long'] for x in r if x['style_name'] == s and x['length_1short_2spot_3long'])
    tz = sum(sz.values()); tl = sum(ln.values())
    print(f"  {s:36s} sizing n={tz} tight={100*sz['1']/tz if tz else 0:.0f}% loose={100*sz['3']/tz if tz else 0:.0f}% | length n={tl} short={100*ln['1']/tl if tl else 0:.0f}% long={100*ln['3']/tl if tl else 0:.0f}%")
# height vs length long
print('\n=== length field by height (neg)')
for h in sorted(set(x['height'] for x in r if x['height'])):
    ln = Counter(x['length_1short_2spot_3long'] for x in r if x['height'] == h and x['length_1short_2spot_3long'])
    t = sum(ln.values())
    if t: print(f"  {h:30s} n={t} short={100*ln['1']/t:.0f}% long={100*ln['3']/t:.0f}%")

# quality field
print('\n=== quality field by theme (avg)')
for k in F.T:
    h = [x for x in r if k in x['_th']]
    print(' ', k, avg(x['quality_1to5'] for x in h), 'squat', avg(x['squat_proof_1to5'] for x in h), 'recommend False%', round(100*sum(1 for x in h if x['recommends'] == 'False')/max(1, sum(1 for x in h if x['recommends'])), 1))

# overlaps
print('\n=== overlaps')
def ov(a, b):
    A = {x['review_id'] for x in r if a in x['_th']}; B = {x['review_id'] for x in r if b in x['_th']}
    return len(A & B), round(100*len(A & B)/len(A), 1), round(100*len(A & B)/len(B), 1)
for a, b in [('thin_cheap', 'see_through'), ('small_tight', 'see_through'), ('camel_crotch', 'big_loose'), ('camel_crotch', 'see_through'), ('decline_inconsistent', 'see_through'), ('holes', 'thin_cheap'), ('pilling', 'holes'), ('waistband_roll', 'big_loose'), ('waistband_roll', 'small_tight')]:
    print(' ', a, b, ov(a, b))

# sizing union
szu = [x for x in r if x['_th'] & {'small_tight', 'big_loose', 'sizing_off'}]
print('\nany sizing text complaint', len(szu), round(100*len(szu)/N, 1))
fitu = [x for x in r if x['_th'] & {'small_tight', 'big_loose', 'sizing_off', 'camel_crotch', 'waistband_roll', 'length', 'unflattering'}]
print('any fit complaint', len(fitu), round(100*len(fitu)/N, 1))
dur = [x for x in r if x['_th'] & {'holes', 'pilling'}]
print('any durability (holes|pilling)', len(dur), round(100*len(dur)/N, 1))

# sub-patterns
def subcount(theme, pat):
    c = re.compile(pat)
    h = [x for x in r if theme in x['_th'] and c.search(x['_t'])]
    return len(h), [x['review_id'] for x in h[:6]]
print('\n=== subcounts')
print(' holes: arrival defect', subcount('holes', r"arrived|received|came\s+(?:with|ripped|damaged|unsewn|defective)|out\s+of\s+the\s+(?:package|bag)|straight\s+(?:out|away)|when\s+i\s+(?:got|opened|received)|upon\s+arrival|on\s+arrival|haven't\s+(?:even\s+)?worn|before\s+i\s+could\s+(?:even\s+)?wear|brand\s+new|defective|faulty|tried\s+them\s+on"))
print(' holes: first wears', subcount('holes', r"(?:first|1st|second|2nd|one|1|two|2|three|3|few)\s+(?:time|wear|use|wash|workout|session)s?|worn\s+(?:them\s+)?(?:once|twice)|wore\s+(?:them\s+|it\s+)?(?:once|twice)|within\s+(?:a|one|1|two|2)\s+(?:week|day|hour)|after\s+(?:a|one|1|two|2)\s+(?:week|day)s?"))
print(' holes: crotch/inner thigh/seam', subcount('holes', r"crotch|crutch|inner\s+thigh|inside\s+(?:of\s+the\s+)?(?:leg|thigh)|inseam|between\s+(?:the|my)\s+legs|seam"))
print(' holes: butt/scrunch', subcount('holes', r"\bbutt\b|\bbum\b|scrunch|glute|back\s+seam|behind"))
print(' holes: logo', subcount('holes', r"logo|brand\s+sign|sharkprint|branding|emblem|peel"))
print(' pilling: after 1-2 wears', subcount('pilling', r"(?:first|one|1|second|two|2|single)\s+(?:time|wear|use|wash|workout|training)|worn\s+(?:them\s+)?(?:once|twice)|wore\s+(?:them\s+|it\s+)?(?:once|twice)|haven't\s+(?:even\s+)?washed|hours?\s+after|within\s+(?:two|2)\s+days"))
print(' pilling: bum/thigh', subcount('pilling', r"\bbum\b|\bbutt\b|bottom|thigh|between|inner|crotch|back"))
print(' length: too long', subcount('length', r"too\s+long|to\s+long|(?:very|really|super|so|extremely|way|quite|bit|little|ridiculously|incredibly)\s+long|long\s+(?:in|on)|petite|short\s+(?:girl|girlies|people|option|range|length)|drag|fold|bunch|longer|past\s+my|over\s+my|so+\s+long"))
print(' length: too short', subcount('length', r"too\s+short|to\s+short|(?:very|really|so|quite|far)\s+short|cropped|for\s+tall|ankle|shin|tall(?:er)?\s+(?:girls|gals|people|women)|not\s+long\s+enough|shorter\s+than|short\s+in\s+length|longer\s+leg\s+length|ran\s+a\s+(?:but|bit)\s+short|because\s+they\s+are\s+short"))
print(' length: rise', subcount('length', r"rise|high[\s-]*waisted|waist\s+came\s+higher|boobs|ribs|breasts|whole\s+stomach|torso"))
print(' length: flared styles', sum(1 for x in r if 'length' in x['_th'] and 'Flared' in x['style_name']))
print(' see-through: when bending/squatting', subcount('see_through', r"squat|bend|bent|lunge|stretch|lean|touch\s+my\s+toes|deadlift|rdl|leg\s+day|pick|grab"))
print(' see-through: even standing/not moving', subcount('see_through', r"(?:even|just|while|when)\s+(?:\w+\s+){0,2}(?:standing|walking|not\s+moving|stood)|without\s+(?:even\s+)?(?:having\s+to\s+)?(?:bend|squat|moving|stretching)|didn't\s+even\s+(?:have\s+to\s+)?(?:bend|squat)|don't\s+even\s+have\s+to|not\s+even\s+bending|standing\s+(?:up|straight|still)|even\s+(?:before|without)"))
print(' see-through: sized up still', subcount('see_through', r"siz(?:ed|ing)\s+up|(?:bigger|larger)\s+size|size\s+(?:up|bigger|larger)|went\s+up\s+a\s+size|ordered\s+(?:a\s+)?(?:large|medium|xl)"))
print(' see-through: black explicitly', subcount('see_through', r"\bblack\b|dark\s+colou?r|even\s+(?:in|with|the)\s+(?:the\s+)?(?:black|dark)"))
print(' see-through: skin-tone/nude/thong underwear workaround', subcount('see_through', r"nude|skin[\s-]*(?:tone|colou?r)|thong|seamless\s+underwear|long\s+(?:top|shirt)|cover\s+my\s+(?:butt|bum)|oversized"))
print(' see-through: price expectation', subcount('see_through', r"price|expensive|£|\$|€|money|paid|cost"))
print(' see-through: claim/expectation it was squat proof', subcount('see_through', r"(?:claim|said|says|described|advertis|supposed|meant|thought|expect|read|marketed|reviews?)\w*\s+(?:\w+\s+){0,6}(?:squat[\s-]*proof|not\s+see|opaque)|“completely\s+squat\s+proof”|completely\s+squat\s+proof"))
print(' see-through: returned', subcount('see_through', r"return|send\s+(?:them\s+)?back|sent\s+(?:them\s+)?back|refund"))
print(' decline: loyal/repeat customer', subcount('decline_inconsistent', r"years|always|loyal|favourite|favorite|go[\s-]*to|many\s+pairs|several\s+pairs|bought\s+(?:these|them)\s+before|repurchas|replace"))
print(' camel: explicit camel toe', subcount('camel_crotch', r"camel|cable\s+toe|camell|barbie"))
print(' camel: crotch excess fabric/baggy', subcount('camel_crotch', r"(?:crotch|crutch|groin|front|pelvic)[^.!?]{0,60}(?:bunch|gather|creas|crinkl|wrinkl|pucker|ripple|baggy|loose|space|excess|extra|saggy|big)|(?:bunch|gather|creas|crinkl|wrinkl|pucker|ripple|baggy|loose|space|excess|extra|saggy|big)[^.!?]{0,40}(?:crotch|crutch|groin|front|pelvic)|puffy\s+middle|bikini|private\s+area"))
print(' camel: mentions (no) front seam', subcount('camel_crotch', r"seam"))
print(' waistband: rolls', subcount('waistband_roll', r"roll|curl|fold|flip"))
print(' waistband: slides/falls/pull up', subcount('waistband_roll', r"slip|slid|slide|fall|fell|ride|rode|riding|pull|hitch|hoik|stay|come\s+down|comes\s+down|coming\s+down|shimmy|readjust|dra\s+upp"))
print(' waistband: during activity', subcount('waistband_roll', r"squat|workout|work\s+out|training|running|run\b|bend|hiit|yoga|pilates|gym|exercis|set\b|lifting|move|sit"))
print(' small: size-up advice', subcount('small_tight', r"size\s+up|sizing\s+up|up\s+a\s+size|two\s+sizes\s+larger|bigger\s+size"))
print(' small: waistband tight/compressive', subcount('small_tight', r"waist|band"))
print(' fabric_feel: too thick/warm/stiff', subcount('fabric_feel', r"thick|warm|stiff|stela|rigid|not\s+(?:\w+\s+)?stretchy|stretch|plastic|synthetic|breath|andas"))
print(' fabric_feel: itchy/rough/chafe/seams', subcount('fabric_feel', r"itch|scratch|rough|chaf|rub|irritat|seam|stitch|sandpaper|jab"))
print(' fabric_feel: smell', subcount('fabric_feel', r"smell|stink|odou?r"))

# positive-file and other-segment see-through rates for context
def rate(path, theme):
    rows = list(csv.DictReader(open(F.D + '\\' + path, encoding='utf-8')))
    h = sum(1 for x in rows if F.match(theme, F.txt(x)))
    return len(rows), h, round(100*h/len(rows), 1)
print('\n=== see-through pattern in other files')
for pth in ['seamless_positive_4_5.csv', 'scrunch_negative_1_3.csv', 'cut-and-sew_negative_1_3.csv']:
    for th in ['see_through', 'pilling', 'holes', 'camel_crotch', 'waistband_roll']:
        print(' ', pth, th, rate(pth, th))

# examples per theme (short snippets) for final
ex = {}
for k in F.T:
    h = [x for x in r if k in x['_th']]
    ex[k] = [(x['review_id'], x['style_name'], x['_raw_col'], x['stars']) for x in h[:0]]
json.dump({k: [x['review_id'] for x in r if k in x['_th']] for k in F.T}, open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final_hits.json', 'w'))
# date trend
print('\n=== theme share by review year (neg)')
years = sorted(set(x['date'][:4] for x in r))
for k in ['see_through', 'pilling', 'holes', 'decline_inconsistent', 'small_tight', 'camel_crotch']:
    print(' ', k, [(y, round(100*sum(1 for x in r if x['date'][:4] == y and k in x['_th'])/sum(1 for x in r if x['date'][:4] == y), 1)) for y in years])
print(' n by year', Counter(x['date'][:4] for x in r))
print(' Everyday Seamless first review date', min(x['date'] for x in F.seam_all if x['style_name'] == 'Everyday Seamless Leggings'))
print(' Soft Sculpt first review date', min(x['date'] for x in F.seam_all if x['style_name'] == 'Soft Sculpt Leggings'))
