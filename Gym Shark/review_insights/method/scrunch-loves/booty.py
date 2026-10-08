import csv, sys, re
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-loves")
from v2 import load, txt

BODY = r"(\bbum\b|\bbums\b|\bbutt\b|\bbut scrunch|booty|bo\*\*ty|\bglutes?\b|gluteus|derri[eè]re|backside|back side|🍑|\bassets\b|\brear\b|\bbottom\b|scrunch\w*|srunch|butt crunch|ruching|bun scrunch|bootylicious|v-shape above|contour\w* (above|around) the)"
POS = r"(look\w*|lift\w*|pop\w*|poppin|shap\w*|sculpt\w*|flatter\w*|enhanc\w*|accentuat\w*|hug\w*|peachy|perfect\w*|great|amazing|good|better|best|cute|contour\w*|definition|hopping|bootylicious|apple|love\w*|nice|lovely|fab\w*|incredible|effective|on point|well made|subtle\w*|invisible|hidden|highlight\w*|show\w* off|epic|fantastic|beautiful|gorgeous|sexy|separat\w*|world of difference|just enough|right amount)"
NEG = r"(uncomfort|tacky|cheap|funny|weird|awkward|\btore\b|torn|ripp|broke|hole|wish|didn'?t make|too (tight|low|high|much|aggressive)|not squat|eating|peeve|obnoxious|don'?t mind|alright|needs? better|not (\w+ )?(the biggest )?fan|didn'?t reali[sz]e|did not notice|didn'?t notice|\btho\b|can'?t say|glute day|have a butt|thighs and butt|room for glutes|not better|didn'?t like the rear|align well|more definition|to tight|lines under the glutes|should be darker)"

SUBTLE = r"((subtle|subtly|hidden|invisible|understated|natural|slight|minor|small|little|lower-set|inside|in the seam)\W+(\w+\W+){0,2}(butt |bum |booty |bun |glute )?(scrunch\w*|srunch|crunch|glute sculpting|contour)|(scrunch\w*|srunch)\W+(\w+\W+){0,4}(subtle|invisible|not (super |too |very )?(visible|obvious|noticeable|dramatic|aggressive|intense|exaggerated|much)|isn'?t obnoxious|not bam|just (the right amount|enough)|without (it )?being (noticeable|too dramatic)|(in the seam )?so not visible)|can'?t tell there'?s scrunch|won'?t be obvious|overwhelming scrunch|not a visual scrunch)"
SURPRISE = r"(didn'?t (realise|realize|notice|see)|did not (notice|realise|realize|see)|wasn'?t visible|not visible in the pictures|didn'?t say on the website|no ?where in the description|more visible than in the pictures|can'?t see in photos|to be aware|have bum scrunch tho|has a scrunch butt)"

def sentences(t):
    return [s for s in re.split(r"[.!?;\n]+|\s-\s|—", t) if s.strip()]

def booty_hit(t):
    for s in sentences(t):
        if re.search(BODY, s) and re.search(POS, s) and not re.search(NEG, s):
            return True
    if re.search(r"(makes? (my|your|ur|the|her) (\w+ )?(bum|butt|booty|glutes|bottom|🍑)|(bum|butt|booty) (has never|is lifted)|lifts the booty|glutes? (pop|poppin|hopping|look amazing)|bootylicious|derri[eè]re looks)", t) or re.search(SUBTLE, t) or re.search(r"(scrunch\W+(\w+\W+){0,3}\*?chefs?'?s? kiss|fav\w* scrunch|(love|like|loving) (\w+ ){0,3}(the |that )?(scrunch|back detail\w*|back design|contour\w*|v-shape)|back design was too much but its actually what i like|scrunchie bum)", t):
        return True
    return False

rows = load('scrunch_positive_4_5.csv')
N = len(rows)
hits = [r for r in rows if booty_hit(txt(r))]
mention = [r for r in rows if re.search(BODY, txt(r))]
subtle = [r for r in rows if re.search(SUBTLE, txt(r))]
surprise = [r for r in rows if re.search(BODY, txt(r)) and re.search(SURPRISE, txt(r))]
print('N', N, 'body/scrunch mention', len(mention), 'booty praise', len(hits), f"{100*len(hits)/N:.1f}%", 'subtle', len(subtle), f"{100*len(subtle)/N:.1f}%", 'surprise', len(surprise))
sc = Counter(r['style_name'] for r in rows)
for lab, L in [('mention', mention), ('praise', hits), ('subtle', subtle)]:
    c = Counter(r['style_name'] for r in L)
    print(lab, ' | '.join(f"{s}:{c[s]}/{sc[s]}={100*c[s]/sc[s]:.0f}%" for s, _ in sc.most_common()))

mode = sys.argv[1] if len(sys.argv) > 1 else ''
if mode == 'hits':
    for r in hits:
        print(r['review_id'], '|', r['style_name'][:16], '|', txt(r)[:260].replace('\n', ' '))
if mode == 'notpraised':
    ids = {r['review_id'] for r in hits}
    for r in mention:
        if r['review_id'] not in ids:
            t = txt(r); m = re.search(BODY, t)
            print(r['review_id'], '|', t[max(0, m.start()-120):m.end()+120].replace('\n', ' '))
if mode == 'subtle':
    for r in subtle:
        t = txt(r); m = re.search(SUBTLE, t)
        print(r['review_id'], '|', r['style_name'][:16], '|', t[max(0, m.start()-80):m.end()+60].replace('\n', ' '))
if mode == 'surprise':
    for r in surprise:
        t = txt(r); m = re.search(SURPRISE, t)
        print(r['review_id'], '|', r['style_name'][:16], '|', t[max(0, m.start()-80):m.end()+80].replace('\n', ' '))
