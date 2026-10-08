p = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final.py'
s = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)


# holes: drop 'shrunk'
rep(r'''|an\s+arrow\s+formed|\bshrunk\b|damaged")''', r'''|an\s+arrow\s+formed|damaged")''')
# big_loose: FPs
rep(r'''|(?<!even\s)(?<!though\s)(?<!if\s)\bloose(?:r)?\b(?!\s+(?:threads?|stitch\w*|strings?|seams?))''', r'''|(?<!even\s)(?<!though\s)(?<!if\s)(?<!when\sthey\sare\s)\bloose(?:r)?\b(?!\s+(?:threads?|stitch\w*|strings?|seams?|me\b))''')
rep(r'''|size\s+down|sized\s+down|sizing\s+down|extra\s+fabric''', r'''|(?<!all\s)size\s+down|(?<!had\si\s)sized\s+down|sizing\s+down|extra\s+fabric''')
# unflattering FPs
rep(r'''|makes\s+my\s+butt\s+look|''', r'''|makes\s+my\s+butt\s+look\s+(?:weird|odd|terrible|flat|bad|strange|botched|square|saggy)|''')
rep(r'''|cellulite|every\s+(?:little\s+)?(?:lump|bump|dimple|roll)|shows?\s+everything|''', r'''|cellulite|every\s+(?:little\s+)?(?:lump|bump|dimple|roll)|shows?\s+everything(?!\s+underneath)|''')
# length FP
rep(r'''pat=r"too\s+long(?!\s+(?:for\s+shipping|to\s+(?:ship|arrive|deliver)))''', r'''pat=r"(?<!shipping\s)(?<!took\s)(?<!taking\s)too\s+long(?!\s+(?:for\s+shipping|to\s+(?:ship|arrive|deliver)))''')
# decline FPs: time-ago phrases need a purchase anchor
rep(r'''|downgrade|(?:years?|months?)\s+ago|last\s+year|since\s+20\d\d''', r'''|downgrade|(?:bought|ordered|purchased|had|got|owned|pairs?|ones|versions?|leggings)\s+(?:\w+\s+){0,6}(?:years?\s+ago|last\s+year)|from\s+(?:\w+\s+){0,2}years?\s+ago|since\s+20\d\d''')
# fabric feel FPs
rep(r'''|stiff(?:er)?\b|stela|(?:don't|do\s+not|doesn't|does\s+not)\s+stretch|too\s+thick''', r'''|stiff(?:er)?\b|stela|(?:don't|do\s+not|doesn't|does\s+not)\s+stretch(?!\s+out)|too\s+thick''')
rep(r'''|(?:very|too)\s+warm|breathe|bathing\s+suit''', r'''|(?:very|too)\s+warm|(?:doesn't|don't|didn't|not|unable\s+to)\s+(?:\w+\s+){0,2}breathe?(?:able)?\b(?!\s+again)|breathe\s+at\s+all|andas\s+inte|bathing\s+suit''')
rep(r'''|scratch(?!ed\s+during)|''', r'''|scratch(?!ed)|''')
# service FP
rep(r'''|n't\s+(?:yet\s+|even\s+|actually\s+)?(?:received|recieved|arrived|come|been\s+delivered)''', r'''|n't\s+(?:yet\s+|even\s+|actually\s+)?(?:received|recieved|arrived|been\s+delivered)''')
open(p, 'w', encoding='utf-8').write(s)
print('patched3')
