import csv, sys, re, json, random
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\keita\OneDrive\Desktop\Gym Shark\review_insights\data"
rows = list(csv.DictReader(open(BASE + r"\scrunch_positive_4_5.csv", encoding='utf-8')))
N = len(rows)

def txt(r):
    return (r['title'] + ' . ' + r['text']).lower().replace('\u2019', "'").replace('\u2018', "'")

THEMES = {
    'comfort': r"\b(comfy|comf\w*t\w*|confort\w*|comfortabel)\b",
    'soft_hand_feel': r"\b(soft\w*|butter\w*|silk\w*|smooth\w*|luxur\w*|second skin|velvet\w*|feels? (so |really |very )?(nice|amazing|great|good|lovely|incredible|expensive|premium))\b",
    'material_fabric_praise': r"\b(material|fabric|texture)\b",
    'flattering_looks': r"\b(flatter\w*|look(s|ed|ing)? (so |really |very |super |absolutely |just )?(great|good|amazing|fantastic|incredible|cute|beautiful|gorgeous|stunning|awesome|perfect|nice|lovely|flattering|fab\w*|epic)|make(s)? (me|my \w+|your \w+|you) look|shap(e|es|ing|ely|ed)\b|sculpt\w*|snatch\w*|contour\w*|accentuat\w*|curv\w*|figure|silhouette|hourglass|gorgeous|stunning|sexy)",
    'bum_scrunch_mention': r"(\bbum\b|\bbutt\b|\bbutts\b|booty|glute\w*|\bpeach\w*|derri[eè]re|backside|\bbum\w*\b|scrunch\w*|🍑|\bass\b|\brear\b|\bbehind\b|\bbottom\b(?!s))",
    'squat_proof_opaque': r"(squat[\s-]*(proof|pfroof|prof|poof|proff|proove|proven)|squatproof|see[\s-]*through|opaque|transparen\w*|sheer|no camel|not see)",
    'stays_put_no_roll': r"((don'?t|doesn'?t|didn'?t|won'?t|wont|dont|doesnt|didnt|no|not|never|without|zero|nothing)\s+(\w+\s+){0,3}(roll\w*|slip\w*|slid\w*|slide\w*|sag\w*|fall\w*|fell|mov(e|ing)|shift\w*|budg\w*|pull\w* (them )?up|dig\w*)|stay\w* (up|in place|put|where|high|on)|in place|no (need to )?(pull|adjust|hike)\w*|hold\w* (up|in place|everything|you|me|it all)|without (having to )?(pull|adjust)\w*)",
    'high_waist_waistband': r"(high[\s-]*(waist\w*|rise|rised)|waist\s*band|waistband|\bwaist\b|tummy|belly|stomach|\bmuffin)",
    'fit_praise': r"((perfect|great|good|amazing|excellent|nice|lovely|best|spectacular|awesome|fantastic|incredible|beautiful|ideal|wonderful|flattering|gorgeous|super)\s+fit|fit(s|ted|ting)?\s+(\w+\s+){0,2}(perfect\w*|great|well|amazing\w*|like a glove|so good|beautiful\w*|nicely|good|fantastic|like a dream|like a second skin|wonderful\w*|excellent\w*|true|lovely)|true to size|\btts\b|glove|fit is (\w+\s+)?(perfect|great|amazing|spot on|good|excellent|spectacular|fantastic))",
    'colour_praise': r"\b(colou?rs?|shade|hue)\b",
    'want_more_colours_or_pairs': r"((more|other|different|every|all|another|several|multiple|each|new|many) (the )?colou?rs?|in every colou?r|(second|third|fourth|2nd|3rd|another|two|three|four|five|several|multiple|\d+) pairs?|(buy|buying|bought|order|ordering|ordered|purchas\w*|get|getting|grab\w*|repurchas\w*|stock\w*)\s+(\w+\s+){0,3}(more|again|another|second|a second|them in|these in|it in)|will (\w+\s+)?(buy|purchase|order|be buying|be ordering|be purchasing|get)|need (\w+\s+){0,2}more|restock|collection|own (\w+\s+){0,2}pairs)",
    'favourite_best_ever': r"(favou?rite|\bfav\b|\bfave\b|\bfavs\b|best (\w+\s+){0,3}(leggings?|pants|tights|ever|i've|i have|purchase)|holy grail|obsess\w*|staple|go[\s-]to|10/10|chef'?s kiss|must[\s-]have|in love|never (\w+\s+)?(take|taking) (them|these) off|live in)",
    'stretch_compression_movement': r"(stretch\w*|compress\w*|flexib\w*|range of mo\w*|move (freely|with|easily|well)|freedom|mobility|supportive|support\w*|hold(s)? (you|me|everything|it all) in|tight in the right|sucks? (me |you |it )?in|snug)",
    'quality_durability': r"(quality|durab\w*|held up|hold(s|ing)? up|well[\s-]made|(wash|washes|washed|washing)\b|pill\w*|(\d|two|three|four|five|six|several|many) (years|yrs|months)|still (look|in great|in good|like new|holding)|last(s|ed|ing)? (\w+\s+)?(long|forever|years|well)|made (well|to last)|stitching)",
    'workout_performance': r"(\blift\w*|weight\w*|leg day|squat\w*(?![\s-]*(proof|pfroof|prof|poof|proff))|deadlift\w*|dead lift\w*|crossfit|cross fit|\bgym\b|workout\w*|work out|working out|train\w*|run\b|running|jog\w*|cardio|hiit|yoga|pilates|spin\b|cycling|hik\w*|sweat\w*|dance|powerlift\w*|bodybuild\w*|exercis\w*)",
    'everyday_versatile': r"(every\s*day|all day|daily|casual|lounge|lounging|errands|out and about|day[\s-]to[\s-]day|around the house|at home|rest day|walk\w*|travel\w*|brunch|school|work\b|office|athleisure|outfit|style\w*|going out|anywhere)",
    'confidence_compliments_feel': r"(confiden\w*|compliment\w*|feel (so |really |very |super )?(good|great|amazing|sexy|powerful|beautiful|cute|confident|like a|snatched|hot|fab\w*|strong)|\bsexy\b|\bhot\b|husband|boyfriend|\bwife\b|girlfriend|partner|noticed|asked (me )?where|turn(ing|s)? heads|feel(s)? (my )?best|my (butt|bum|booty|body) (has never|look)|love (how|the way) (i|my|they|it) (look|feel))",
    'value_price': r"(\bprice\w*|value|worth|afford\w*|cheap\w*|expensive|money|\bsale\b|\bdeal\b|discount\w*|bargain|\$\d|lululemon|\blulu\b|\balo\b|other brands|pricier|\bcost\w*|budget)",
    'length_height_fit': r"(short (girls?|girlies|peeps|people|length|legs|ladies|queens|women)|shorter (girls?|people|peeps|ladies|legs|women|gals|folk)|petite|\btall\b|taller|long legs|length (is |was )?(perfect|great|spot on|just right|good)|perfect length|inseam|(\d)\s*(ft|foot|'|’|\")\s*\d*|\d{3}\s?cm|not too (long|short)|hit(s)? (right|perfectly|at the ankle)|ankle)",
    'flare_style': r"(flare\w*|boot\s*cut|bootcut|bell[\s-]bottom)",
    'breathable_light': r"(breath\w*|wick\w*|\bcool\b|lightweight|light weight|\blight\b|\bthin\b|not (too )?(thick|hot)|sweat[\s-]proof|doesn'?t show sweat|no sweat marks|dry)",
    'tummy_control_snatched': r"(snatch\w*|tummy|belly|stomach|muffin|suck\w* (me |you |it |everything )?in|holds? (me |you |everything |it all )?in|cellulite|smooth\w* (out|over)|hide\w*|hides|slimming|slim\w*)",
}

def matches(pattern, t):
    return re.search(pattern, t, flags=re.I) is not None

res = {}
style_ct = Counter(r['style_name'] for r in rows)
for name, pat in THEMES.items():
    hits = [r for r in rows if matches(pat, txt(r))]
    by_style = Counter(r['style_name'] for r in hits)
    res[name] = hits
    print(f"{name:32s} {len(hits):4d}  {100*len(hits)/N:5.1f}%")
    for s, c in by_style.most_common():
        if style_ct[s] >= 10:
            print(f"     {s[:34]:34s} {c:4d}/{style_ct[s]:<4d} {100*c/style_ct[s]:5.1f}%")

if len(sys.argv) > 1:
    name = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    random.seed(seed)
    hits = res[name]
    samp = random.sample(hits, min(k, len(hits)))
    print('\n=== SAMPLE', name)
    for r in samp:
        t = txt(r)
        m = re.search(THEMES[name], t, flags=re.I)
        s = max(0, m.start() - 110); e = min(len(t), m.end() + 110)
        print(r['review_id'], '|', r['style_name'][:20], '|', r['stars'], '|', '...' + t[s:e].replace('\n', ' ') + '...')
