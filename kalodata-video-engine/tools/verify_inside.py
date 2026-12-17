"""Is the mark still visible in the render, on a frame the painter was given?

verify_edges.py only looks AFTER a run ends. The other half is inside it.

The first version of this asked whether the eraser had REFUSED the frame, by comparing
the original against the render. That question cannot be answered that way: a real patch
on 7618978136344104205 runs 82 to 124 px inside a 32x32 window, which moves the window's
mean by less than the encode noise, so 572 frames came back "refused" when the painter
had in fact painted every one of them.

Scoring the appearance model on the render does not work either, and for a reason worth
writing down: a RESIDUE is plainly visible to the eye but scores nowhere near an intact
mark, so a bar set from intact marks lets every partial erase through. On that same
video it reported zero while a dot sits on the waistband at f7 and f8.

What does work is asking how much of the mark is still there. Measure the blob peak at
the spot in the source, measure it again in the render, and take the ratio. On
7618978136344104205 the frames that came out clean keep 4 to 6 per cent of the original
peak and the frames with a visible dot keep 31 to 86 per cent. Nothing else tried in
this project separates those two populations so plainly.

One more thing is needed to read that ratio honestly. A high ratio means either "the
eraser tried and left most of it" or "the eraser never touched this, and rightly so,
because the tracker had wandered onto an earring". Those are opposite verdicts. Peak
alone cannot tell them apart -- an untouched earring went from 34 to 28 on encode noise
and landed in the same band as a half-erased logo. paint_spots.py now writes
clean/<id>.acted.json recording the changed-pixel count for every spot it was given, so
this reads what happened instead of inferring it.
"""
import json, os, sys
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import track_mark as TM
from srcvid import video_path


def one(v):
    sp = {int(k): [tuple(p) for p in x]
          for k, x in json.load(open('spots_t/%s.json' % v)).items()}
    if not sp:
        return []
    hi = max(sp)
    og, rn = {}, {}
    for path, store in ((video_path(v), og), ('clean/%s.mp4' % v, rn)):
        cap = cv2.VideoCapture(path); i = 0
        while i <= hi:
            ok, im = cap.read()
            if not ok:
                break
            if i in sp:
                store[i] = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            i += 1
        cap.release()
    acted = {}
    ap = 'clean/%s.acted.json' % v
    if os.path.exists(ap):
        for f, lst in json.load(open(ap)).items():
            for rec in lst:
                x, y, n = rec[0], rec[1], rec[2]
                acted[(int(f), x, y)] = None if n < 0 else n
    hits = []
    for f in sorted(sp):
        if f not in og or f not in rn:
            continue
        for (x, y) in sp[f]:
            n = acted.get((f, x, y))
            if not n:
                continue            # the eraser declined; that is its job, not a miss
            a = TM.peak_and_extent(og[f], x, y, 9)
            b = TM.peak_and_extent(rn[f], x, y, 9)
            if a is None or b is None or a[2] < 25.0:
                continue            # nothing bright was there to begin with
            kept = b[2] / a[2]
            if kept < 0.30:
                continue            # gone
            lv = TM.annulus_level(rn[f], x, y)
            if lv is None or lv >= 95 or b[3] > 14:
                continue            # not a bright speck on dark cloth
            hits.append((v, f, x, y, round(kept, 2), round(lv), round(a[2]), round(b[2]), n))
    return hits


if __name__ == '__main__':
    vids = sorted(f[:-5] for f in os.listdir('spots_t')
                  if f.endswith('.json') and f != 'g.json')
    allh = []
    with ThreadPoolExecutor(6) as ex:
        for h in ex.map(one, vids):
            allh += h
    byv = {}
    for h in allh:
        byv.setdefault(h[0], []).append(h)
    print('%d videos checked, %d spots the eraser worked on where a bright speck on '
          'dark cloth still survives' % (len(vids), len(allh)))
    for v in sorted(byv, key=lambda k: -len(byv[k])):
        fs = sorted(h[1] for h in byv[v])
        print('%-20s %3d  %s%s' % (v, len(fs), fs[:12], ' ...' if len(fs) > 12 else ''))
    json.dump(allh, open('inside.json', 'w'))
