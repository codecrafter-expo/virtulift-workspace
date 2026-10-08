import csv, sys, re, json, random
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')

BASE = r"C:\Users\keita\OneDrive\Desktop\Gym Shark\review_insights\data"

def load(name):
    return list(csv.DictReader(open(BASE + '\\' + name, encoding='utf-8')))

def txt(r):
    return (r['title'] + ' . ' + r['text']).lower().replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"')

BODY = r"(\bbum\b|\bbums\b|\bbutt\b|\bbutts\b|\bbut\b(?= scrunch)|booty|bo\*\*ty|glute\w*|gluteus|\bpeach\w*|derri[eè]re|backside|🍑|\bass\b|\bassets\b|\brear\b|\bbottom\b(?!s)|\bbehind\b|\bbum\w*\b(?<!bummer)|scrunch\w*|srunch|butt crunch|ruching|bun scrunch)"
POS_SHAPE = r"(look\w*|lift\w*|pop\w*|shap\w*|sculpt\w*|flatter\w*|enhanc\w*|accentuat\w*|hug\w*|round\w*|peachy|perfect\w*|great|amazing|good|better|best|cute|contour\w*|definition|defin\w*|hopping|bootylicious|apple|love\w*|nice\w*|lovely|fab\w*|incredible|effective|on point|well made|subtle|invisible|hidden|highlight\w*|show\w* off|epic|fantastic|beautiful\w*|gorgeous|sexy|separat\w*)"

THEMES = {
    # 1 comfort
    'comfort': (r"\b(comfy|comfiest|comf\w*t\w*|confort\w*|vomfortable|comortable)\b",
                r"(not|isn'?t|aren'?t|wasn'?t|un|less|bit|slightly|little)\s*(very\s+|so\s+|super\s+|that\s+|too\s+)?comf"),
    # 2 soft / buttery hand-feel
    'soft_buttery_feel': (r"\b(soft\w*|butter\w*|silk\w*|smooth\w*|luxur\w*|second[\s-]skin|skin[\s-]like|velvet\w*|feels? (so |really |super |very |absolutely )?(nice|amazing|great|good|lovely|incredible|expensive|premium|luxurious|dreamy|heavenly))\b", None),
    # 3 flattering / looks good overall
    'flattering_looks_good': (r"(flatter\w*|look(s|ed|ing)? (so |really |very |super |absolutely |just |even )?(great|good|amazing|fantastic|incredible|cute|beautiful|gorgeous|stunning|awesome|perfect|nice|lovely|fab\w*|epic|better|sleek|elegant\w*)|make(s)? (me|my \w+|your \w+|you|ur \w+) (look|have|feel snatched)|\bshap(e|es|ing|ely)\b|sculpt(ing|s|ed)\b|snatch\w*|contour\w*|accentuat\w*|(hug|highlight|accentuate|show)\w* (\w+ ){0,2}curves|compliments? (the |my |your )?(figure|body|shape)|silhouette|gorgeous|stunning|\bsexy\b|in (all )?the right places|hug\w* (\w+ ){0,3}(right|perfect)\w*)", None),
    # 4 booty shaping / scrunch praise (body term near positive shaping term, either order)
    'booty_shaping_scrunch_praise': (BODY + r".{0,70}?" + POS_SHAPE + r"|" + POS_SHAPE + r".{0,40}?" + BODY + r"|bootylicious|lifts? the booty|booty pop|glutes? (pop|poppin|hopping)", None),
    # 5 squat proof / opaque
    'squat_proof_opaque': (r"(squat[\s-]*(proof|pfroof|prof|poof|proff|proove|test)|squatproof|(not|n'?t|never|no|zero|nothing) (\w+ ){0,2}(see[\s-]*(through|thru)|sheer|transparent)|opaque|see[\s-]?through\W+(\w+\W+){0,2}(not|no)\b|none of them are sheer|no shiny see through)",
                           r"((not|n'?t|isn'?t|aren'?t|wasn'?t|weren'?t|mostly|might not be)\s+(fully\s+|100%\s+|completely\s+|very\s+|be\s+)?(squat[\s-]*proof|squatproof)|wish(ed)? (they|it) (were|was) (squat[\s-]*proof)|(is|are|were|was|slightly|bit|little|very|quite) see[\s-]*through|deep squat proof so keep)"),
    # 6 stays put / high waist that stays up / snatched waist
    'stays_up_high_waist': (r"((don'?t|doesn'?t|didn'?t|won'?t|wont|dont|doesnt|didnt|does not|do not|did not|no|not|never|without|zero|nothing)\s+(\w+\s+){0,3}(roll\w*|slip\w*|slid\w*|slide\w*|sag\w*|fall\w*|fell|mov(e|es|ing)( around)?|shift\w*|budg\w*|bunch\w*|dig\w*|curl\w*)|stay(s|ed)? (up|in place|put|high)|stayed in place|in place|(need|needing|have|having|constantly) (\w+ ){0,2}(pull|adjust|tug|hike)\w*|high[\s-]*(waist\w*|wasted|rise|rised)|tummy control|snatch\w*|waist\s*band (is|was|feels|has|stays|sits)\s+(\w+\s+){0,2}(great|comfortable|perfect|amazing|supportive|flattering|excellent|nice|good|snatching|secure|minimal)|(love|like) (the|how|that) (\w+\s+){0,3}(waist|waistband|rise)|secure)",
                            r"((?<!n't )(?<!not )(?<!nt )(?<!never )(?<!no )(rolls?|rolled|rolling|slips?|slipped|slipping|slides?|sliding|falls?|falling) (down|a bit|a little|a tiny)|start to slip|slight slipping|keep slipping|too high[\s-]waist\w*|(wish|prefer) (\w+ ){0,3}(more )?high|not (\w+ )?high[\s-]*waist|isn'?t high|not enough tummy|no tummy control)"),
    # 7 fit praise / true to size
    'fit_true_to_size': (r"((perfect|great|good|amazing|excellent|nice|lovely|best|spectacular|awesome|fantastic|incredible|beautiful|ideal|wonderful|flattering|gorgeous|super|brilliant)\s+fit|fit(s|ted|ting)?\s+(\w+\s+){0,2}(perfect\w*|great|well|amazing\w*|like a glove|so good|beautiful\w*|nicely|fantastic|like a dream|like a second skin|wonderful\w*|excellent\w*|true|lovely|like butter|exactly)|true[\s-]to[\s-]size|\btts\b|like a glove|fit is (\w+\s+)?(perfect|great|amazing|spot on|good|excellent|spectacular|fantastic)|(love|like) (the|how) (\w+ )?fit)",
                          r"not true to size|isn'?t true to size"),
    # 8 stretch / compression / support
    'stretch_compression_support': (r"(stretch\w*|streach\w*|strech\w*|compress\w*|flexib\w*|range of mo\w*|moves? with (you|me)|move (freely|easily|well|confidently)|supportive|support(s|ed)?\b|\bsnug\b|sucks? (me |you |it )?in|hold(s)? (you|me|everything|it all) in|hugs? (you|me|my|your|the|all|in)|hold you tight)",
                                     r"(not|n'?t|wish(ed)?|more|less|lack|little)\s+(\w+\s+){0,2}(compress|support|stretch)\w*|too (compress|stretch|snug)\w*"),
    # 9 favourite / best ever / staple
    'favourite_best_ever': (r"(favou?rite|\bfav\b|\bfave\b|\bfavs\b|best (\w+\s+){0,3}(leggings?|legging's|leggins|pants|tights|flares|bottoms|ever|i've|i have|purchase|gymshark|gs|gym)|holy grail|obsess\w*|\bstaple\b|go[\s-]to|10/10|chef'?s kiss|must[\s-]have|in love|live in (them|these)|don'?t want anything else|only (leggings|ones|pair|style) (i|that)|never had better|please don'?t (get rid|discontinue)|hope these never)", None),
    # 10 repurchase / multiple pairs / every colour
    'repurchase_multiple_pairs': (r"((more|other|different|every|all|another|several|multiple|each|many|the rest of the) (the )?colou?r(s|ways|options)?|in every colou?r|(second|third|fourth|2nd|3rd|4th|another|two|three|four|five|several|multiple|\d+) pairs?|(buy|buying|bought|brought|order|ordering|ordered|purchas\w*|get|getting|grab\w*|repurchas\w*)\s+(\w+\s+){0,3}(more|again|another|a second|them in|these in|it in|same ones)\b(?! reviews)|will (\w+\s+)?(buy|purchase|order|repurchase|be buying|be ordering|be purchasing|get)|need (\w+\s+){0,2}more|restock|(have|own) (them |these )?in (\w+\s+){0,2}colou?rs|have (\w+\s+){0,2}pairs|repeat (buy|pairs|purchase))", None),
    # 11 colour love
    'colour_love': (r"((love|loved|loving|like|beautiful|gorgeous|stunning|lovely|pretty|vibrant|nice|great|good|amazing|perfect|cute|rich|fav\w*|obsessed|wow|bright|deep|so pretty|fun|rare)\W+(\w+\W+){0,3}colou?r\b|colou?rs?\W+(\w+\W+){0,3}(so |really |very |absolutely |super )?(beautiful|gorgeous|stunning|lovely|pretty|vibrant|nice|great|good|amazing|perfect|cute|rich|wow|to die for|even better|a show ?stopper|show stopper|fab\w*|💙|👌)|colou?r (\w+\s+){0,2}(pops|is everything)|(stunning|gorgeous|beautiful|vibrant|pretty) (\w+ )?(pink|blue|green|brown|red|purple|burgundy|wine|plum|cherry|sage|lilac|shade|print|pattern|camo)|love (the|this) (\w+ )?(pink|blue|green|brown|red|purple|burgundy|wine|plum|cherry|sage|lilac|shade|print|pattern|camo))",
                    r"(wrong colou?r|colou?r (was|is) (a (little|bit) )?(more|darker|lighter|different)|lighter colou?rs have|didn'?t love this pattern)"),
    # 12 quality / durability
    'quality_durability': (r"((great|good|amazing|excellent|high|premium|top|best|superb|fantastic|really good|very good|nice|lovely|incredible|perfect|quality|awesome|brilliant|impressive|better) quality|quality (is|was|feels|of|on)? ?(\w+ )?(great|good|amazing|excellent|fantastic|top|superb|incredible|perfect|brilliant)|(love|loved) the quality|qualit+y (purchase|leggings|product)|^quality|durab\w*|held up|hold(s|ing)? up (really |so |very |pretty )?well|still (look|looks|looking) (like new|good as new|good|great|new)|well[\s-]made|(wash|washes|washed|washing) (well|great|nicely|really well)|after (\w+ )?(wash|washes|washing)|feel(s)? (high[\s-]quality|expensive|premium|luxur\w*)|(years|yrs) now|lasts? longer|for (over )?(\d|two|three|four|five) years|don'?t feel like they are going to pill)",
                           r"(wish they lasted|don'?t hold up|pill(s|ed|ing)? (quite|easily|a bit)|hole appeared|quality is ok|not as durable|n'?t (\w+ )?durable|unsure if)"),
    # 13 confidence / compliments / feel good
    'confidence_compliments': (r"(confiden\w*|(get|got|getting|lots of|many|so many|receive\w*) (\w+ )?compliments|compliments (every|from|on|when)|feel(s|ing)? (so |really |very |super )?(sexy|good in|great in|amazing in|powerful|beautiful|confident|snatched|strong|my best|secure)|made me feel good|make(s)? (me|you) feel (good|great|snatched|confident|sexy|amazing)|(husband|boyfriend|partner|fianc\w*) (\w+ ){0,3}(noticed|compliment\w*|said|loves)|best i'?ve ever looked|never looked better|heads? turn|does not stay unnoticed|booty confidence)", None),
    # 14 value / worth the price
    'value_worth_price': (r"(worth (it|every|the)|(great|good|fair|fantastic|amazing|better|best) (price|value|deal)|price (is|was) (\w+ )?(fair|great|good|right)|sale price|half the price|twice the price|cheaper|better (price|than lulu\w*)|as good as lulu\w*|than lulu\w*|lululemon|\blulu\b|lulu\w* align|like a \w+ align|other (\w+ )?(more )?expensive brands|feel (really |so )?expensive|great value|good value|value for money|black friday|in the sale|on sale|\bsale\b|bargain)",
                          r"(wouldn'?t pay full price|would not pay full price|considering the price|frustrated with the pric)"),
    # 15 length options / petite-tall
    'length_options_fit_height': (r"((perfect|great|good|right|ideal|spot[\s-]on|best) length|length (is|was) (\w+ )?(perfect|great|good|spot on|just right|ideal|perfectly fine)|short (length|leg|option|version|size) (\w+ ){0,3}(perfect\w*|great|amazing|work)|(carried|come|comes|available|option) in (a )?short|petite (size|length|option|is|leggings) (\w+ ){0,3}(perfect\w*|great)|option for (us )?short|different lengths?|length options|(short|shorter|petite|tall)[\s-](girl\w*|peeps|ladies|people|queens|lady) (friendly|approved)|(tall|short|shorter|petite)[\s-]friendly|for (us |the )?(short|shorter|tall|petite)[\s-]?(girl\w*|peeps|ladies|people)|finally something to fit the short|long enough|not too (long|short)|plenty long|cover my ankles|aren'?t short on me|finally something to fit the short|perfect for a tall|(doesn'?t|does not) drag|good length)",
                                   r"(not long enough|too (long|short)|a bit short|very short|kinda ankle length|would appreciate a line for tall)"),
    # 16 versatility gym + everyday
    'versatile_gym_to_everyday': (r"(every\s*day|all day|daily|casual\w*|lounge|lounging|errands|out and about|day[\s-]to[\s-]day|around the house|at home|rest days?|walks?\b|walking|travel\w*|multi[\s-]use|any activity|all activities|any workout|outside the gym|gym (or|and|to) (work|casual|everyday|errands|lounging|brunch)|or (even )?wear (them )?casual\w*|with a casual outfit|to work\b|lifting and (cardio|running)|cardio and (weight|lifting|weights)|lift(ing)? (and|&|/) (run|running|cardio)|running,? (gym|lifting)|gym,? (run|walks)|weightlifting as well as cardio|as well as when weightlifting)", None),
}

def has(pat, t):
    return re.search(pat, t, flags=re.I | re.S) is not None

def classify(rows):
    out = defaultdict(list)
    for r in rows:
        t = txt(r)
        for name, (pat, neg) in THEMES.items():
            if has(pat, t):
                if neg and has(neg, t):
                    # keep only if a positive match occurs that is not inside the negated span: simple rule -> drop if every positive match overlaps a negation span
                    negspans = [m.span() for m in re.finditer(neg, t, flags=re.I | re.S)]
                    ok = False
                    for m in re.finditer(pat, t, flags=re.I | re.S):
                        s, e = m.span()
                        if not any(ns <= s < ne or ns < e <= ne or (s <= ns and e >= ne) for ns, ne in negspans):
                            ok = True
                            break
                    if not ok:
                        continue
                out[name].append(r)
    return out

if __name__ == '__main__':
    rows = load('scrunch_positive_4_5.csv')
    N = len(rows)
    out = classify(rows)
    style_ct = Counter(r['style_name'] for r in rows)
    mode = sys.argv[1] if len(sys.argv) > 1 else 'counts'
    if mode == 'counts':
        for name in sorted(THEMES, key=lambda k: -len(out[k])):
            hits = out[name]
            print(f"{name:32s} {len(hits):4d}  {100*len(hits)/N:5.1f}%")
            bs = Counter(r['style_name'] for r in hits)
            line = []
            for s, _ in style_ct.most_common():
                if style_ct[s] >= 12:
                    line.append(f"{s.split(' ')[0][:6]}{'-'+s.split(' ')[1][:4] if s.startswith('Whitney') or s.startswith('Adapt') or s.startswith('Gymshark') else ''}:{bs[s]}/{style_ct[s]}={100*bs[s]/style_ct[s]:.0f}%")
            print('     ' + ' | '.join(line))
    elif mode == 'sample':
        name = sys.argv[2]; k = int(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
        random.seed(seed)
        hits = out[name]
        pat = THEMES[name][0]
        for r in random.sample(hits, min(k, len(hits))):
            t = txt(r)
            m = re.search(pat, t, flags=re.I | re.S)
            s = max(0, m.start() - 90); e = min(len(t), m.end() + 90)
            print(r['review_id'], '|', r['style_name'][:18], '|', t[s:e].replace('\n', ' '))
    elif mode == 'misses':
        # reviews NOT matched by theme but containing a looser pattern
        name = sys.argv[2]; loose = sys.argv[3]; k = int(sys.argv[4])
        ids = {r['review_id'] for r in out[name]}
        c = 0
        for r in rows:
            t = txt(r)
            if r['review_id'] not in ids and re.search(loose, t, flags=re.I):
                m = re.search(loose, t, flags=re.I)
                s = max(0, m.start() - 100); e = min(len(t), m.end() + 100)
                print(r['review_id'], '|', r['style_name'][:18], '|', t[s:e].replace('\n', ' '))
                c += 1
                if c >= k: break
        print('total loose misses:', sum(1 for r in rows if r['review_id'] not in ids and re.search(loose, txt(r), flags=re.I)))
    elif mode == 'dropped':
        name = sys.argv[2]
        pat, neg = THEMES[name]
        ids = {r['review_id'] for r in out[name]}
        for r in rows:
            t = txt(r)
            if r['review_id'] not in ids and has(pat, t):
                m = re.search(pat, t, flags=re.I | re.S)
                s = max(0, m.start() - 100); e = min(len(t), m.end() + 100)
                print(r['review_id'], '|', t[s:e].replace('\n', ' '))
