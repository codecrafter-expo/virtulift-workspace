import sys, csv, re, json, collections
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
rows = list(csv.DictReader(open(BASE + r'\review_insights\data\seamless_positive_4_5.csv', encoding='utf-8')))
N = len(rows)

def T(r):
    t = (r['title'] + ' || ' + r['text']).lower().replace('\u2019', "'").replace('\u2018', "'")
    # neutralise product names that contain theme words
    t = re.sub(r"soft[\s-]?sculpt", "ssname", t)
    t = re.sub(r"lift seamless", "lsname", t)
    t = re.sub(r"every[\s-]?day seamless", "esname", t)
    return t

NEG = r"(?:\b(?:not|never|no|isn'?t|aren'?t|don'?t|doesn'?t|didn'?t|won'?t|wasn'?t|weren'?t|wouldn'?t|can'?t|couldn'?t)\b|n't\b)"

def has(pat, t):
    return re.search(pat, t) is not None

def has_guarded(pat, t, guard_pre, win=25):
    """True if any match of pat is NOT preceded (within win chars, same clause) by guard_pre."""
    for m in re.finditer(pat, t):
        pre = t[max(0, m.start() - win):m.start()]
        pre = re.split(r"[.!?;]|\bbut\b|\|\|", pre)[-1]
        if not re.search(guard_pre, pre):
            return True
    return False

# ---------------- theme patterns ----------------
PAT = {}
PAT['comfort'] = r"\b(comf(y|ier|iest|ortabl[ey]|ortably|ort)|cozy|cosy)\b"
PAT['soft'] = r"\b(soft(er|est|ness)?|butter(y)?|silky|second[\s-]skin|like (i'?m |you'?re |i am |you are )?(not )?wearing nothing|feels? like nothing|weightless)\b"

PAT['fit'] = r"(fit(s|ted|ting)?\s+(so |really |very |just |absolutely )?(perfect\w*|great|well|amazing\w*|beautiful\w*|like a glove|nicely|lovely|good|fantastic|incredibl\w*|brilliant\w*|spot on)|perfect(ly)?[\s-]fit\w*|(great|good|amazing|lovely|nice|excellent|fantastic|flattering|brilliant|awesome) fit|fit (is|was) (so |really |just )?(perfect|great|amazing|spot on|good|lovely|fantastic))"
PAT['tts'] = r"(true to size|\btts\b|size (guide|chart) (is |was )?(spot on|accurate|correct|perfect)|fits? to size|(size|sizing) (is |was )?(spot on|perfect|accurate))"

PAT['quality'] = r"\b(quality|well[\s-]made|made (so )?well|sturdy|durab\w*|hold(s)? up|held up|last(s|ed)? (a long time|for years|years|ages|well)|wash(es|ed)? (so |really )?(well|great|nicely|beautifully)|(many|several|multiple|lots of|countless) wash\w*|(not|never|haven'?t|hasn'?t|didn'?t|don'?t) (lost|lose) (their|its|any)? ?shape|(hold|holds|kept|keep|keeps|maintain) (their|its) shape|(no|hasn'?t|haven'?t|didn'?t|doesn'?t|don'?t|without) pill\w*)\b"
PAT['thick'] = r"\b(thick(er|ness)?|heavy[\s-]?weight|substantial)\b"

PAT['flatter'] = r"\b(flatter\w*|sculpt(s|ed|ing)?|snatch\w*|shap(es|ing|ed)|shape (you|my|your|the body|everything|well|nicely)|contour(s|ed|ing)?|(my|your|her) figure|hug(s|ging)? (all |in all |my |your |the )?(curves|right)|accentuat\w*|(look|looks|looked|looking) (so |really |very |absolutely )?(great|amazing|good|incredible|fantastic|perfect|gorgeous|stunning|fab\w*|lovely|nice|sexy|snatched))\b"
BUTT = r"(bum|butt|booty|glutes?|peach|derriere|backside|caboose|tush|bottom|behind)"
POSB = r"(look\w*|lift\w*|shap\w*|pop\w*|perk\w*|round\w*|accentuat\w*|highlight\w*|sculpt\w*|flatter\w*|great|amazing|incredible|fantastic|nice|good|defin\w*|enhanc\w*|gains|pump|juicy|fire)"
PAT['butt'] = r"\b" + BUTT + r"\b[^.!?|]{0,35}\b" + POSB + r"|\b(lift\w*|shap\w*|accentuat\w*|highlight\w*|sculpt\w*|flatter\w*|enhanc\w*|defin\w*|show\w* off|pop)\b[^.!?|]{0,25}\b" + BUTT + r"\b"

PAT['superlative'] = r"(best (\w+ )?(leggings?|tights|pants|gym ?wear|purchase)|favou?rites?|\bfaves?\b|\bfav\b|(my|new|a|the|are|is) go[\s-]?to\b|go-to|holy grail|obsessed|never (buy|wear) (another|any other)|only (leggings|ones|pair) i (buy|wear)|all i (wear|buy)|10/10|game[\s-]?changer|must[\s-]have)"

PAT['repeat_owned'] = r"((second|2nd|third|3rd|fourth|4th|fifth|5th|another|\b\d+\b|two|three|four|five|six|seven|eight|nine|ten|multiple|several|many|few) (more )?pairs?|\bre[\s-]?(purchas|order|bought)\w*|(i have|i've got|i own|i've bought|already have|now have|now own|got) (them |these |this |it )?in (\d+|two|three|four|five|six|every|all|several|multiple|different|a few|many|both)|(i have|i own|i've got|i've bought|bought|have) (\d+|two|three|four|five|six|several|multiple|many|so many) (colou?rs|of these|of them|pairs)|in (\d+|two|three|four|five|six|several|multiple|different) (other )?colou?rs|add(ed|ing)? to my collection|my collection)"
PAT['repeat_intent'] = r"((buy|buying|order|ordering|purchas\w*|get|getting|grab\w*)\s+(them |these |some |a few |one |it |a pair )?(more|again|another|in (every|each|all|other|more|different)|every colou?r|all( the| of the)? colou?rs)|(want|need|get|getting|buy|buying|order|ordering|collect\w*) (them |these |it )?in (every|each|all|other|more|different)( of the| the)? colou?rs?|will (definitely |def |defo |deffo |be |100% )*(buy|order|purchas|get|repurchas)\w*|would (definitely |def )?(buy|order|purchase|repurchase)\w* (again|more|another|them again)|stock(ed)? up|every colou?r|all (the |of the )?colou?rs)"

PAT['colour'] = r"((love|loving|beautiful|gorgeous|lovely|nice|great|pretty|stunning|vibrant|rich|cute|perfect|amazing|fun|favou?rite|obsessed with|bright|pop of|unique) (the |this |that |these |my |her )?(colou?rs?|shades?|hue|marl|fleck|print|pattern|colou?rway)|(colou?rs?|shades?|pattern|print|marl|fleck|colou?rway) (is|are|was|were|looks?) (so |really |very |just |absolutely |super |even )?(beautiful|gorgeous|lovely|nice|great|pretty|stunning|vibrant|rich|perfect|amazing|fun|cute|true|exactly|same|bright|beaut\w*|to die|more stunning|unique|flattering))"

PAT['support'] = r"\b(support(ive|s)?|compress\w*|hold(s|ing)? (you|me|everything|it all|my \w+|your \w+|the \w+)? ?in\b|suck(s|ed)? (you|me|it|everything|my \w+)? ?in|tucks? (you|everything|me)? ?in|tummy control|stomach control|belly control)\b"
PAT['stretch'] = r"\b(stretch(y|es|iness)?|flexib\w*|range of mo(tion|vement)|move (freely|with)|(not|doesn'?t|don'?t|didn'?t|without) restrict\w*|unrestrict\w*|easy to move|moveable|movable)\b"

PAT['stay_put'] = r"(stay(s|ed|ing)? (up|put|in place|where)|(do(es)?n'?t|did ?n'?t|do not|does not|did not|won'?t|never|without) (roll|fall|slide|slip|ride|move|budge|sag|come down|drop|creep)\w*|(no|without|zero) (roll\w*|slip\w*|slid\w*|sagg\w*|pulling|adjust\w*|falling|hiking|readjust\w*|tugg\w*|fidget\w*)|no need to (pull|adjust|readjust|hike)|(not|never|didn'?t|don'?t) (have|having|need|needing|needed) to (pull|adjust|hike|readjust|tug)|holds? in place|keeps? (everything |them |it )?in place)"
PAT['waist_pos'] = r"((love|great|perfect|comfortable|comfy|amazing|nice|wide|thick|good|best|like|flattering) (the |that |how |a |this )?(high |wide |thick |thick high |big )?(waist ?band|waist|high[\s-]?waist\w*|high[\s-]?rise)|waist ?band (is|was|feels|sits|holds|stays) (so |really |very |super |nice and )?(great|perfect|comfortable|comfy|amazing|nice|wide|thick|good|flattering|supportive|firm|secure|high|snug))"

PAT['versatile'] = r"(every[\s-]?day (wear|use|errands|life|activities|legging|outfit|wearing)|wear (them |these |it )?(every ?day|daily|everywhere|anywhere|all day|out|casually|to work|outside)|errands|casual\w*|lounge|lounging|out and about|all day|day[\s-]to[\s-]day|travel\w*|versatil\w*|streetwear|athleisure|(outside|out) of the gym|outside (the )?gym|in and out of the gym|gym (and|or|to) (everyday|casual|errands|brunch|work|lounging|going out|out|daily|home)|just for the gym|brunch|work from home|any (activity|occasion|sport)|all (activities|types of)|with (anything|everything)|go with everything|rest days?|going out)"

# minor
PAT['breathe'] = r"\b(breath(able|ability)|sweat[\s-]?(proof|wicking|resistant)|wick(s|ing)|(hide|hides|hid|hiding|don'?t show|doesn'?t show|didn'?t show) (the |my |any )?sweat|sweat (does ?n'?o?t|doesn'?t|won'?t|didn'?t|does not|did not) show|lightweight|light ?weight|airy|quick[\s-]dry\w*|keeps? (me|you) cool)\b"
PAT['length'] = r"((perfect|great|good|right|ideal|nice|spot[\s-]on) (leg )?length|length (is|was) (perfect|great|good|spot on|just right|ideal|fine)|long enough|(fit|fits|work|great|perfect|good) (for )?(tall|long[\s-]legged)|as a (tall|taller)|i'?m (tall|quite tall)|tall (girl|girls|girlies|women|woman|people|person|ladies)|long legs|long-legged)"
PAT['value'] = r"\b(worth (it|the|every|buying|the money|the price|the hype)|(good|great|reasonable|fair|amazing) price|price (is|was) (great|good|right|reasonable|fair)|value|affordab\w*|bargain|(on|in the|a) sale)\b"
PAT['compliments_conf'] = r"\b(compliment(s|ed)|confiden(t|ce)|sexy|feel(s|ing)? (so |really |very |super )?(cute|beautiful|strong|snatched|pretty|hot|powerful|good about)|heads? turn|lumps|cellulite)\b"
PAT['no_scrunch_pref'] = r"((no|without|w/o|don'?t have|doesn'?t have|not have|minus|free of)( a| the| any| that| an)?( visible| obvious| awkward\w*| full)?( bum| butt| booty)?[\s-]scrunch|(no|without|w/o)( a| the)?( bum| butt| booty)? scrunchy|not a fan of (the )?(bum |butt |booty )?scrunch|scrunch[\s-]?free|aren'?t a fan of the bum scrunch)"
PAT['other_brand'] = r"\b(lulu\w*|athleta|nike|fabletics|sweaty ?betty|aybl|vuori|nvgtn|oner|other brands?|every brand)\b"
PAT['gift'] = r"\b(gift(ed)?|present|christmas|xmas|birthday|for my (daughter|girlfriend|wife|granddaughter|niece|mum|mom|sister))\b"

GUARD = {
    'comfort': r"(not|n't|un|less) (very |that |so |feel |really )?$",
    'colour': r"(don'?t|do not|didn'?t|not|n'?t)\s*$",
    'stretch': r"(not|n't|no|lost|lose|loose|lack)\s*(very |that |much |so |their |enough |of )?$",
    'stay_put': r"((don'?t|doesn'?t|do not|won'?t|didn'?t|not|wish they)\s*(really |always |quite )?|\bto )$",
    'support': r"(not|n't|more|less|no|minimal|lack of|expecting a bit more|wish|little|not as)\W*(very |enough |much |that |a bit |a lot of )?$",
    'fit': r"(not|n'?t|doesn'?t|don'?t|didn'?t)\s*(\w+ )?$",
}

# ---------------- opacity classifier ----------------
CORE = r"(squat[\s-]?(?:proof|safe|approved)|squatproof|squat test|see[\s-]?(?:through|thru)|seethrough|see though|\bsheer\w*|transparent|\bopaque|(?:full|good|great|complete) coverage|anti[\s-]see[\s-]?through|show(?:s|ing)? (?:my |your |any )?(?:underwear|thong|knickers))"

def opacity(t):
    aff = cav = False
    for m in re.finditer(CORE, t):
        core = m.group(0)
        pre_full = t[max(0, m.start() - 45):m.start()]
        pre = re.split(r"[.!?;,]|\bbut\b|\|\||\bhowever\b|\bthough\b", pre_full)[-1]
        post = t[m.end():m.end() + 30]
        if re.match(r"(squat[\s-]?(proof|safe|approved)|squatproof)", core):
            if re.search(r"\b(if|whether|unless|looking for|hoping|worried|afraid|scared|concerned|nervous|reviews?|said|say|mentioned)\b", pre):
                continue
            if re.search(r"(" + NEG + r"|\bwish|\bsemi|\balmost|\bmostly|\bnearly|\bhardly|\b\d{1,2} ?%)\W*(\w+\W+){0,2}$", pre) and not re.search(r"\bnot only\b", pre):
                cav = True
            else:
                aff = True
        elif core == 'squat test':
            if re.search(r"(fail\w*|n'?t pass|not pass)", pre):
                cav = True
            elif re.search(r"pass\w*", pre):
                aff = True
        elif re.match(r"(opaque|(full|good|great|complete) coverage|anti)", core):
            if re.search(NEG, pre):
                cav = True
            else:
                aff = True
        else:  # see-through / sheer / transparent / shows underwear
            if re.search(r"\b(worried|afraid|scared|concerned|nervous|fear\w*|thought|reviews?|mentioned|said|say|heard|worry|expect\w*|people|others|some)\b", pre):
                continue
            m2 = re.search(r"(" + NEG + r"|\bzero\b|\bwithout\b|\bnon\b|\bnor\b)((?:\W+[\w%]+){0,3})\W*$", pre)
            if m2 and not re.search(r"\b(like|fan|mind|love|happy|care)\b", m2.group(2)):
                aff = True
            elif re.match(r"\s*(at all|whatsoever)", post) and re.search(NEG, pre):
                aff = True
            else:
                cav = True
    return aff, cav

THEMES = collections.OrderedDict()

def theme_match(t):
    out = {}
    for k, p in PAT.items():
        if k in GUARD:
            out[k] = has_guarded(p, t, GUARD[k])
        else:
            out[k] = has(p, t)
    a, c = opacity(t)
    out['opacity_affirm'] = a
    out['opacity_caveat'] = c
    out['opacity_caveat_only'] = c and not a
    out['T_comfort_soft'] = out['comfort'] or out['soft']
    out['T_fit_tts'] = out['fit'] or out['tts']
    out['T_quality'] = out['quality'] or out['thick']
    out['T_flatter'] = out['flatter'] or out['butt']
    out['T_superlative'] = out['superlative']
    out['T_repeat'] = out['repeat_owned'] or out['repeat_intent']
    out['T_colour'] = out['colour']
    out['T_support'] = out['support']
    out['T_stretch'] = out['stretch']
    out['T_opacity'] = out['opacity_affirm']
    out['T_stayput_waist'] = out['stay_put'] or out['waist_pos']
    out['T_versatile'] = out['versatile']
    return out

if __name__ == '__main__':
    res = []
    for r in rows:
        res.append((r, theme_match(T(r))))
    keys = list(res[0][1].keys())
    print('N =', N)
    tot = {k: sum(1 for _, o in res if o[k]) for k in keys}
    for k in keys:
        print(f"{k:22s} {tot[k]:5d} {100*tot[k]/N:5.1f}%")
    # per style
    styles = [s for s, c in collections.Counter(r['style_name'] for r in rows).most_common() if c >= 100]
    print()
    hdr = 'theme'.ljust(22) + ''.join(s[:12].rjust(14) for s in styles)
    print(hdr)
    print('n'.ljust(22) + ''.join(str(sum(1 for r in rows if r['style_name'] == s)).rjust(14) for s in styles))
    per = {}
    for k in keys:
        line = k.ljust(22)
        per[k] = {}
        for s in styles:
            sub = [o for r, o in res if r['style_name'] == s]
            pct = 100 * sum(1 for o in sub if o[k]) / len(sub)
            per[k][s] = round(pct, 1)
            line += f"{pct:13.1f}%"
        print(line)
    json.dump({'N': N, 'tot': tot, 'per_style': per}, open(BASE + r'\_agent_scratch\seamless-loves\final_counts.json', 'w'), indent=1)
    json.dump({k: [r['review_id'] for r, o in res if o[k]] for k in keys}, open(BASE + r'\_agent_scratch\seamless-loves\final_matches.json', 'w'))
