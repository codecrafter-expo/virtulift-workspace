"""Did the mark go, and did the patch stay invisible? Measured on the RENDER.

The window matters. A 68 px window reports the best match ANYWHERE near the old spot,
so a seam highlight or a fold two centimetres away scores as a surviving logo and sends
you chasing frames that were already clean. Measure where the mark actually was.
"""
import json, cv2, numpy as np, sys
sys.path.insert(0, '.')
import glyph_find as GF

acc = json.load(open('accept_all.json'))
bad = []
for v, (findir, idx) in acc.items():
    d = json.load(open('%s/%s.json' % (findir, v)))
    want = {}
    for ti in idx:
        for p in sorted(d['tracks'][ti]['pts'], key=lambda z: -z['ncc'])[:20]:
            want.setdefault(p['f'], []).append(p)
    # sequential, for the same reason the scanner is: a sought frame is not always the
    # frame you asked for, and verifying the wrong picture proves nothing
    cap = cv2.VideoCapture('clean/%s.mp4' % v)
    worst, wf = 0.0, -1
    fi = 0
    while want:
        ok, img = cap.read()
        if not ok:
            break
        for p in want.pop(fi, []):
            y0, x0 = max(0, p['y'] - 15), max(0, p['x'] - 15)
            sub = img[y0:p['y'] + 15, x0:p['x'] + 15]
            if sub.size == 0:
                continue
            m = max([z['ncc'] for z in GF.dense(sub, 0.30, 2)], default=0.0)
            if m > worst:
                worst, wf = m, p['f']
        fi += 1
    cap.release()
    flag = worst >= 0.55
    print('%-22s %.3f  %s' % (v, worst, '*** CHECK f%d ***' % wf if flag else 'OK'))
    if flag:
        bad.append((v, wf))
json.dump(bad, open('bad_final.json', 'w'))
print('\nflagged %d of %d' % (len(bad), len(acc)))
print('VERIFYDONE')
