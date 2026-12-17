"""Which runs is the eraser half-failing on?

verify_inside.py reports every spot where a bright speck survives on dark cloth. Most of
those are not failures: the tracker is generous on purpose, so it visits bracelets, nails
and bare arms, and something bright is still there afterwards because it was never the
mark. The two biggest contributors are exactly that -- a wrist with a bracelet on
7600168647008587038 and an arm against a wall on 7623074617455807757.

The real failure has a signature those lack. On a run that really is following a mark,
most frames come out at 4 to 6 per cent of the source peak, and the failures sit at 30
per cent and up in the middle of them -- f7 to f10 of 7618978136344104205, where a dot
is plainly visible in the render while f0 to f6 of the same run are clean. A run that
never cleans anything was never on a mark.

So: judge the RUN first. If it clears at least a third of its spots to near-nothing, the
tracker was on a mark and the spots it left behind are misses worth looking at.
"""
import json, os, sys
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import track_mark as TM
from srcvid import video_path

CLEAN = 0.15        # kept at or below this: the mark is gone
LEFT = 0.30         # kept at or above this: something is still there
SHARE = 0.33        # a run must clear at least this share to count as on-mark


def one(v):
    sp = {int(k): [tuple(p) for p in x]
          for k, x in json.load(open('spots_t/%s.json' % v)).items()}
    ap = 'clean/%s.acted.json' % v
    if not sp or not os.path.exists(ap):
        return []
    acted = {}
    for f, lst in json.load(open(ap)).items():
        for rec in lst:
            # n < 0 means the gate refused the spot: there was nothing under it to
            # erase, so it is not a run that "left something behind" -- it is a run
            # that was never on a mark at that frame.
            x, y, n = rec[0], rec[1], rec[2]
            acted[(int(f), x, y)] = None if n < 0 else n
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
    kept = {}
    for f in sorted(sp):
        if f not in og or f not in rn:
            continue
        for (x, y) in sp[f]:
            a = TM.peak_and_extent(og[f], x, y, 9)
            b = TM.peak_and_extent(rn[f], x, y, 9)
            if a is None or b is None or a[2] < 25.0:
                continue
            kept[(f, x, y)] = b[2] / a[2]
    fr = sorted(sp)
    runs, st, pv = [], fr[0], fr[0]
    for f in fr[1:]:
        if f - pv > 2:
            runs.append((st, pv)); st = f
        pv = f
    runs.append((st, pv))
    out = []
    for (s, e) in runs:
        ks = [(k, val) for k, val in kept.items() if s <= k[0] <= e]
        if len(ks) < 6:
            continue
        share = sum(1 for _, val in ks if val <= CLEAN) / float(len(ks))
        if share < SHARE:
            continue                      # this run was never on a mark
        bad = [k for k, val in ks if val >= LEFT and acted.get(k)]
        if bad:
            out.append((v, s, e, len(ks), round(share, 2), sorted({k[0] for k in bad})))
    return out


if __name__ == '__main__':
    vids = sorted(f[:-5] for f in os.listdir('spots_t')
                  if f.endswith('.json') and f != 'g.json')
    allr = []
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(one, vids):
            allr += r
    allr.sort(key=lambda r: -len(r[5]))
    nf = sum(len(r[5]) for r in allr)
    print('%d videos checked | %d on-mark runs leave something behind | %d frames | '
          '%d videos affected' % (len(vids), len(allr), nf, len({r[0] for r in allr})))
    for r in allr[:25]:
        print('  %-20s run f%-5d-%-5d  cleared %3.0f%% of %3d  leaves %2d: %s'
              % (r[0], r[1], r[2], r[4] * 100, r[3], len(r[5]), r[5][:10]))
    json.dump(allr, open('residue_runs.json', 'w'))
