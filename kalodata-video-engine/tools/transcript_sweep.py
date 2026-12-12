"""Sweep tier-0 transcripts with a deliberately over-eager matcher.

Detection already ran exact + fuzzy (difflib, ratio 0.82) over every transcript, so
a tier-0 video has no mute span by that standard. The standard has two known holes.
Whisper writes the brand as "Hilara", "Hilaria", "Haliera" and worse, and difflib
only sees one token at a time -- "ha lara" or "how lara" is two tokens and matches
nothing. This widens both: a consonant skeleton (h-l-r) over single tokens AND
adjacent pairs, a lowered ratio, and the Halara product lines by name.

It decides nothing. Everything it finds is printed with surrounding words so a
person can read it and say whether the brand is spoken.
"""
import difflib
import json
import os
import re
import sys

SKEL_TARGET = 'hlr'
LINES = ['ultrasculpt', 'ultra sculpt', 'softlyzero', 'softly zero', 'cloudful',
         'breezeful', 'so cinched', 'magic rib', 'everyday rib', 'halaraapp']
LOOSE_RATIO = 0.70


def skeleton(w):
    return re.sub(r'[^bcdfghjklmnpqrstvwxyz]', '', w.lower())


def sweep(text):
    """Return (reason, matched text, context) for anything brand-shaped."""
    out = []
    low = (text or '').lower()
    for line in LINES:
        i = low.find(line)
        if i >= 0:
            out.append(('product-line', line, text[max(0, i - 60):i + 80]))
    for sub in ('lara', 'hala', 'alar', 'halla'):
        for m in re.finditer(sub, low):
            out.append(('substring:' + sub, text[m.start():m.end() + 4],
                        text[max(0, m.start() - 60):m.end() + 60]))
    toks = [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z'’]*", text or '')]
    for i, (w, s, e) in enumerate(toks):
        sk = skeleton(w)
        if len(w) >= 4 and sk.startswith('hl') and SKEL_TARGET in sk[:4]:
            out.append(('skeleton', w, text[max(0, s - 60):e + 60]))
        if len(w) >= 5:
            r = difflib.SequenceMatcher(None, w.lower(), 'halara').ratio()
            if LOOSE_RATIO <= r < 0.82:
                out.append(('loose-fuzzy %.2f' % r, w, text[max(0, s - 60):e + 60]))
        if i + 1 < len(toks):
            w2, _s2, e2 = toks[i + 1]
            pair = (w + w2).lower()
            if skeleton(pair).startswith(SKEL_TARGET) and 4 <= len(pair) <= 10:
                r = difflib.SequenceMatcher(None, pair, 'halara').ratio()
                if r >= LOOSE_RATIO:
                    out.append(('two-token %.2f' % r, w + ' ' + w2,
                                text[max(0, s - 60):e2 + 60]))
    seen, uniq = set(), []
    for o in out:
        k = (o[0].split()[0], o[1].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(o)
    return uniq


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ids = [r['video_id'] for r in json.load(
        open(os.path.join(here, sys.argv[1] if len(sys.argv) > 1
                          else 'shortlist_tier0_nothing_found.json'), encoding='utf-8'))]
    n_audio = n_empty = 0
    flagged = []
    for vid in ids:
        d = json.load(open(os.path.join(here, 'detections', vid + '.json'), encoding='utf-8'))
        t = d.get('transcript') or ''
        if not d.get('has_audio'):
            n_audio += 1
        if not t.strip():
            n_empty += 1
            continue
        hits = sweep(t)
        if hits:
            flagged.append((vid, d.get('duration'), hits))

    print('tier-0 videos            : %d' % len(ids))
    print('  no audio track         : %d' % n_audio)
    print('  empty transcript       : %d  (no speech found; nothing to mute)' % n_empty)
    print('  FLAGGED for reading    : %d' % len(flagged))
    print()
    for vid, dur, hits in flagged:
        print('%s  (%.0fs)' % (vid, dur or 0))
        for kind, what, ctx in hits[:4]:
            print('    [%s] %r' % (kind, what))
            print('        ...%s...' % ' '.join(ctx.split()))
    json.dump([{'video_id': v, 'hits': [list(h) for h in hs]} for v, _d, hs in flagged],
              open(os.path.join(here, 'tier0_transcript_flags.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
