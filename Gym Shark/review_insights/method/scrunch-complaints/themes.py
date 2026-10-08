import csv, re, sys, json
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\review_insights\data'
neg = list(csv.DictReader(open(BASE + r'\scrunch_negative_1_3.csv', encoding='utf-8')))
pos = list(csv.DictReader(open(BASE + r'\scrunch_positive_4_5.csv', encoding='utf-8')))
allr = [r for r in csv.DictReader(open(BASE + r'\reviews_all.csv', encoding='utf-8')) if r['segment'] == 'scrunch']
N = len(neg)

def colour(r):
    c = r['reviewed_product_name'].split(' - ', 1)[-1]
    c = re.sub(r'^(Eng|Rep|REP)-L-A\d+\s+', '', c, flags=re.I)
    c = re.sub(r'\bGs\b\s*', '', c, flags=re.I).strip()
    return c.title()

def txt(r):
    # title + text, lower-cased, curly apostrophes normalised
    return (r['title'] + ' || ' + r['text']).lower().replace('\u2019', "'")

# Spans stripped before matching (hypothetical fears, negated/positive phrasings, non-damage uses)
STRIP = re.compile(r"(going to|would|might|could|concerns? of|wouldn't|won't|like it would|like it might|not convinced they wouldn't)\s+(\w+\s+){0,2}(rip|tear|split|break)\w*"
                   r"|either they go up or they rip|split squat|butt hole|\"hole\"|stick thin|cheap scheme|not see[\s-]?through|shein ones|very light wear"
                   r"|something very small|a size up to stop|bad sizing or bad quality|my previous pair ripped|waistband is too short|prepaid label|darker colours check|not loose at all")

DUR_RIP = (r"\brip(s|ped|ping)?\b|\btor(e|n)\b|\btear(s|ed|ing)?\b|\bholes?\b|\bsplit(s|ting)?\b|laddered|\ba run in\b"
           r"|(come|came|coming)\s+(apart|undone|off|loose|away)|falling apart|seams? (began to )?pop|popped out|snapped"
           r"|fray(ed|ing)?|unravel|defecto de costura|hilos sueltos|rompi|stitching (is so poor|is terrible|is not the best)|weak (stitching|seams)")
DUR_PILL = r"\bpill(ing|ed|s)?\b|bobbl\w*|snag\w*|hair (will )?stick|material gets ugly|seems to be getting thin"

THEMES = {
 'see_through': r"see[\s-]?(through|trough|thought)|\bsheer\b|transparent|\bvpl\b|underwear (is )?(clearly )?visible|underwear outline"
                r"|(see|seen|show(ed|s)?)\b[^.|]{0,25}\b(underwear|knickers|thong)|(underwear|knickers|thong)[^.|]{0,15}(through|showed|visible)"
                r"|(not|n't|nor)\s+(\w+\s+){0,3}squat[\s-]?(proof|test)|not sp\b|wouldn't trust doing any deep squats|do not wear to squat"
                r"|see the crotch|leave you exposed",
 'durability_rips_pilling': DUR_RIP + '|' + DUR_PILL,
 'runs_small_tight': r"runs? (\w+ ){0,2}small|(come|comes|came) up small|small fitting|fitting small|\bfit small\b|too (small|tight)|(way|very|so|extremely|really|beyond|super|quite|incredibly|much) (too )?(small|tight|tiny|tighter|smaller)"
                     r"|size up|sized up|sizing up|go up (at least )?\w* ?sizes?|sizes? (bigger|larger)|not true to size|n't true to size|inconsistent|sizing (\w+ ){0,2}(off|weird|bad|inconsistent)|weird sizing|odd sizing|poor sizing|terrible sizing"
                     r"|size chart|sizing chart|sizing guidelines|smaller than|couldn't (even )?(get|fit)|could not get them|barely (get|fit)|doesn'?t even go up|\btiny\b(?! waist)|restrictive"
                     r"|(not|n't) (\w+ ){0,1}stretchy enough|(little|no|much) (stretch|give)|non-elastic|fabric (feels|is|was|too) (\w+ )?stiff|as much stretch|like an? (extra small|xs|s\b|small|size 6)|looks like a s\b",
 'waistband_rolls_slips': r"roll(s|ed|ing)?\s+(right )?(on )?down|band (\w+ ){0,2}rolls|folds? (right )?(on )?down|fold(s|ing|ed)? over|got folded|(slip|slips|slipping)\s+(down|off)|keeps slipping|slippy"
                          r"|(fall|falls|falling|fell)\s+(\w+ ){0,1}(down|off)|they fall\b|(ride|rides|riding)\s+down|pull down in the back|(don't|didn't|doesn't|dont) stay up"
                          r"|sliding down|pull(ing)? (them|my leggings|my pants|it) up|pull up the waist|pull up often|needed pulling up|descend",
 'thin_cheap_fabric': r"\bthin(ner)?\b|flimsy|\bcheap|shiny|shiney|shein|shien|like (wearing )?(a )?(tick |thick )?(pair of )?tights|nylon and plastic|too light|very light|material is very poor|poor (quality )?fabric|fabric is very bad|wet suit|clingy|pantyho|low quality|weird material|not great material",
 'version_regression': r"bring back|\b(old|older|original|previous|og)\b (\w+ ){0,1}(pairs?|versions?|adapts?|style|ones|collection|model|whitney|vital|vitals|design|fabric|material|glute|lift|2\.0)"
                       r"|than (my )?(the )?(older|previous|old|original)|years ago|i used to (swear|love)|have (these|they) changed|changed (the )?(design|material)|change of materials|material (has |have )?changed"
                       r"|new (band|release|scrunch)|what has happened|idk what happened|last batch|nothing like the og|as before|than before|not the same (as previous|quality|fit)|as good quality as previously|different from (the )?previous|from 2023|second collection"
                       r"|previously had|than the other vitals|quality (has )?(greatly )?(decreased|deteriorated|reduced)",
 'scrunch_design_dislike': r"(scrunch|scunch|scruch)\w*[^.,|!]{0,30}\b(too|not|isn't|doesn't|weird|redundant|aggressive|visibl\w*|noticeable|bigger|snug|shorter|nothing)\b"
                    r"|(didn't like|don't like|not a fan of|wish it wasn't|had no idea it had|weird|extreme|awful|full on) (a |the )?(butt |bum |booty )?(scrunch|scunch)"
                    r"|more from the (bum |butt )?scrunch|lifted effect|elastic going up the seam|no peach|push-up effect|visible back seams|all the seams at the back|seam at the butt area is weird",
 'camel_toe_crotch': r"camel ?toe|wedgie|rides? up|riding up|crotch bunches|bunched near the crotch|isn't right at the crotch|see the crotch|anatomical detail|pelvic bone|hoohaa|gusset"
                     r"|com\w* together weird in the crotch|tight around the crotch|tension on the crotch|crotch seam doesn't stretch",
 'rise_waist_fit': r"\b(low|mid)[\s-]?(rise|waist)|too low|sits? (a little )?(too )?low|lower (waist|rise)|waist is much lower|shorter waistband|short waistband|not the usual high waist|(isn't|not) as high|(?<!sits )too high|waisted almost|up to my breasts|below my belly button|dipped waistband|low cut on backside"
                   r"|cut(s)? (in|into|you off)|digging|diggs|dig into|creates a .{0,3}gut|spilled out|band (isn't|not) tight enough|loose on the waist|not tight enough around the waist|a gap|stitches across the waist|upper seam of waistband|shorter in the crotch to waistband|mid rise but the back",
 'unflattering_no_shaping': r"unflattering|(not|n't) (very |at all |as )?(flattering|flatter)|least flattering|not complimentary|cellulite|imperfection|every divot|shaping|made my butt look bad|butt look weird|glutes where|zero work on the butt|love handles|rolls i've never seen|look fat|(not|isn't) as flatter"
                            r"|no compression|not compressive|compression i was hoping|low support|not enough support|more compression",
 'sweat_marks': r"sweat (spot|mark|patch)|sweat[\s-]proof|sweat patches|every drop of sweat|wet (spots|patches)|moisture-wicking|shows sweat|sweaty crotch|not very breathable",
 'length': r"too (short|long)|(very|so+|really|rather|notably|extremely|way) (short|long)\b|inches too long|pooling|dragging|under my foot|capri|7/8|3/4|not full length|inseam was|petite|shorter and smaller|a lot shorter|far too long|too long at the bottom",
 'not_as_pictured_or_described': r"colou?r[^.,|]{0,20}(brighter|darker|different|not the same)|darker than the image|brighter in photos|not the same colou?r|colou?r was different|dull colouring|picture|photos|advertis|description|described|advising there were squat proof|models\b",
 'colour_dye_fade_bleed': r"colou?r dilution|faded after|bleeding out|colour / dye",
 'odour_or_defect_on_arrival': r"smell|odou?r|mothball|streaks|\bstains?\b|strange marks|strange lines|soiled|used pair|not a new item|fur all over|defective|holes in them",
 'itchy_tag_lining': r"\btag\b|itchy|lining",
 'delivery_service_returns': r"never (arrived|received|got|delivered)|not (yet )?(been )?(received|arrived|delivered)|n't (even )?(receive|arrive)|haven'?t (yet )?received|have not received|no product has been delivered|still waiting"
                             r"|customer (serv|care|support|experience)|support team|wrong order|parcel|package|ai generated|\bbot\b|not letting me|will not let me exchange|no confirmation|no tracking|refused to make the exchange|repeatedly told"
                             r"|todav[ií]a no ha llegado|link is not working|too late to return|can't return|ineligible for a return|now can't return|can't be returned",
}
SUB = {'dur_rip_only': DUR_RIP, 'dur_pill_only': DUR_PILL,
       'rip_rear_scrunch': r"(scrunch|butt|bum|back seam|bottom)",
       'rip_crotch': r"(crotch|between legs|inseam|inner thigh|private area|crotch panel|legs region)",
       'runs_big_loose': r"too (big|loose)|runs? (\w+ ){0,2}big|size down|one size down|bigger size, size down|(?<!coming )loose (at|on|in|where)|cut is too loose|not as tight as|isn't tight enough|not tight enough|straight leg pant",
       }
CRE = {k: re.compile(v) for k, v in THEMES.items()}
SCRE = {k: re.compile(v) for k, v in SUB.items()}

if __name__ == '__main__' and 'NOREPORT' not in sys.argv:
    hits = defaultdict(list)
    for r in neg:
        t = STRIP.sub(' ', txt(r))
        for k, c in CRE.items():
            m = c.search(t)
            if m:
                hits[k].append((r, m.group(0)))

    style_neg = Counter(r['style_name'] for r in neg)
    style_all = Counter(r['style_name'] for r in allr)
    col_all = Counter((r['style_name'], colour(r)) for r in allr)
    col_neg = Counter((r['style_name'], colour(r)) for r in neg)

    out = {}
    for k, lst in sorted(hits.items(), key=lambda kv: -len(kv[1])):
        sc = Counter(r['style_name'] for r, _ in lst)
        cc = Counter((r['style_name'], colour(r)) for r, _ in lst)
        stars = Counter(r['stars'] for r, _ in lst)
        print(f"\n=== {k}: {len(lst)} / {N} = {100*len(lst)/N:.1f}%  stars {dict(sorted(stars.items()))}  1-star share {100*stars['1']/len(lst):.0f}%")
        for s, n in sc.most_common():
            print(f"    {s}: {n} | {100*n/style_neg[s]:.0f}% of {style_neg[s]} neg | {100*n/style_all[s]:.1f}% of {style_all[s]} all")
        print('  colourways:')
        for (s, c), n in cc.most_common(8):
            print(f"    {s} / {c}: {n}  (neg {col_neg[(s,c)]}, all {col_all[(s,c)]}, {100*n/col_all[(s,c)]:.0f}% of all)")
        out[k] = [r['review_id'] for r, _ in lst]
    json.dump(out, open(r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\scrunch-complaints\hits.json', 'w', encoding='utf-8'), indent=1)

    # sub-counts
    print('\n=== sub-counts')
    rip_ids = []
    for r in neg:
        t = STRIP.sub(' ', txt(r))
        if SCRE['dur_rip_only'].search(t): rip_ids.append(r)
    pill = [r for r in neg if SCRE['dur_pill_only'].search(STRIP.sub(' ', txt(r)))]
    both = [r for r in rip_ids if r in pill]
    print('rips/seams only pattern:', len(rip_ids), ' pilling/snag pattern:', len(pill), ' both:', len(both))
    print('  of rips, mention rear/scrunch/butt/back seam:', sum(1 for r in rip_ids if SCRE['rip_rear_scrunch'].search(txt(r))),
          ' mention crotch/inseam:', sum(1 for r in rip_ids if SCRE['rip_crotch'].search(txt(r))))
    big = [r for r in neg if SCRE['runs_big_loose'].search(STRIP.sub(' ', txt(r)))]
    print('runs big/loose pattern:', len(big), Counter(r['style_name'] for r in big).most_common())

    prod_keys = [k for k in THEMES if k != 'delivery_service_returns']
    covered = set()
    for k in prod_keys:
        covered |= set(out.get(k, []))
    print('\nreviews matching >=1 product theme:', len(covered), f"{100*len(covered)/N:.1f}%")
    dsr = set(out.get('delivery_service_returns', []))
    print('delivery/service-only (no product theme):', len(dsr - covered))
