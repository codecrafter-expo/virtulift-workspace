"""Zero tolerance: check EVERY frame the mark was measured on, in the render.

The old verifier checked the 20 best frames of each accepted track. A flash does not
live in the best frames -- it lives in the ones the detector found hardest, which is
exactly the set a top-20 sample leaves out. So: every measured frame, plus a margin
either side, matched in a tight window at the position the mark actually occupied.
"""
import json, cv2, sys, numpy as np
sys.path.insert(0, '.')
import glyph_paint as GP

sw, src, accept, margin = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
d = json.load(open(sw))
idx = [int(i) for i in accept.split(',') if i.strip() != '']
want = {}
for ti in idx:
    t = d['tracks'][ti]
    sc = float(np.median([p['scale'] for p in t['pts']]))
    for p in t['pts']:
        want.setdefault(p['f'], []).append((p['x'], p['y'], sc))
    for f in range(t['f0'] - margin, t['f1'] + margin + 1):
        if f not in want:
            near = min(t['pts'], key=lambda z: abs(z['f'] - f))
            want.setdefault(f, []).append((near['x'], near['y'], sc))

cap = cv2.VideoCapture(src)
bad = []; fi = 0; checked = 0
while True:
    ok, img = cap.read()
    if not ok: break
    for (x, y, sc) in want.get(fi, []):
        checked += 1
        hit = GP.local(img, x, y, sc, 16, 0.0)
        if hit and hit[2] >= 0.62:
            bad.append({'f': fi, 'x': hit[0], 'y': hit[1], 'ncc': round(hit[2], 3)})
    fi += 1
cap.release()
bad.sort(key=lambda z: -z['ncc'])
json.dump(bad, open(sw.replace('.json', '_bad.json'), 'w'))
print('checked %d frame-positions, %d above 0.62' % (checked, len(bad)))
for b in bad[:12]:
    print('   f%-5d (%4d,%4d)  %.3f' % (b['f'], b['x'], b['y'], b['ncc']))
