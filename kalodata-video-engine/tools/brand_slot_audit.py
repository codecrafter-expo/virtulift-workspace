"""Look at the word that sits where a brand name goes.

A mangling I have not thought of will not match any pattern I write. But it will
still occupy the brand slot: "these X leggings", "from X", "by X". Enumerate what
actually fills that slot across tier 0, drop the ordinary English that belongs
there, and read what is left.
"""
import collections
import json
import re

ORDINARY = set("""the these those my your her his our their a an some new other
black white grey gray blue pink red green brown tan navy beige cream olive purple
best favorite favourite only same two three four five all both most such good great
amazing perfect comfy comfortable soft cute nice little big long short high low
workout gym yoga running casual everyday seamless viral flare wide straight
compression scrunch tummy butt booty buttery stretchy thick thin cheap expensive
right left front back full half mid regular plus petite tall curvy size sized
color colored colour coloured print printed ribbed lined fleece winter summer
old second first next last one more another any every no not very really just
super ultra buttery crossover pocket pocketed cargo biker bike jean denim leather
dress sweat track cycling lounge sleep pajama matching athletic active""".split())
NOUNS = r'(?:leggings?|tights?|pants?|sets?|shorts?|bras?|joggers?)'

ids = [r['video_id'] for r in json.load(open('shortlist_tier0_nothing_found.json', encoding='utf-8'))]
slot = collections.Counter()
where = collections.defaultdict(list)
for vid in ids:
    d = json.load(open('detections/%s.json' % vid, encoding='utf-8'))
    t = d.get('transcript') or ''
    for pat in (r"\b(?:these|those|the|my|her|their|some)\s+([A-Za-z][\w'’]{2,20})\s+" + NOUNS,
                r"\b(?:from|by|it's|its)\s+(?:the\s+brand\s+)?([A-Z][\w'’]{2,20})\b",
                r"\bbrand\s+([A-Za-z][\w'’]{2,20})\b"):
        for m in re.finditer(pat, t, re.I):
            w = m.group(1).lower().strip("'’")
            if w in ORDINARY or len(w) < 3:
                continue
            slot[w] += 1
            if len(where[w]) < 2:
                where[w].append((vid, ' '.join(t[max(0, m.start() - 40):m.end() + 45].split())))

print('%-16s %5s  %s' % ('word in brand slot', 'n', 'where'))
print('-' * 104)
for w, n in slot.most_common(28):
    vid, ctx = where[w][0]
    print('%-16s %5d  %s  ...%s...' % (w, n, vid[-7:], ctx[:62]))
