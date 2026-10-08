p = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final.py'
s = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)


# see-through additions
rep(r'''|genomskinlig|doorzichtig"''', r'''|genomskinlig|doorzichtig|läpinäkyv|squad[\s-]*proof|could\s+(?:even\s+)?see\s+my\s+soul|\bse\s+my\s+underwear|see\s+everything\s+(?:of|through)|se\s+ve\s+todo|on\s+vois\s+compl|(?:bum|butt|booty)\s+is\s+(?:completely\s+)?visible|see\s+my\s+skin\s+whenever|not\s+gym\s+proof"''')
# durability additions
rep(r'''|defective|arrived\s+(?:\w+\s+){0,2}(?:broken|damaged)|reikä|hajosi")''', r'''|defective|faulty|arrived\s+(?:\w+\s+){0,2}(?:broken|damaged)|(?:came|it\s+came)\s+(?:damaged|unsewn)|\bbroken\s+from|\bbroke\s+after|damaged\s+with|\bcracks\b|reikä|hajosi|gick\s+sönder|agujero|\bgat\b|freyed|\bran\s+in\s+(?:two|\d)|a\s+run\s+(?:developed|in|all)|\btearing\b|wearing\s+away|wound\s+out|slept\s+at\s+the\s+seam|seams?\s+(?:had\s+)?gone|sean\s+had\s+gone|fabric\s+(?:and\s+threads?\s+)?pull|fabric\s+is\s+pulling|seams?\s+(?:\w+\s+){0,2}(?:are\s+)?pulling|threads?\s+(?:\w+\s+){0,3}loosening"
        r"|logo\s+(?:\w+\s+){0,4}(?:peel|crack|came\s+off|come\s+off|coming\s+off|fell\s+off|fad|wash(?:ed)?\s+off|broke|slit|rajado)|(?:brand\s+sign|sharkprint|branding\s+sticker|print)\s+(?:\w+\s+){0,4}(?:peel|came\s+of|crack)|\bpeel(?:ing|ed|s)?\s+off\b")''')
rep("label='Holes, rips, seam failure, loose threads (incl. defects on arrival)'", "label='Durability & defects: holes, rips, seam failure, loose threads, logo peeling'")
# small / tight additions
rep(r'''|couldn't\s+get\s+(?:\w+\s+){0,2}(?:above|over|past)")''', r'''|couldn't\s+get\s+(?:\w+\s+){0,2}(?:above|over|past)|dug\s+in|waist\s*band\s+(?:\w+\s+){0,3}(?:compressive|narrow|corset)|like\s+a\s+corset|too\s+compressive|too\s+much\s+compression|waist\s+is\s+too\s+narrow|(?:hilariously|ridiculously|v\s+v|two\s+sizes)\s+(?:small|larger)|buy\s+a\s+lot\s+bigger\s+size|barely\s+fit|trop\s+étroit|\bpetit\s+a\s+la\s+taille|way\s+to\s+tie|too\s+tie|jättetrånga|small\s+around\s+legs|compress\s+too\s+much|(?:slightly\s+|a\s+bit\s+)smaller\s+sizing|small\s+in\s+sizing")''')
rep("label='Runs small / too tight (incl. waistband digging)'", "label='Runs small / too tight (incl. over-compressive waistband)'")
# big / loose additions
rep(r'''|\bbagg(?:ing|iness)\b|wrinkl")''', r'''|\bbagg(?:ing|iness)\b|wrinkl|big\s+in\s+size|bigger\s+than\s+(?:the|my|other)|enormes|trop\s+grand|lousse|waistband\s+(?:significantly\s+)?stretched|loss?\s+(?:it|its)\s+stretch")''')
# crotch additions
rep(r'''|lack\s+of\s+(?:a\s+)?(?:front|centre|center)\s+seam|''', r'''|lack\s+of\s+(?:a\s+)?(?:front|centre|center)\s+seam|lack\s+of\s+seam\s+around\s+the\s+crotch|bikini\s+area|private\s+area|barbie\s+crotch|puffy\s+middle|weird\s+front|scrunch\w*\s+(?:at|in)\s+(?:the\s+)?front|front\s+your\s+parts|entre\s+jambe|keep\s+your\s+leg\s+wide\s+open|''')
# waistband additions
rep(r'''|(?:come|comes|coming)\s+down\b",''', r'''|(?:come|comes|coming)\s+down\b|falling\s+off\s+my\s+waist|won't\s+go\s+up\s+or\s+stay\s+up|constantly\s+readjusting|dra\s+upp\s+dem|(?:do|does)\s+the\s+opposite",''')
# length / rise additions
rep(r'''|not\s+long\s+enough|shorter\s+than\s+(?:7/8|other|previous|the)")''', r'''|not\s+long\s+enough|shorter\s+than\s+(?:7/8|other|previous|the)|(?:way\s+)?to\s+short\b|(?:bit|little)\s+long\b(?!\s+(?:time|while|period))|so+\s+long\b|ran\s+a\s+(?:but|bit)\s+short|short\s+in\s+length|longer\s+leg\s+length|look\s+bad\s+in\s+the\s+back\s+because\s+they\s+are\s+short"
        r"|rise\s+(?:is\s+|was\s+)?(?:way\s+)?too\s+(?:high|low)|too\s+low\s+rise|low\s+rise\s+fit|mid[\s-]+rise\s+(?:at\s+best|than|rather)|more\s+mid[\s-]*rise|not\s+(?:\w+\s+)?high[\s-]*waisted\s+enough|(?:wasn't|isn't|not)\s+high[\s-]*waisted|wish\s+the\s+waist\s+came\s+higher|up\s+to\s+my\s+(?:boobs|ribs|breasts|bra)|over\s+my\s+ribs|covers\s+my\s+whole\s+stomach|short(?:er)?\s+torsos?\b")''')
rep("label='Length wrong (mostly too long for petites; some too short for tall)'", "label='Length & rise wrong (too long for petites, short for tall, rise too high/low)'")
# unflattering additions
rep(r'''|(?:didn't|doesn't|did\s+not|does\s+not)\s+shape")''', r'''|(?:didn't|doesn't|did\s+not|does\s+not)\s+shape|very\s+pregnant|not\s+slimming|makes\s+my\s+butt\s+look|(?:butt|bum)\s+look\s+terrible|squeezes\s+my\s+butt|osmickrande|fat\s+coming\s+out|badly\s+fitting\s+underwear|(?:bum\s+lift|lift)\s+part\s+looks\s+strange|contou?r\s+is,?\s+hits|(?:don't|doesn't|didn't)\s+(?:.?lift.?\s+as|give\s+the\s+same\s+snatch)|hoping\s+for\s+more\s+lift|shiny\s+seam|(?:darker|contour|compression)\s+lines\s+(?:\w+\s+){0,3}(?:doesn't|don't|didn't)")''')
# decline additions
rep(r'''|two\s+pairs?\s+(?:\w+\s+){0,4}(?:different|same\s+size)")''', r'''|two\s+pairs?\s+(?:\w+\s+){0,4}(?:different|same\s+size)|(?:is|are|was|were|sth\s+is)\s+different\s+this\s+time|has\s+changed|better\s+last\s+time|lowering\s+(?:their\s+|the\s+)?quality|quality\s+(?:is\s+)?(?:definitely\s+)?different|(?:first|firts)\s+(?:two|2)\s+(?:that\s+)?i\s+bou|new\s+fit\s+is\s+off|no\s+consistency")''')
# fabric feel additions
rep(r'''|no\s+stretch|barely\s+any\s+stretch")''', r'''|no\s+stretch|barely\s+any\s+stretch|stiff(?:er)?\b|stela|(?:don't|do\s+not|doesn't|does\s+not)\s+stretch|too\s+thick|very\s+thick\s+fabric|fabric\s+too\s+thick|(?:very|too)\s+warm|breathe|bathing\s+suit|sandpaper|jab\s+at\s+you|material\s+(?:feels\s+)?(?:wierd|weird)|fabric\s+uncomfortable|(?:feel|feels)\s+weird\b|not\s+moisture[\s-]*wicking|attracted\s+dried\s+grass")''')
# service additions
rep(r'''|missing\s+(?:item|order)|package\s+(?:\w+\s+){0,2}(?:lost|never|missing)|took\s+so\s+long")''', r'''|missing\s+(?:item|order)|package\s+(?:\w+\s+){0,2}(?:lost|never|missing)|took\s+so\s+long|yet\s+to\s+receive|(?:no|haven't\s+got(?:ten)?)\s+(?:my\s+)?order|not\s+delivering|non[\s-]*delivery|waiting\s+for\s+over|took\s+(?:weeks|a\s+while)\s+to|already\s+used|tag\s+cut\s+off|cancel(?:led)?|no\s+answer|didn't\s+receive\s+(?:an\s+)?answer|not\s+heard\s+a\s+thing|only\s+refunded|received\s+sweat\s+pants|didn't\s+receive\s+what\s+i\s+ordered|did\s+not\s+receive\s+what|charged\s+(?:an\s+)?extra|did\s+not\s+work\s+again|don't\s+publish\s+reviews|order\s+number|delivery\s+and\s+parcel")''')
# new colour/photo theme
rep("T['service'] = dict(", r'''T['colour_photo'] = dict(
    label='Colour / print not as pictured (e.g. Black Marl reads grey, washes/flecks faint)',
    pat=r"(?:colou?r|shade|wash\s+design)\s+(?:\w+\s+){0,4}(?:(?:is\s+|was\s+)?(?:not|doesn't|don't)\s+(?:the\s+)?(?:same|match|as\s+the\s+one|true|there)|different\s+(?:from|than|in)|drastically|completely\s+different|looks?\s+(?:nothing|different)|deceiving|misleading|way\s+off|totally\s+wrong)"
        r"|(?:grey|gray|greyish|grayish|blue|teal|darker|lighter)\s+(?:in\s+(?:real\s+life|person)\s+)?th[ae]n\s+(?:in\s+the\s+)?(?:black|picture|photo|pictured|shown|image|online|it\s+appears)|more\s+(?:of\s+a\s+)?(?:\w+\s+)?(?:grey|gray|greyish|grayish|blue|teal|green|brown)\s+(?:colou?r\s+)?th[ae]n|grey,?\s+not\s+black|not\s+true\s+in\s+colou?r|(?:photo|picture|image)s?\s+(?:\w+\s+){0,3}(?:misleading|wasn't|nothing\s+like|not\s+(?:accurate|representative))|nothing\s+like\s+the\s+pic|aren't\s+anything\s+like\s+the\s+picture"
        r"|looks?\s+different\s+in\s+(?:photos|pictures|images|person|real)|different\s+in\s+images|than\s+pictured|from\s+pictured|barely\s+any\s+wash|no\s+wash\s+design|hard\s+to\s+tell\s+on\s+the\s+picture|jiná\s+barva|expecting\s+a\s+\w+\s+pink|just\s+look\s+dirty|look\s+dirty\s+with|not\s+what\s+it\s+seems|thought\s+(?:that\s+)?they\s+would\s+be\s+black|received\s+in\s+grey|much\s+more\s+blue|wrong\s+colou?r\b")
T['service'] = dict(''')
open(p, 'w', encoding='utf-8').write(s)
print('patched')
