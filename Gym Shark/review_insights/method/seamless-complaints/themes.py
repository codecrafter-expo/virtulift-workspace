import csv, sys, re, json, pickle
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
r = list(csv.DictReader(open(BASE + r'\review_insights\data\seamless_negative_1_3.csv', encoding='utf-8')))
N = len(r)


def txt(x):
    return (x['title'] + ' . ' + x['text']).lower().replace('\u2019', "'")


P = {}
P['see_through'] = r"see[\s-]*(?:right\s+|straight\s+|clean\s+|completely\s+|all\s+the\s+way\s+)?(?:t?h?r(?:ough|u|oug|ought)|trough|though|thought|thru|tru)\b|\bsheer\b|transparen|translucent|genomskinlig|doorzichtig|not\s+(?:\w+\s+){0,2}squat[\s-]*proof|n't\s+(?:\w+\s+){0,3}squat[\s-]*proof|far\s+from\s+squat[\s-]*proof|no\s+(?:longer\s+)?squat[\s-]*proof|squat[\s-]*proof\s*\?|more\s+squat[\s-]*proof|pass\s+(?:the\s+)?squat[\s-]*test|squat[\s-]*(?:test|proof)\s+fail|fail(?:ed|s)?\s+(?:the\s+)?squat|not\s+squat\s+friendly|(?:see|show(?:s|ed|ing)?|visible|seeing|expos\w*)\s+(?:\w+\s+){0,3}(?:underwear|knickers|thong|panties|undies|undergarments|tattoos?)\b(?!\s+lines?)|(?:thong|underwear|knickers|panties|undies)\s+(?:\w+\s+){0,2}(?:show(?:s|ed|ing)?\s+through|(?:is|was)\s+(?:\w+\s+)?visible)|not\s+(?:\w+\s+){0,1}squatproof|n't\s+squatproof"
P['pilling'] = r"\bpill(?:ing|ed|s|y|es)?\b|\bpiling\b|bobbl|bobbel|\bbobbles?\b|\bfuzz|\blint\b|\bballing\b|little\s+balls|fabric\s+balls|\bfluff(?:y|ing|ed)?\b|\bbubbl(?:ed|ing|es|y)\b"
P['holes_rips'] = r"\bholes?\b|\brip(?:s|ped|ping)?\b|\btear(?:s|ing)?\b|\btore\b|\btorn\b|\bsplit(?:s|ting)?\b|unravel|came\s+apart|coming\s+apart|come\s+apart|fell\s+apart|falling\s+apart|\bsnag|\bladder|\brunner\b|loose\s+threads?|pulled\s+threads?|threads?\s+(?:came|coming|pulled|loose|unravel)|stitch(?:ing|es)?\s+(?:\w+\s+){0,3}(?:came|coming|undone|loose|broke|out)|\bfray|\bburst|reikä|hajosi"
P['waistband_roll_slip'] = r"roll(?:s|ed|ing)?\s+(?:down|over)|\broll(?:s|ing)?\b|fold(?:s|ed|ing)?\s+(?:down|over)|waist\s*band\s+(?:\w+\s+){0,4}(?:fold|flip|slip|slid|fall|droop)|slip(?:s|ped|ping)?\s+down|slid(?:e|es|ing)?\s+down|fall(?:s|ing)?\s+down|fell\s+down|kept\s+falling|keep\s+(?:\w+\s+){0,1}(?:falling|slipping|sliding|rolling|pulling)|pull(?:ing)?\s+(?:them|it|the\s+waist\w*)?\s*up|hitch(?:ing)?\s+(?:them\s+)?up|shimmy|flip(?:s|ped)?\s+(?:down|over)|(?:won't|don't|doesn't|didn't|not)\s+stay\s+(?:up|in\s+place|put)|come\s+down|comes\s+down|coming\s+down|slide\s+down|sliding\s+down"
P['runs_small_tight'] = r"run(?:s|ning)?\s+(?:\w+\s+){0,2}small|(?:too|very|so|super|really|extremely|quite|painfully|way)\s+(?:\w+\s+)?(?:tight|small)\b|size\s+up\b|sizing\s+up|go\s+up\s+a\s+size|size\s+bigger|(?:fit|fits|fitted|came\s+up|come\s+up)\s+(?:very\s+|really\s+|super\s+|quite\s+|a\s+bit\s+|extremely\s+)?small|smaller\s+th[ae]n|not\s+true\s+to\s+size|sizes?\s+(?:have\s+|has\s+)?changed|suffocat|soffocat|can't\s+breathe|sausage|cutting\s+(?:into|off)|dig(?:s|ging)?\s+(?:in|into)"
P['runs_large_loose_saggy'] = r"run(?:s|ning)?\s+(?:\w+\s+){0,2}(?:big|large)|(?:too|very|so|really|way|quite|a\s+bit)\s+(?:big|large|loose|baggy)|\bbaggy\b|\bloose(?:r)?\b(?!\s+threads?)|\bsagg(?:y|ing|ed)\b|\bsags?\b|stretch(?:ed|es|ing)?\s+out|size\s+down|sized\s+down|sizing\s+down|bigger\s+than|larger\s+than|extra\s+fabric|excess\s+fabric|\bbagg(?:ing|y)\b|wrinkl"
P['too_long'] = r"too\s+long|(?:very|really|super|so|extremely|way|quite|bit|little|ridiculously|incredibly)\s+long\b|long\s+(?:in|on)\s+(?:the\s+)?(?:leg|body)|bunch(?:es|ing|ed|y)?\b|\bpetite\b|short\s+(?:girl|people|option|range|length)|drag(?:s|ging|ged)?\b|fold(?:ing)?\s+(?:the\s+)?bottom|extra\s+length|excess\s+length|longer\s+than"
P['too_short'] = r"too\s+short|(?:very|really|so|bit|little|quite)\s+short(?!\s+(?:girl|people|legs|person))|\bcropped\b|not\s+for\s+tall|(?:above|at)\s+(?:my|the)\s+ankle|\btall(?:er)?\s+(?:girls|people|women|option|length)|shorter\s+than|ankle\s+length|not\s+long\s+enough"
P['camel_toe_crotch'] = r"camel|crotch|\bgusset\b|pelvic|lady\s+parts|vagina|vulva|coochie|cooch|front\s+seam|v[\s-]*seam|front\s+area|between\s+(?:my|the)\s+legs|\bgroin"
P['thin_cheap_material'] = r"\bthin(?:ner)?\b|\bcheap(?:ly)?\b|flims|like\s+tights|poor(?:ly)?\s+made|poor\s+quality|bad\s+quality|low\s+quality|terrible\s+quality|awful\s+quality|quality\s+(?:is\s+)?(?:poor|bad|terrible|awful)|primark|mala\s+calidad"
P['quality_decline_vs_previous'] = r"quality\s+(?:has\s+)?(?:gone\s+down|dropped|decreased|declined|changed|went\s+down)|(?:not|isn't|aren't|wasn't|weren't)\s+(?:the\s+)?same\s+as|used\s+to\s+be|previous\s+(?:pair|pairs|version|ones|design|seamless|collection|model)|older\s+(?:pair|pairs|version|ones)|old\s+(?:pair|pairs|version|ones|vital|design|material|fabric)|original\s+(?:vital|ones|version|pair|design|seamless)|\b2\.0\b|new\s+(?:version|design|material|fabric|range|vital|model|style)|chang(?:ed|e)\s+(?:the\s+)?(?:material|fabric|design|sizing|fit)|bring\s+back|downgrade|years?\s+ago|last\s+year|compared\s+to\s+(?:my\s+)?(?:previous|older|old|other\s+pair)"
P['unflattering_shape'] = r"flatten|flat\s+(?:butt|bum|booty|bottom)|(?:butt|bum|booty)\s+(?:look|looks|looked)\s+flat|uni[\s-]*butt|unflattering|not\s+(?:very\s+|that\s+|as\s+)?flattering|n't\s+(?:very\s+|that\s+)?flattering|cellulite|every\s+(?:lump|bump|dimple)|shows?\s+everything|\bdeformed|botched|diaper|nappy|squash|squish|muffin\s*top|weird\s+(?:lines|shape|fit)|odd\s+(?:lines|shape|fit)|awkward|sits?\s+(?:too\s+|really\s+|very\s+|weird(?:ly)?\s+)(?:high|low)|scrunch|didn't\s+shape|doesn't\s+shape|not\s+shape"
P['low_compression_support'] = r"no\s+(?:tummy\s+control|compression|support|shap(?:e|ing)|hold)|not\s+(?:\w+\s+){0,2}(?:compressi\w+|supportive|sculpting|shaping|holding)|lack(?:s|ing)?\s+(?:of\s+)?(?:compression|support)|(?:little|zero|minimal|not\s+much|no\s+real|barely\s+any|any)\s+(?:compression|support|tummy\s+control)|nada\s+de\s+compresi|(?:doesn't|didn't|don't)\s+(?:hold|suck)\s+(?:\w+\s+){0,2}in|tummy\s+control"
P['sweat_patches'] = r"sweat\s*(?:patch|mark|stain|spot|line)s?|show(?:s|ed|ing)?\s+(?:\w+\s+){0,2}sweat|sweat\s+(?:\w+\s+){0,3}(?:show|visible|obvious)|peed|pee'd|wet\s+myself|wet\s+yourself|wet\s+(?:patch|spot|look)|sweat\s*proof\s+except"
P['colour_issue'] = r"(?:colou?r|shade)\s+(?:\w+\s+){0,4}(?:different|not\s+(?:the\s+)?same|not\s+as\s+(?:pictured|shown)|off\b|wrong|faded?|fading|dull|misleading)|different\s+(?:colou?r|shade)|(?:not|isn't|aren't|weren't|wasn't)\s+(?:\w+\s+){0,1}(?:black|navy|blue|green|brown|pink|purple|red|grey|gray)\b|\bfad(?:e|ed|ing)\b|\bdye\b|bleed|discolou?r|looks?\s+(?:more\s+)?(?:grey|gray|lighter|darker)|than\s+(?:in\s+)?(?:the\s+)?(?:picture|photo|image|pic)s?|(?:picture|photo|image|pic)s?\s+(?:\w+\s+){0,3}(?:different|misleading|not|don't|doesn't)|\bmarks?\s+on\b|stain"
P['logo_print_peel'] = r"logo\s+(?:\w+\s+){0,4}(?:peel|crack|came\s+off|coming\s+off|fell\s+off|fad|wash(?:ed)?\s+off|rub)|\bpeel(?:ing|ed|s)?\b"
P['uncomfortable_fabric'] = r"\bitch|scratch|\brough\b|\bstiff\b|irritat|\brub(?:s|bing|bed)?\b|\bchaf|uncomfort|not\s+(?:very\s+|that\s+|as\s+)?comfortable|n't\s+(?:very\s+|that\s+)?comfortable|no\s+air|not\s+breathable|\bhot\b|\bsmell|\bstink|plastic"
P['service_delivery'] = r"never\s+(?:\w+\s+){0,1}(?:received|arrived|got|came|delivered)|not\s+(?:yet\s+)?(?:received|arrived|delivered)|n't\s+(?:yet\s+|even\s+)?(?:received|arrived|come|got\s+(?:them|it|my))|still\s+(?:waiting|not|haven't)|deliver|courier|customer\s+(?:service|support|care)|\brefund|\blost\b|tracking|wrong\s+(?:size|item|colou?r|product|order)|sent\s+(?:me\s+)?(?:the\s+)?(?:wrong|same\s+size)|final\s+sale|non[\s-]*returnable|(?:can't|couldn't|cannot|unable\s+to)\s+(?:\w+\s+){0,1}return|return\s+(?:link|policy|process)|exchange|shipping|shipped|order\s+(?:hasn't|has\s+not|never|still)|package|parcel|out\s+of\s+stock|no\s+tags|fake"
P['price_value'] = r"for\s+the\s+price|for\s+(?:that|this)\s+price|\bprice\b|expensive|not\s+worth|worth\s+(?:the|it|\$)|waste\s+of\s+money|\bmoney\b|\bpaid\b|\bcost"

if __name__ == '__main__':
    comp = {k: re.compile(v) for k, v in P.items()}
    json.dump(P, open(BASE + r'\_agent_scratch\seamless-complaints\patterns.json', 'w'), indent=1)
    hits = defaultdict(list)
    for x in r:
        t = txt(x)
        for k, c in comp.items():
            if c.search(t):
                hits[k].append(x['review_id'])
    for k in P:
        print(f"{k:30s} {len(hits[k]):5d} {100*len(hits[k])/N:5.1f}%")
    pickle.dump(dict(hits), open(BASE + r'\_agent_scratch\seamless-complaints\hits.pkl', 'wb'))
