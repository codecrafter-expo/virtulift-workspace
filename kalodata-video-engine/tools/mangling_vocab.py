"""What words did Whisper actually write where the brand was probably spoken?

The stored transcripts are the mangled output, so they are the right place to look
for manglings -- no re-transcription needed to FIND them, only to time them.
Score every distinct word in the corpus against 'halara' several ways and print the
vocabulary, so the classes of error are visible rather than guessed.
"""
import collections
import difflib
import glob
import json
import os
import re

VOWELS = 'aeiou'


def squeeze(w):
    """Collapse doubles and drop vowel identity: halara/hilara/hallara -> hVlVrV."""
    w = re.sub(r'(.)\1+', r'\1', w.lower())
    return re.sub(r'[aeiou]', 'V', w)


TARGET = squeeze('halara')
rows = collections.Counter()
ctxs = {}
for f in glob.glob('detections/*.json'):
    d = json.load(open(f, encoding='utf-8'))
    t = d.get('transcript') or ''
    for m in re.finditer(r"[A-Za-z][A-Za-z'’]{2,18}", t):
        w = m.group(0)
        lw = w.lower().strip("'’")
        if lw in ('halara', "halara's"):
            continue
        sq = squeeze(lw)
        r1 = difflib.SequenceMatcher(None, lw, 'halara').ratio()
        r2 = difflib.SequenceMatcher(None, sq, TARGET).ratio()
        if max(r1, r2) >= 0.62 and len(lw) >= 4:
            rows[lw] += 1
            ctxs.setdefault(lw, ' '.join(t[max(0, m.start() - 50):m.end() + 50].split()))

print('%-16s %6s  %s' % ('word', 'count', 'a sample in context'))
print('-' * 100)
for w, n in rows.most_common(40):
    print('%-16s %6d  ...%s...' % (w, n, ctxs[w][:72]))
print()
print('distinct candidate words: %d, total occurrences: %d' % (len(rows), sum(rows.values())))
