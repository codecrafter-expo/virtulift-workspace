import sys, csv, re, collections, json
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
rows = list(csv.DictReader(open(BASE + r'\review_insights\data\seamless_positive_4_5.csv', encoding='utf-8')))
N = len(rows)

def T(r):
    return (r['title'] + ' || ' + r['text']).lower().replace('\u2019', "'").replace('\u2018', "'")

P = {}
P['comfort'] = r"\b(comf(y|ier|iest|ortabl[ey]|ortably|ort)|cozy|cosy)\b"
P['soft_handfeel'] = r"\b(soft(er|est|ness)?|butter(y)?|silky|smooth (fabric|material|feel)|second[\s-]skin|like (i'?m |you'?re |i am |you are )?(not )?wearing nothing|feels? like nothing|weightless)\b"
P['flatter_shape'] = r"\b(flatter\w*|sculpt(s|ed|ing)?|snatch\w*|shap(es|ing|ed)|shape (you|my|your|the body|everything|well|nicely)|contour(s|ed|ing)?|figure|hug(s|ging)? (all |in all |my |your |the )?(curves|right)|accentuat\w*|(look|looks|looked|looking) (so |really |very |absolutely )?(great|amazing|good|incredible|fantastic|perfect|gorgeous|stunning|fab\w*|lovely|nice|sexy|snatched))\b"
P['butt'] = r"\b(bum|butt|booty|glutes?|peach|derriere|backside|caboose|bottom|tush|rear|buttocks?|cheeks)\b"
P['fit_great'] = r"(fit(s|ted|ting)?\s+(so |really |very |just |absolutely )?(perfect\w*|great|well|amazing\w*|beautiful\w*|like a glove|nicely|lovely|good|fantastic|incredibl\w*|brilliant\w*|spot on)|perfect(ly)?[\s-]fit\w*|(great|good|amazing|lovely|nice|excellent|fantastic|flattering|brilliant|awesome) fit|fit (is|was) (so |really |just )?(perfect|great|amazing|spot on|good|lovely|fantastic))"
P['tts'] = r"(true to size|\btts\b|size (guide|chart) (is |was )?(spot on|accurate|correct|perfect)|fits? to size|(size|sizing) (is |was )?(spot on|perfect|accurate|great))"
P['quality'] = r"\b(quality|well[\s-]made|made (so )?well|sturdy|durab\w*|hold(s)? up|held up|last(s|ed)? (a long time|for years|years|ages|well)|wash(es|ed)? (so |really )?(well|great|nicely|beautifully)|(many|several|multiple|lots of|countless) wash\w*|(not|never|haven'?t|hasn'?t|didn'?t|don'?t) (lost|lose) (their|its|any)? ?shape|(no|not|hasn'?t|haven'?t|didn'?t|doesn'?t|don'?t|without) pill\w*)\b"
P['thick'] = r"\b(thick(er|ness)?|heavy[\s-]?weight|substantial|dense)\b"
P['sp_raw'] = r"(squat[\s-]?proof|squat test|squat[\s-]?approved|see[\s-]?through|sheer|transparent|opaque|coverage|show (my )?underwear|underwear (show|visib))"
P['stay_put'] = r"(stay(s|ed|ing)? (up|put|in place|where)|(do(es)?n'?t|did ?n'?t|do not|does not|did not|won'?t|never|without) (roll|fall|slide|slip|ride|move|budge|sag|come down|drop|bunch|creep)\w*|(no|not|never|without|zero) (roll\w*|slip\w*|slid\w*|sagg\w*|pull\w*|adjust\w*|falling|hiking|readjust\w*|tugg\w*|fidget\w*)|no need to (pull|adjust|readjust|hike)|hold(s)? (up|in place)|not (have|having|need|needing) to (pull|adjust|hike))"
P['waistband'] = r"(waist[\s-]?band|high[\s-]?waist\w*|high[\s-]?rise|waist (is|sits|comes)|tummy|stomach|belly)"
P['support'] = r"\b(support(ive|s)?|compress\w*|hold(s|ing)? (you|me|everything|it all|my \w+|your \w+|the \w+)? ?in\b|suck(s)? (you|me|it|everything)? ?in|tummy control|snug)\b"
P['stretch'] = r"\b(stretch(y|es|iness)?|flexib\w*|range of mo(tion|vement)|move (freely|with)|freedom|(not|doesn'?t|don'?t|without) restrict\w*|unrestrict\w*|easy to move)\b"
P['colour_love'] = r"((love|loving|beautiful|gorgeous|lovely|nice|great|pretty|stunning|vibrant|rich|cute|perfect|amazing|fun|favou?rite|obsessed with|bright|pop of) (the |this |that |these |my )?(colou?r|shade|hue|marl|fleck|print|pattern)|(colou?rs?|shades?|pattern|print|marl|fleck) (is|are|was|were|looks?) (so |really |very |just |absolutely |super )?(beautiful|gorgeous|lovely|nice|great|pretty|stunning|vibrant|rich|perfect|amazing|fun|cute|true|exactly|same|bright|beaut\w*|to die)|(every|each|all|more|other|different|multiple|several|many|few|all the|all of the) colou?rs?|colou?r (options|choices|range|selection|ways))"
P['repeat_multi'] = r"((second|2nd|third|3rd|fourth|4th|fifth|another|\b\d+\b|two|three|four|five|six|seven|eight|nine|ten|multiple|several|many|few|more|extra|spare) (more )?pairs?|(buy|buying|bought|order|ordering|ordered|purchas\w*|get|getting|got|grab\w*)\s+(them |these |some |a few |one |it )?(more|again|another|in (every|each|all|other|more))|re[\s-]?(purchas|order|buy|bought)\w*|(every|each|all( the| of the)?) colou?rs?|in (all|every|each|multiple|several|different) colou?rs?|stock(ed)? up|will (definitely |def |defo |deffo |be )*(buy|order|purchas|get)\w*|would (definitely )?(buy|order|purchase) (again|more|another)|collection|own (so )?many|have (them )?in (\d+|two|three|four|five|every|all))"
P['superlative'] = r"(best (\w+ )?(leggings?|tights|pants|gym ?wear|purchase)|favou?rites?|\bfaves?\b|\bfav\b|go[\s-]?to|holy grail|obsessed|never (buy|wear) (another|any other)|only (leggings|ones|pair) i (buy|wear)|all i (wear|buy)|10/10|game[\s-]?changer|must[\s-]have|need(s)? (a pair|these|them))"
P['versatile'] = r"(every[\s-]?day (wear|use|errands|life|activities|legging|outfit)|wear (them |these )?(every ?day|daily|everywhere|anywhere|all day|out|casually|to work|outside)|errands|casual\w*|lounge|lounging|out and about|all day|day[\s-]to[\s-]day|travel\w*|versatil\w*|streetwear|athleisure|(outside|out) of the gym|outside (the )?gym|in and out of the gym|gym (and|or|to) (everyday|casual|errands|brunch|work|lounging|going out|out|daily|home)|(not )?just for the gym|brunch|school|work from home|any (activity|occasion|workout|sport)|all (activities|workouts|types of)|with (anything|everything)|go with everything)"
P['breathe_sweat'] = r"\b(breath(able|ability|es)?|sweat[\s-]?(proof|wicking|resistant)|wick\w*|(hide|hides|hid|hiding|don'?t show|doesn'?t show|didn'?t show|no|not show) (the |my |any )?sweat|sweat (does ?n'?o?t|doesn'?t|won'?t|didn'?t|does not|did not|marks? (don|doesn|didn|do not)) ?show|lightweight|light ?weight|airy|quick[\s-]dry\w*|keeps? (me|you) cool|not (too )?hot|dry quickly|warm weather|summer)\b"
P['length_ok'] = r"((perfect|great|good|right|ideal|nice|spot[\s-]on) (leg )?length|length (is|was) (perfect|great|good|spot on|just right|ideal|fine)|long enough|(fit|fits|work|great|perfect|good) (for )?(tall|long[\s-]legged|petite|short)|as a (tall|petite|short)|i'?m (tall|petite|short)|(tall|petite|short) (girl|girls|women|woman|people|person|ladies|legs)|long legs|hit(s)? (right )?(at|above|on) (my |the )?ankle|(ankle|full) length)"
P['no_seam_ct'] = r"(no (front |middle |center |centre |vertical |crotch |inseam |annoying )?seams?|without (a |any )?(front |middle |center |crotch )?seams?|(front|crotch|middle) seam|camel ?toe|seams? (don'?t|doesn'?t) (dig|rub|chafe|irritat)|no chaf\w*|(don'?t|doesn'?t|not|never|won'?t) (chafe|rub|irritat\w*|dig in))"
P['value'] = r"\b(worth (it|the|every|buying|the money|the price)|value|good price|great price|price|affordab\w*|bargain|(on |a |the )?sale|deal|reasonabl\w*|money|cheaper|pricey|expensive|dupe)\b"
P['confidence_compl'] = r"\b(compliments?|complimented|confiden\w*|feel(s|ing)? (so |really |very |super )?(good|great|amazing|sexy|cute|beautiful|strong|snatched|confident|fit|pretty|hot|incredible)|sexy|empower\w*|self[\s-]?conscious|insecur\w*|lumps|bumps|cellulite|hides? (my )?(imperfections|flaws|tummy|belly))\b"
P['other_brand'] = r"\b(lulu\w*|align|alo|athleta|nike|fabletics|sweaty ?betty|aybl|vuori|nvgtn|buff ?bunny|oner|adidas|under armou?r|tala|other brands?|every brand|amazon|cheaper (brands?|leggings))\b"
P['scrunch_any'] = r"scrunch"
P['gift'] = r"\b(gift(ed)?|present|christmas|xmas|birthday|daughter|girlfriend|wife|granddaughter|niece)\b"
P['first_time_convert'] = r"(first (time|ever|pair|purchase|order|gymshark)|convert(ed)?|new to gymshark|tried gymshark|only (buy|wear) gymshark|gymshark (fan|girl|lover)|loyal)"

if __name__ == '__main__':
    M = {k: [] for k in P}
    for r in rows:
        t = T(r)
        for k, p in P.items():
            if re.search(p, t):
                M[k].append(r)
    print('N =', N)
    for k in P:
        print(f"{k:20s} {len(M[k]):5d} {100*len(M[k])/N:5.1f}%")
    json.dump({k: [x['review_id'] for x in v] for k, v in M.items()}, open(BASE + r'\_agent_scratch\seamless-loves\matches.json', 'w'))
