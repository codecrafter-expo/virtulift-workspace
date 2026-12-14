"""Score every chain in the uncapped sweep, and report how well the score separates.

Leave-one-VIDEO-out: a video that donated exemplars is never scored against its own
crops, or a confirmed mark would be matching itself and the number would mean nothing.

The report is the point. A score is only allowed to ORDER the review, and only if the
confirmed marks sit above the bulk of everything else; it is never a gate, because the
one thing this project has proved repeatedly is that a threshold throws evidence away.
"""
import json, os
import numpy as np
import mfilter as M

bk = M.bank('labels_pos2.json', 'crops2')
lab = json.load(open('labels_pos2.json'))
print('bank videos', len(bk), 'exemplars', sum(len(v) for v in bk.values()), flush=True)

out, pos, neg = {}, [], []
for f in sorted(os.listdir('crops2')):
    if not f.endswith('.npz'):
        continue
    vid = f[:-4]
    z = np.load(os.path.join('crops2', f))
    cr, got = z['crops'], z['got']
    sc = M.scorer(bk, exclude=vid)
    s = {}
    for j in range(len(cr)):
        if not got[j]:
            continue
        u = M.unit(cr[j])
        if u is None:
            continue
        s[str(j)] = round(sc(cr[j]), 1)
    out[vid] = s
    p = set(lab.get(vid, []))
    for j, v in s.items():
        (pos if int(j) in p else neg).append(v)
    print(vid, len(s), flush=True)

json.dump(out, open('mf2.json', 'w'))
pos.sort(); neg.sort()
print()
print('confirmed  n=%d  min=%.1f  p10=%.1f  median=%.1f' % (
    len(pos), pos[0], pos[len(pos)//10], pos[len(pos)//2]))
print('others     n=%d  median=%.1f  p90=%.1f  p99=%.1f  max=%.1f' % (
    len(neg), neg[len(neg)//2], neg[int(len(neg)*.9)], neg[int(len(neg)*.99)], neg[-1]))
fl = pos[0]
above = sum(1 for v in neg if v >= fl)
print()
print('at the lowest confirmed score (%.1f): %d of %d other chains are above it (%.1f%%)'
      % (fl, above, len(neg), 100.0*above/len(neg)))
print('so reviewing everything at or above it means looking at %d chains, %.1f a video'
      % (above + len(pos), (above + len(pos)) / 60.0))
