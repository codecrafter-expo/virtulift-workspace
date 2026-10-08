import csv, sys, re, json
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\Users\keita\OneDrive\Desktop\Gym Shark'
D = BASE + r'\review_insights\data'
r = list(csv.DictReader(open(D + r'\seamless_negative_1_3.csv', encoding='utf-8')))
allrev = list(csv.DictReader(open(D + r'\reviews_all.csv', encoding='utf-8')))
seam_all = [x for x in allrev if x['segment'] == 'seamless']
N = len(r)


def txt(x):
    return (x['title'] + ' . ' + x['text']).lower().replace('\u2019', "'").replace('\u2018', "'")


# ---------------------------------------------------------------- patterns
NEG_BEFORE = re.compile(r"(?:\bnot|n't|\bnon|\bnever|\bno|\bnão|\bej|\binte|\bikke|\bnicht)[\s-]+(?:\w+\s+){0,2}$")
WISH_BEFORE = re.compile(r"(?:wish|should|would|hope|if|thought|expect\w*|read|saying|said|meant|supposed|claim\w*|think|could|want\w*)\b[^.!?]{0,40}$")

T = {}
T['see_through'] = dict(
    label='See-through / fails the squat test',
    pat=r"see[\s-]*(?:right\s+|straight\s+|clean\s+|completely\s+|all\s+the\s+way\s+)?(?:t?h?r(?:ough|u|oug|ought)|trough|though|thought|thru|tru)\b|\bshee?r(?:ness)?\b|\bshear\b|transparen|translucent|genomskinlig|doorzichtig|läpinäkyv|(?:not|n't|ei)\s+(?:\w+\s+){0,2}squad[\s-]*proof|could\s+(?:even\s+)?see\s+my\s+soul|\bse\s+my\s+underwear|see\s+everything\s+(?:of|through)|se\s+ve\s+todo|on\s+vois\s+compl|(?:bum|butt|booty)\s+is\s+(?:completely\s+)?visible|see\s+my\s+skin\s+whenever|not\s+gym\s+proof|not\s+100%\s+squat[\s-]*proof|\bser\s+through|underwear\s+lining\s+is\s+visibl"
        r"|not\s+(?:\w+\s+){0,2}squat[\s-]*proof|n't\s+(?:\w+\s+){0,3}squat[\s-]*proof|far\s+from\s+squat[\s-]*proof|no\s+(?:longer\s+)?squat[\s-]*proof|more\s+squat[\s-]*proof|not\s+(?:\w+\s+){0,1}squatproof|n't\s+squatproof"
        r"|pass\s+(?:the\s+)?squat[\s-]*test|squat[\s-]*(?:test|proof)\s+fail|fail(?:ed|s)?\s+(?:the\s+)?squat|not\s+squat\s+friendly"
        r"|(?:see|show(?:s|ed|ing)?|visible|seeing|expos\w*)\s+(?:\w+\s+){0,3}(?:underwear|knickers|thong|panties|undies|undergarments|tattoos?)\b(?!\s+lines?)"
        r"|(?:thong|underwear|knickers|panties|undies)\s+(?:\w+\s+){0,2}(?:show(?:s|ed|ing)?\s+through|(?:is|was|are|were)\s+(?:\w+\s+)?visible)",
    negate_simple=True)
T['thin_cheap'] = dict(
    label='Thin / cheap-feeling fabric, poor quality for the price',
    pat=r"\bthin(?:ner|nest)?\b|\bcheap(?:ly|er)?\b|flims|\blike\s+(?:\w+\s+){0,2}tights\b|stocking|poor(?:ly)?\s+made|(?:poor|bad|low|terrible|awful|horrible|cheap)\s+quality|quality\s+(?:is\s+|was\s+)?(?:so\s+|very\s+|really\s+)?(?:poor|bad|terrible|awful|horrible)|primark|supermarket|mala\s+calidad")
T['holes'] = dict(
    label='Durability & defects: holes, rips, seam failure, loose threads, logo peeling',
    pat=r"\bholes?\b|\bwhole\s+(?:in|im)\b|\brip(?:s|ped|ping)?\b|(?<!really\s)(?<!so\s)\btorn\b(?!\s+away)|\btore\b|\btear(?:s|ing)?\s+(?:in|at|on|around|along|apart|up|through)|wear\s+and\s+tear"
        r"|\bsplit(?:s|ting)?\b(?!\s+my\s+lady)|unravel|(?:came|coming|come|fell|falling|fall)\s+(?:\w+\s+)?apart|come\s+open|came\s+open|coming\s+(?:open|undone)|came\s+undone|busted\s+open"
        r"|\bsnag|\bladder|\brunner\b|\ba\s+run\s+in\b|loose\s+(?:threads?|stitch\w*|strings?|seams?)|pulled\s+threads?|threads?\s+(?:\w+\s+){0,2}(?:came|coming|pulled|pulling|loose|unravel|hanging)|thread(?:s|ing)?\s+(?:is\s+|are\s+)?(?:all\s+)?coming\s+out"
        r"|stitch(?:ing|es)?\s+(?:\w+\s+){0,3}(?:came|coming|come|undone|broke)|\bfray|\bburst|defective|faulty|arrived\s+(?:\w+\s+){0,2}(?:broken|damaged)|(?:came|it\s+came)\s+(?:damaged|unsewn)|\bbroken\s+from|\bbroke\s+after|damaged\s+with|\bcracks\b|reikä|hajosi|gick\s+sönder|agujero|\bgat\b|freyed|\bran\s+in\s+(?:two|\d)|a\s+run\s+(?:developed|in|all)|\btearing\b|wearing\s+away|wound\s+out|slept\s+at\s+the\s+seam|seams?\s+(?:had\s+)?gone|sean\s+had\s+gone|fabric\s+(?:and\s+threads?\s+)?pull|fabric\s+is\s+pulling|seams?\s+(?:\w+\s+){0,2}(?:are\s+)?pulling|threads?\s+(?:\w+\s+){0,3}loosening"
        r"|logo\s+(?:\w+\s+){0,4}(?:peel|crack|came\s+off|come\s+off|coming\s+off|fell\s+off|fad|wash(?:ed)?\s+off|broke|slit|rajado)|(?:brand\s+sign|sharkprint|branding\s+sticker|print)\s+(?:\w+\s+){0,4}(?:peel|came\s+of|crack)|\bpeel(?:ing|ed|s)?\s+off\b|\bmarks?\s+on\s+(?:them|it|the)|(?<!sweat\s)\bstain(?:ed|s)?\b|dirty\s+mark|arrived\s+dirty|gone\s+funny|fabric\s+is\s+all\s+weird|started\s+to\s+wear\b|an\s+arrow\s+formed|damaged")
T['pilling'] = dict(
    label='Pilling / bobbling / lint & fuzz',
    pat=r"\bpill(?:ing|ed|s|y|es)?\b|\bpiling\b|bobbl|bobbel|\bbobbles?\b|\bfuzz|\blint\b|\bballing\b|little\s+balls|fabric\s+balls|has\s+balls|\bfluff(?:ing|ed|s)?\b|fluff\s+collector|\bbubbl(?:ed|ing|es)\b")
T['small_tight'] = dict(
    label='Runs small / too tight (incl. over-compressive waistband)',
    pat=r"\b(?:run|runs|running|ran)\s+(?:\w+\s+){0,2}small|(?<!not\s)(?:too|to|very|so|super|really|extremely|quite|painfully|way|uncomfortably)\s+(?:\w+\s+)?(?:tight|small)\b|tighter\s+than|size\s+up\b|sizing\s+up|sized\s+up\s+and|up\s+a\s+size|order\s+(?:at\s+least\s+)?a\s+size\s+up"
        r"|(?:fit|fits|fitted|came\s+up|come\s+up|comes\s+up)\s+(?:very\s+|really\s+|super\s+|quite\s+|a\s+bit\s+|extremely\s+|unusually\s+)?(?:small|tight)|(?:fit|fits|felt|feels|feel)\s+(?:more\s+)?like\s+(?:a|an)\s+(?:xxs|xs|small|s|medium|m|large|l)\b|smaller\s+th[ae]n|(?:inch(?:es)?|cm)\s+smaller"
        r"|not\s+true\s+to\s+size|sizes?\s+(?:have\s+|has\s+)?changed|suffocat|soffocat|can't\s+breathe|sausage|vacuum\s+sealed|cutting\s+(?:into|off)|dig(?:s|ging)?\s+(?:in|into)|couldn't\s+get\s+(?:\w+\s+){0,2}(?:above|over|past)|dug\s+in|waist\s*band\s+(?:\w+\s+){0,3}(?:compressive|narrow|corset)|like\s+a\s+corset|too\s+compressive|too\s+much\s+compression|waist\s+is\s+too\s+narrow|(?:hilariously|ridiculously|v\s+v|two\s+sizes)\s+(?:small|larger)|buy\s+a\s+lot\s+bigger\s+size|barely\s+fit|trop\s+étroit|\bpetit\s+a\s+la\s+taille|way\s+to\s+tie|too\s+tie|jättetrånga|small\s+around\s+legs|compress\s+too\s+much|(?:slightly\s+|a\s+bit\s+)smaller\s+sizing|small\s+in\s+sizing")
T['sizing_off'] = dict(
    label='Sizing inconsistent / does not match size guide (direction unstated)',
    pat=r"siz(?:e|es|ing)\s+(?:\w+\s+){0,3}(?:(?:is|are|was)\s+)?(?:so\s+|all\s+|way\s+|completely\s+|absolutely\s+)?(?:off|wrong|inaccurate|inconsistent|ridiculous|inconsistant)\b|siz(?:e|es|ing)\s+(?:\w+\s+){0,3}(?:not\s+(?:as\s+per|accurate|consistent|realistic|as\s+advertised)|aren't\s+realistic|(?:don't|do\s+not|doesn't)\s+(?:ever\s+)?match)"
        r"|size\s+guide\s+(?:\w+\s+){0,3}(?:not\s+accurate|wrong|inaccurate)|not\s+(?:really\s+)?fit\s+to\s+size|grandeur\s+ne\s+sont\s+pas|crazy\s+sizes|horrendous\s+sizing|sizing\s+(?:is|was)\s+(?:so\s+)?(?:bad|weird|strange|odd|difficult|disappointing)|sizes?\s+(?:is\s+)?not\s+as\s+per|not\s+consistent\s+(?:in|with)\s+siz|one\s+pair\s+fits\s+like")
T['big_loose'] = dict(
    label='Too big / loose / baggy / stretches out',
    pat=r"\b(?:run|runs|running|ran)\s+(?:\w+\s+){0,2}(?:big|large)|(?:too|very|so|really|way|quite|a\s+bit|little)\s+(?:big|large|loose|baggy)\b(?!\s+thumbs)|\bbaggy\b|(?<!even\s)(?<!though\s)(?<!if\s)(?<!when\sthey\sare\s)\bloose(?:r)?\b(?!\s+(?:threads?|stitch\w*|strings?|seams?|me\b))|lose\s+all\s+over"
        r"|\bsagg(?:y|ing|ed)\b|\bsags?\b|stretch(?:ed|es|ing)?\s+out|lost\s+(?:their\s+|its\s+)?(?:shape|elasticity)|lose\s+(?:their\s+)?shape|(?<!all\s)size\s+down|(?<!had\si\s)sized\s+down|sizing\s+down|extra\s+fabric|excess\s+fabric|too\s+much\s+(?:fabric|material|space)|\bbagg(?:ing|iness)\b|wrinkl|big\s+in\s+size|bigger\s+than\s+(?:the|my|other)|enormes|trop\s+grand|lousse|waistband\s+(?:significantly\s+)?stretched|loss?\s+(?:it|its)\s+stretch")
T['camel_crotch'] = dict(
    label='Camel toe / crotch fit (gathering, excess fabric at the front)',
    pat=r"camel|cable\s+toe|camell|(?:crotch|crutch|groin|front\s+area|lady\s+(?:area|parts)|pelvic|front\s+seam|v[\s-]*seam|center\s+seam|centre\s+seam|intimate\s+area)[^.!?]{0,60}(?:bunch|gather|creas|crinkl|wrinkl|pucker|ripple|baggy|loose|space|excess|extra|saggy|weird|odd|awkward|strange|unflattering|noticeable|visible|obvious|emphasi|accentuat|highlight|expos|split|big|fit|look)"
        r"|(?:bunch|gather|creas|crinkl|wrinkl|pucker|ripple|baggy|loose|space|excess|extra|saggy|weird|odd|awkward|strange|unflattering|noticeable|visible|emphasi|accentuat|highlight|big|fit)[^.!?]{0,40}(?:crotch|crutch|groin|front\s+area|lady\s+(?:area|parts)|pelvic|intimate\s+area)"
        r"|lack\s+of\s+(?:a\s+)?(?:front|centre|center)\s+seam|lack\s+of\s+seam\s+around\s+the\s+crotch|bikini\s+area|private\s+area|barbie\s+crotch|puffy\s+middle|weird\s+front|scrunch\w*\s+(?:at|in)\s+(?:the\s+)?front|front\s+your\s+parts|entre\s+jambe|keep\s+your\s+leg\s+wide\s+open|your\s+front\s+is\s+showing|form\s+of\s+your\s+front|split\s+my\s+lady")
T['waistband_roll'] = dict(
    label='Waistband rolls / leggings slide down',
    pat=r"roll(?:s|ed|ing)?\s+(?:down|over)|(?:waist\w*|band|top|tops|they|leggings|pants|tights|them|front|it)\s+(?:\w+\s+){0,3}roll(?:s|ed|ing)?\b(?!\s+(?:crease|up\s+at))|rollin'|\bcurl\s+down|fold(?:s|ed|ing)?\s+(?:down|over)\b|waist\s*band\s+(?:\w+\s+){0,4}(?:fold|flip|slip|slid|fall|droop)"
        r"|slip(?:s|ped|ping)?\s+down|slid(?:e|es|ing)?\s+down|ride\s+down|rides\s+down|riding\s+down|rode\s+down|fall(?:s|ing)?\s+down|fell\s+down|kept\s+falling|keep\s+(?:\w+\s+){0,1}(?:falling|slipping|sliding|rolling)|shimmy|flip(?:s|ped)?\s+(?:down|over)"
        r"|(?:constantly|keep|kept|always|have\s+to|had\s+to|having\s+to|need\s+to|needed\s+to|find\s+myself|every\s+\w+)\s+(?:\w+\s+){0,2}(?:pull(?:ing)?|hitch(?:ing)?|hoik(?:ing)?|hike|hiking)\s+(?:them|it|the\s+\w+)\s+up|pulling\s+at\s+them|hoik\s+up"
        r"|(?:won't|wouldn't|don't|doesn't|didn't|do\s+not|does\s+not|did\s+not|not|barely)\s+stay\s+(?:up|on|in\s+place|put)|(?:come|comes|coming)\s+down\b|falling\s+off\s+my\s+waist|won't\s+go\s+up\s+or\s+stay\s+up|constantly\s+readjusting|dra\s+upp\s+dem|(?:do|does)\s+the\s+opposite",
    negate_simple=True)
T['length'] = dict(
    label='Length & rise wrong (too long for petites, short for tall, rise too high/low)',
    pat=r"(?<!shipping\s)(?<!took\s)(?<!taking\s)too\s+long(?!\s+(?:for\s+shipping|to\s+(?:ship|arrive|deliver)))|to\s+long\b|(?:very|really|super|so|extremely|way|quite|bit|little|ridiculously|incredibly)\s+long\s+(?:on|in\s+the\s+leg|for)|long\s+(?:in|on)\s+(?:the\s+)?leg|\bpetite\b|short\s+(?:girl|girlies|people|option|range|length)|(?:drag|drags|dragging)\s+(?:on|along)\s+the\s+(?:floor|ground)|fold(?:ing)?\s+(?:the\s+)?bottom|bunch\w*\s+(?:\w+\s+){0,2}(?:ankle|knee)|longer\s+than\s+(?:necessary|other|the\s+training|previous|my)|inches\s+longer|(?:past|over)\s+my\s+(?:ankle|feet|heel)"
        r"|too\s+short\b(?!\s+(?:waisted|torso))|(?:very|really|so|quite|far)\s+short\b(?!\s+(?:girl|people|legs|person|waisted|lived|while|period))|\bcropped\b|not\s+(?:\w+\s+)?for\s+tall|above\s+my\s+ankle|(?:barely|doesn't|don't)\s+(?:\w+\s+)?(?:cover|reach)\s+my\s+ankle|stops?\s+at\s+my\s+shin|\btall(?:er)?\s+(?:girls|gals|people|women)|not\s+long\s+enough|shorter\s+than\s+(?:7/8|other|previous|the)|(?:way\s+)?to\s+short\b|(?:bit|little)\s+long\b(?!\s+(?:time|while|period))|so+\s+long\b|ran\s+a\s+(?:but|bit)\s+short|short\s+in\s+length|longer\s+leg\s+length|look\s+bad\s+in\s+the\s+back\s+because\s+they\s+are\s+short"
        r"|rise\s+(?:is\s+|was\s+)?(?:way\s+)?too\s+(?:high|low)|too\s+low\s+rise|low\s+rise\s+fit|mid[\s-]+rise\s+(?:at\s+best|than|rather)|more\s+mid[\s-]*rise|not\s+(?:\w+\s+)?high[\s-]*waisted\s+enough|(?:wasn't|isn't|not)\s+high[\s-]*waisted|wish\s+the\s+waist\s+came\s+higher|up\s+to\s+my\s+(?:boobs|ribs|breasts|bra)|over\s+my\s+ribs|covers\s+my\s+whole\s+stomach|short(?:er)?\s+torsos?\b")
T['unflattering'] = dict(
    label='Unflattering silhouette (glute lines / flat bum, belly pushed out, shows cellulite)',
    pat=r"flatten|flat\s+(?:butt|bum|booty|bottom)|lays?\s+flat\s+on\s+my\s+butt|(?:butt|bum|booty)\s+(?:look|looks|looked)\s+(?:flat|odd|weird|deformed|botched)|uni[\s-]*butt|unflattering|not\s+(?:very\s+|that\s+|as\s+|so\s+)?flattering|n't\s+(?:very\s+|that\s+|as\s+)?flattering|nothing\s+to\s+flatter"
        r"|cellulite|every\s+(?:little\s+)?(?:lump|bump|dimple|roll)|shows?\s+everything(?!\s+underneath)|\bdeformed|botched|diaper|nappy|boxer\s+briefs|squash|muffin|love\s+handles|hip\s+dips|(?:belly|stomach|tummy)\s+(?:pooch|bulge|stick\w*\s+out|pushed)|pooch|\bgunt\b|baloon|balloon|push(?:es|ed)?\s+(?:everything|my\s+belly|it\s+all|all\s+my\s+belly)\s+(?:down|up|out)"
        r"|(?:weird|odd|strange)\s+(?:lines|shape|shaped)|oddly\s+shaped|lines\s+(?:under|on|across)\s+(?:the\s+)?(?:butt|bum|glute)|contour\s+lines|(?:scrunch|contour)\w*\s+(?:\w+\s+){0,4}(?:wide|high|low|awkward|weird|odd|not\s+flattering|nothing\s+like)|(?:didn't|doesn't|did\s+not|does\s+not)\s+shape|very\s+pregnant|not\s+slimming|makes\s+my\s+butt\s+look\s+(?:weird|odd|terrible|flat|bad|strange|botched|square|saggy)|(?:butt|bum)\s+look\s+terrible|squeezes\s+my\s+butt|osmickrande|fat\s+coming\s+out|badly\s+fitting\s+underwear|(?:bum\s+lift|lift)\s+part\s+looks\s+strange|contou?r\s+is,?\s+hits|(?:don't|doesn't|didn't)\s+(?:.?lift.?\s+as|give\s+the\s+same\s+snatch)|hoping\s+for\s+more\s+lift|shiny\s+seam|(?:darker|contour|compression)\s+lines\s+(?:\w+\s+){0,3}(?:doesn't|don't|didn't)")
T['decline_inconsistent'] = dict(
    label='Changed vs. older pairs / inconsistent across colours & batches',
    pat=r"quality\s+(?:has\s+)?(?:really\s+)?(?:gone\s+(?:way+\s+)?down|dropped|decreased|declined|deteriorated|changed|went\s+down)|(?:not|isn't|aren't|wasn't|weren't|nothing)\s+(?:the\s+)?(?:same|like)\s+(?:as\s+|quality\s+)?(?:my\s+)?(?:previous|older|old|other|first|last|original|before|the\s+ones|4|\d+\s+years)|used\s+to\s+be|use\s+to\s+be"
        r"|(?:previous|older|old|original|first|earlier)\s+(?:pair|pairs|version|ones|design|seamless|collection|model|vital|material|fabric|leggings)|\b1\.0\b|than\s+(?:the\s+)?(?:original|older|previous|old)|new\s+(?:version|design|material|fabric|range|vital\s+seamless|model|ones\s+are)"
        r"|chang(?:ed|e)\s+(?:the\s+|their\s+)?(?:material|fabric|design|sizing|fit|leggings|composition)|(?:material|fabric|sizing|fit|style|design)\s+(?:has\s+)?(?:been\s+)?changed|bring\s+(?:the\s+\w+\s+)?back|change\s+them\s+back|downgrade|(?:bought|ordered|purchased|had|got|owned|pairs?|ones|versions?|leggings)\s+(?:\w+\s+){0,6}(?:years?\s+ago|last\s+year)|from\s+(?:\w+\s+){0,2}years?\s+ago|since\s+20\d\d"
        r"|every\s+(?:time|pair)\s+(?:\w+\s+){0,4}different|(?:depend\w*|based)\s+on\s+(?:the\s+)?colou?r|(?:other|different)\s+colou?rs?\s+(?:\w+\s+){0,6}(?:different|smaller|bigger|thicker|thinner|fit|not)|(?:black|grey|green|blue|navy|brown)\s+(?:ones|pair)\s+(?:\w+\s+){0,4}(?:different|smaller|bigger|thicker|thinner)|not\s+consist|inconsist|two\s+pairs?\s+(?:\w+\s+){0,4}(?:different|same\s+size)|(?:is|are|was|were|sth\s+is)\s+different\s+this\s+time|has\s+changed|better\s+last\s+time|lowering\s+(?:their\s+|the\s+)?quality|quality\s+(?:is\s+)?(?:definitely\s+)?different|(?:first|firts)\s+(?:two|2)\s+(?:that\s+)?i\s+bou|new\s+fit\s+is\s+off|no\s+consistency")
T['fabric_feel'] = dict(
    label='Fabric hand-feel & comfort (rough/itchy/stiff/plasticky, chafing seams, odour)',
    pat=r"\bitch|scratch(?!ed)|\brough\b|\bstiff\b|\brigid\b|irritat|seams?\s+(?:\w+\s+){0,3}rub|(?<!doesn't\s)(?<!don't\s)\bchaf|plastic|synthetic|not\s+(?:very\s+|that\s+|as\s+)?soft|no\s+air|not\s+breathable|\bsmell|\bstink|odou?r|bulky\s+seam|(?:inseams?|seams?|stitching)\s+(?:\w+\s+){0,3}(?:thick|uncomfortable|bulky)|not\s+(?:very\s+|as\s+)?stretchy|no\s+stretch|barely\s+any\s+stretch|stiff(?:er)?\b|stela|(?:don't|do\s+not|doesn't|does\s+not)\s+stretch(?!\s+out)|too\s+thick|very\s+thick\s+fabric|fabric\s+too\s+thick|(?:very|too)\s+warm|(?:doesn't|don't|didn't|not|unable\s+to)\s+(?:\w+\s+){0,2}breathe?(?:able)?\b(?!\s+again)|breathe\s+at\s+all|andas\s+inte|bathing\s+suit|sandpaper|jab\s+at\s+you|material\s+(?:feels\s+)?(?:wierd|weird)|fabric\s+uncomfortable|(?:feel|feels)\s+weird\b|not\s+moisture[\s-]*wicking|attracted\s+dried\s+grass")
T['low_compression'] = dict(
    label='Too little compression / support / tummy control',
    pat=r"no\s+(?:real\s+)?(?:tummy\s+control|compression|support|shap(?:e|ing)|hold)|(?:zero|little|minimal|not\s+much|barely\s+any|low)\s+(?:compression|support|tummy\s+control)|not\s+(?:\w+\s+){0,2}(?:compressi\w+|supportive)|lack(?:s|ing)?\s+(?:of\s+)?(?:compression|support)|n't\s+(?:have\s+)?any\s+compression|nada\s+de\s+compresi|(?:doesn't|didn't|don't|do\s+not|does\s+not)\s+(?:have\s+)?(?:tummy\s+control|hold\s+(?:\w+\s+){0,2}in|suck\s+(?:\w+\s+){0,2}in)|not\s+holding\s+it\s+in")
T['colour_photo'] = dict(
    label='Colour / print not as pictured (e.g. Black Marl reads grey, washes/flecks faint)',
    pat=r"(?:colou?r|shade|wash\s+design)\s+(?:\w+\s+){0,4}(?:(?:is\s+|was\s+)?(?:not|doesn't|don't)\s+(?:the\s+)?(?:same|match|as\s+the\s+one|true|there)|different\s+(?:from|than|in)|drastically|completely\s+different|looks?\s+(?:nothing|different)|deceiving|misleading|way\s+off|totally\s+wrong)"
        r"|(?:grey|gray|greyish|grayish|blue|teal|darker|lighter)\s+(?:in\s+(?:real\s+life|person)\s+)?th[ae]n\s+(?:in\s+the\s+)?(?:black|picture|photo|pictured|shown|image|online|it\s+appears)|more\s+(?:of\s+a\s+)?(?:\w+\s+)?(?:grey|gray|greyish|grayish|blue|teal|green|brown)\s+(?:colou?r\s+)?th[ae]n|grey,?\s+not\s+black|not\s+true\s+in\s+colou?r|(?:photo|picture|image)s?\s+(?:\w+\s+){0,3}(?:misleading|wasn't|nothing\s+like|not\s+(?:accurate|representative))|nothing\s+like\s+the\s+pic|aren't\s+anything\s+like\s+the\s+picture"
        r"|looks?\s+different\s+in\s+(?:photos|pictures|images|person|real)|different\s+in\s+images|than\s+pictured|from\s+pictured|barely\s+any\s+wash|no\s+wash\s+design|hard\s+to\s+tell\s+on\s+the\s+picture|jiná\s+barva|expecting\s+a\s+\w+\s+pink|just\s+look\s+dirty|look\s+dirty\s+with|not\s+what\s+it\s+seems|thought\s+(?:that\s+)?they\s+would\s+be\s+black|received\s+in\s+grey|much\s+more\s+blue|wrong\s+colou?r\b")
T['service'] = dict(
    label='Order, delivery & returns friction (not the garment)',
    pat=r"never\s+(?:\w+\s+){0,1}(?:received|arrived|got\s+(?:them|it|my|the)|came|delivered|showed\s+up)|not\s+(?:yet\s+)?(?:received|arrived|delivered)\b|n't\s+(?:yet\s+|even\s+|actually\s+)?(?:received|recieved|arrived|been\s+delivered)|still\s+(?:waiting|awaiting|not\s+(?:received|arrived|shipped))|awaiting\s+delivery|(?:slow|late|no|bad)\s+deliver|delivery\s+(?:taking|took|is|was)|courier|customer\s+(?:service|support|care)"
        r"|(?:no|never|still\s+no|waiting\s+(?:\w+\s+){0,2}|haven't\s+(?:got|gotten|received|had))\s+(?:my\s+|a\s+|the\s+)?refund|refund\s+(?:\w+\s+){0,2}(?:yet|never|still|not)|lost\s+(?:in\s+the\s+post|my\s+(?:order|package|parcel))|got\s+lost|wrong\s+(?:size|item|colou?r|product|order)\s+(?:was\s+)?(?:sent|delivered|received|arrived)|(?:received|got|sent\s+(?:me\s+)?)\s+(?:the\s+)?wrong|sent\s+(?:us\s+)?(?:another|the\s+same)\s+(?:set|size|pair)"
        r"|final\s+sale|non[\s-]*returnable|(?:can't|couldn't|cannot|unable\s+to|won't\s+let\s+me|not\s+able\s+to|wouldn't\s+let\s+me)\s+(?:\w+\s+){0,1}(?:return|exchange)|return\s+(?:link|policy|window)|wouldn't\s+(?:exchange|refund)|order\s+(?:hasn't|has\s+not|never|still)|hasn't\s+shipped|not\s+shipped|out\s+of\s+stock|no\s+tags?\b|without\s+(?:a\s+)?tags?|fake\b|stolen|missing\s+(?:item|order)|package\s+(?:\w+\s+){0,2}(?:lost|never|missing)|took\s+so\s+long|yet\s+to\s+receive|(?:no|haven't\s+got(?:ten)?)\s+(?:my\s+)?order|not\s+delivering|non[\s-]*delivery|waiting\s+for\s+over|took\s+(?:weeks|a\s+while)\s+to|already\s+used|tag\s+cut\s+off|cancel(?:led)?|no\s+answer|didn't\s+receive\s+(?:an\s+)?answer|not\s+heard\s+a\s+thing|only\s+refunded|received\s+sweat\s+pants|didn't\s+receive\s+what\s+i\s+ordered|did\s+not\s+receive\s+what|charged\s+(?:an\s+)?extra|did\s+not\s+work\s+again|don't\s+publish\s+reviews|order\s+number|delivery\s+and\s+parcel")

COMP = {k: re.compile(v['pat']) for k, v in T.items()}


def match(theme, t):
    c = COMP[theme]
    for m in c.finditer(t):
        if T[theme].get('negate_simple') and not re.match(r"(?:not|n't|no\b|far|pass|fail|squat|more)", m.group(0)):
            pre = t[max(0, m.start() - 30):m.start()]
            if NEG_BEFORE.search(pre):
                pre2 = t[max(0, m.start() - 70):m.start()]
                if theme != 'see_through' or not WISH_BEFORE.search(pre2):
                    continue  # genuinely negated ("they are not see through", "they didn't roll down")
        if theme == 'waistband_roll' and re.search(r"n't|\bnot\b|never", m.group(0)) and not re.search(r"stay|go\s+up|opposite", m.group(0)):
            continue  # "waistband did not roll" inside the match
        return m
    return None


def colour_family(name):
    n = name.split(' - ')[-1].lower()
    n = re.sub(r'eng-l-a0015|^gs\s+|\bgs\b', ' ', n)
    order = [('black', r'black|onyx|charcoal|obsidian'), ('navy/blue', r'navy|blue|teal|cobalt|indigo'), ('green', r'green|khaki|olive'),
             ('grey', r'grey|gray|smokey|stone'), ('brown', r'brown|espresso|walnut|biscotti|mocha|penny|sandstone|oat|cool brown|cherry brown'),
             ('red/maroon', r'red|maroon|burgundy|chilli|brick|carmine|coral'), ('pink', r'pink|sorbet|fuchsia'), ('purple', r'purple|violet|plum'),
             ('orange/yellow', r'orange|yellow|apricot|zesty'), ('white/cream', r'white|cream|vanilla|coconut')]
    # earliest occurring keyword wins
    best = None
    for fam, pat in order:
        m = re.search(pat, n)
        if m and (best is None or m.start() < best[1]):
            best = (fam, m.start())
    fam = best[0] if best else 'other'
    return fam


if __name__ == '__main__':
    out = {}
    hits = defaultdict(list)
    for x in r:
        t = txt(x)
        x['_t'] = t
        x['_themes'] = set()
        for k in T:
            if match(k, t):
                hits[k].append(x)
                x['_themes'].add(k)
    n12 = sum(1 for x in r if x['stars'] in ('1', '2'))
    n3 = N - n12
    print('N', N, '1-2*', n12, '3*', n3)
    rows = []
    for k in T:
        h = hits[k]
        c12 = sum(1 for x in h if x['stars'] in ('1', '2'))
        rows.append((len(h), k))
        print(f"{k:22s} n={len(h):4d} {100*len(h)/N:5.1f}%  | 1-2*: {100*c12/n12:5.1f}%  3*: {100*(len(h)-c12)/n3:5.1f}%")
    any_product = sum(1 for x in r if x['_themes'] - {'service'})
    only_service = sum(1 for x in r if x['_themes'] == {'service'})
    none = [x for x in r if not x['_themes']]
    print('any product theme', any_product, round(100*any_product/N, 1), '| service-only', only_service, '| no theme', len(none))
    json.dump({k: [x['review_id'] for x in v] for k, v in hits.items()}, open(BASE + r'\_agent_scratch\seamless-complaints\final_hits.json', 'w'))
    json.dump({k: v['pat'] for k, v in T.items()}, open(BASE + r'\_agent_scratch\seamless-complaints\final_patterns.json', 'w'), indent=1)
    # save no-theme reviews for reading
    with open(BASE + r'\_agent_scratch\seamless-complaints\no_theme.txt', 'w', encoding='utf-8') as f:
        for x in none:
            f.write(f"[{x['review_id']}|{x['style_name'][:18]}|{x['stars']}*] {x['_t'][:260]}\n")
