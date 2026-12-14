"""Did anything survive where a mark was painted? Measured on the RENDER's own sweep.

Not a verdict -- an ordering. It asks one question: in the render, is there still a
high-scoring detection at a frame and place that was painted? A hit is a thing to go and
LOOK at, and a clean report is not proof of anything, because the render sweep is the
same detector that has missed marks before. It is here to point the eye, not to replace
it.

    python survivors.py <accept.json> <groups.json> <orig_sweep> <render_sweep> [radius]
"""
import json, os, sys
from collections import defaultdict

ACC, GRP, SW0, SW1 = sys.argv[1:5]
R = int(sys.argv[5]) if len(sys.argv) > 5 else 45
acc, grp = json.load(open(ACC)), json.load(open(GRP))

for v in sorted(acc):
    if not acc[v]:
        continue
    tr0 = json.load(open('%s/%s.json' % (SW0, v)))['tracks']
    painted = defaultdict(list)                     # frame -> [(x, y)]
    for gi in acc[v]:
        for c in grp[v][gi]:
            for p in tr0[int(c)]['pts']:
                painted[p['f']].append((p['x'], p['y']))
    rp = '%s/%s.json' % (SW1, v)
    if not os.path.exists(rp):
        print(v, 'NO RENDER SWEEP'); continue
    hits = []
    for ch in json.load(open(rp))['tracks']:
        for p in ch['pts']:
            for x, y in painted.get(p['f'], ()):
                if abs(p['x'] - x) <= R and abs(p['y'] - y) <= R:
                    hits.append((round(p['ncc'], 3), p['f'], p['x'], p['y']))
    hits.sort(reverse=True)
    n = len(painted)
    if hits:
        print(v, 'painted frames', n, '| survivors', len(hits), '| top', hits[:5])
    else:
        print(v, 'painted frames', n, '| nothing at a painted spot')
