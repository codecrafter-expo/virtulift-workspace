"""Measure candidate review rules against the 84 confirmed marks.

A rule is only usable if it catches EVERY confirmed mark. What is then interesting is how
many chains it asks a person to look at: that number is the whole cost of the project.
Drift is computed straight from the sweep file -- the span of the chain's positions -- so
no video is decoded to run this.
"""
import json, os

def drift(ch):
    xs = [p['x'] for p in ch['pts']]; ys = [p['y'] for p in ch['pts']]
    return max(max(xs) - min(xs), max(ys) - min(ys))

mf = json.load(open('mf2.json'))
lab = json.load(open('labels_pos2.json'))
V = {}
for f in sorted(os.listdir('sweep2')):
    vid = f[:-5]
    tr = json.load(open(os.path.join('sweep2', f)))['tracks']
    rows = []
    for j, ch in enumerate(tr):
        pk = max(ch['pts'], key=lambda p: p['ncc'])
        rows.append(dict(j=j, mf=mf.get(vid, {}).get(str(j), 0.0), ncc=pk['ncc'],
                         n=len(ch['pts']), dr=drift(ch)))
    V[vid] = rows

RULES = [
    ('mf>=100',                    lambda r: r['mf'] >= 100),
    ('mf>=100 or ncc>=.80',        lambda r: r['mf'] >= 100 or r['ncc'] >= 0.80),
    ('mf>=100 or (ncc>=.75&dr>=6)',lambda r: r['mf'] >= 100 or (r['ncc'] >= 0.75 and r['dr'] >= 6)),
    ('mf>=100 or (ncc>=.78&dr>=6)',lambda r: r['mf'] >= 100 or (r['ncc'] >= 0.78 and r['dr'] >= 6)),
    ('mf>=50  or (ncc>=.75&dr>=6)',lambda r: r['mf'] >= 50  or (r['ncc'] >= 0.75 and r['dr'] >= 6)),
    ('ncc>=.75 & dr>=6',           lambda r: r['ncc'] >= 0.75 and r['dr'] >= 6),
    ('ncc>=.72 & dr>=6',           lambda r: r['ncc'] >= 0.72 and r['dr'] >= 6),
]
print('%-32s %7s %8s %8s  %s' % ('rule', 'caught', 'reviewed', 'per vid', 'missed'))
for name, f in RULES:
    caught = tot = 0; missed = []
    for vid, rows in V.items():
        keep = {r['j'] for r in rows if f(r)}
        tot += len(keep)
        for j in lab.get(vid, []):
            if j in keep:
                caught += 1
            else:
                missed.append('%s#%d' % (vid[-4:], j))
    print('%-32s %4d/84 %8d %8.0f  %s' % (name, caught, tot, tot/60.0,
          ','.join(missed[:6]) + ('...' if len(missed) > 6 else '') if missed else '-'))
