p = r'C:\Users\keita\OneDrive\Desktop\Gym Shark\_agent_scratch\seamless-complaints\final.py'
s = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)


# negation: only for affirmative-sense tokens
rep('''        if T[theme].get('negate_simple'):
            pre = t[max(0, m.start() - 30):m.start()]''', '''        if T[theme].get('negate_simple') and not re.match(r"(?:not|n't|no\\b|far|pass|fail|squat|more)", m.group(0)):
            pre = t[max(0, m.start() - 30):m.start()]''')
# see-through extra
rep(r'''|see\s+my\s+skin\s+whenever|not\s+gym\s+proof"''', r'''|see\s+my\s+skin\s+whenever|not\s+gym\s+proof|not\s+100%\s+squat[\s-]*proof|\bser\s+through|underwear\s+lining\s+is\s+visibl"''')
rep(r'''(?:show(?:s|ed|ing)?\s+through|(?:is|was)\s+(?:\w+\s+)?visible)",''', r'''(?:show(?:s|ed|ing)?\s+through|(?:is|was|are|were)\s+(?:\w+\s+)?visible)",''')
# durability extra
rep(r'''|\bpeel(?:ing|ed|s)?\s+off\b")''', r'''|\bpeel(?:ing|ed|s)?\s+off\b|\bmarks?\s+on\s+(?:them|it|the)|(?<!sweat\s)\bstain(?:ed|s)?\b|dirty\s+mark|arrived\s+dirty|gone\s+funny|fabric\s+is\s+all\s+weird|started\s+to\s+wear\b|an\s+arrow\s+formed|\bshrunk\b|damaged")''')
# generic sizing-off theme inserted before big_loose
rep("T['big_loose'] = dict(", r'''T['sizing_off'] = dict(
    label='Sizing inconsistent / does not match size guide (direction unstated)',
    pat=r"siz(?:e|es|ing)\s+(?:\w+\s+){0,3}(?:(?:is|are|was)\s+)?(?:so\s+|all\s+|way\s+|completely\s+|absolutely\s+)?(?:off|wrong|inaccurate|inconsistent|ridiculous|inconsistant)\b|siz(?:e|es|ing)\s+(?:\w+\s+){0,3}(?:not\s+(?:as\s+per|accurate|consistent|realistic|as\s+advertised)|aren't\s+realistic|(?:don't|do\s+not|doesn't)\s+(?:ever\s+)?match)"
        r"|size\s+guide\s+(?:\w+\s+){0,3}(?:not\s+accurate|wrong|inaccurate)|not\s+(?:really\s+)?fit\s+to\s+size|grandeur\s+ne\s+sont\s+pas|crazy\s+sizes|horrendous\s+sizing|sizing\s+(?:is|was)\s+(?:so\s+)?(?:bad|weird|strange|odd|difficult|disappointing)|sizes?\s+(?:is\s+)?not\s+as\s+per|not\s+consistent\s+(?:in|with)\s+siz|one\s+pair\s+fits\s+like")
T['big_loose'] = dict(''')
open(p, 'w', encoding='utf-8').write(s)
print('patched2')
