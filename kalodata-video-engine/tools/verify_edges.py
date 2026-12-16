"""Check the END of every painted run against the render, which is where marks survive.

The failure this whole tracker exists to fix was invisible to every sampled check we
had, because the sampled frames were the ones the chains measured -- the frames most
likely to be painted well. A mark that outlives its span shows up only at the boundary,
so look there and nowhere else: the last painted frame of each run and the frames just
after it, in the render.

Reports a score per boundary: how much bright compact structure sits at the mark's last
known position in the frames AFTER the run ends. High means the mark is still there and
nothing is covering it.
"""
import json, os, sys
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor

LOOK = 8        # frames past the end of a run to inspect


def runs_of(frames):
    out, start, prev = [], frames[0], frames[0]
    for f in frames[1:]:
        if f - prev > 2:
            out.append((start, prev)); start = f
        prev = f
    out.append((start, prev))
    return out


def one(v):
    sp = {int(k): [tuple(p) for p in x]
          for k, x in json.load(open('spots_t/%s.json' % v)).items()}
    if not sp:
        return []
    want = {}
    for (s, e) in runs_of(sorted(sp)):
        x, y = sp[e][0]
        for f in range(e + 1, e + 1 + LOOK):
            want.setdefault(f, (x, y, e))
    if not want:
        return []
    cap = cv2.VideoCapture('clean/%s.mp4' % v)
    hi = max(want)
    i, hits = 0, []
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    while i <= hi:
        ok, img = cap.read()
        if not ok:
            break
        if i in want:
            x, y, e = want[i]
            H, W = img.shape[:2]
            x0, y0 = max(0, x - 18), max(0, y - 18)
            x1, y1 = min(W, x + 18), min(H, y + 18)
            if x1 - x0 > 10 and y1 - y0 > 10:
                g = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
                th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k)
                pk = float(th.max())
                blob = (th >= 0.5 * pk).astype(np.uint8) if pk > 0 else None
                ext = 0.0
                if blob is not None:
                    n, lab, st, _ = cv2.connectedComponentsWithStats(blob, 8)
                    yy, xx = np.where(th == pk)
                    li = lab[yy[0], xx[0]]
                    ext = float(max(st[li, cv2.CC_STAT_WIDTH], st[li, cv2.CC_STAT_HEIGHT]))
                # a surviving mark is BRIGHT and SMALL; a bright wall is bright and big
                if pk >= 28.0 and ext <= 14.0:
                    hits.append((v, i, e, round(pk, 1), round(ext, 1)))
        i += 1
    cap.release()
    return hits


if __name__ == '__main__':
    vids = sorted(f[:-5] for f in os.listdir('spots_t')
                  if f.endswith('.json') and f != 'g.json')
    allh = []
    with ThreadPoolExecutor(6) as ex:
        for h in ex.map(one, vids):
            allh += h
    allh.sort(key=lambda r: -r[3])
    print('boundaries inspected: %d videos, %d suspicious frames' % (len(vids), len(allh)))
    for r in allh[:40]:
        print('%-20s f%-5d (run ended f%-5d) peak %5.1f ext %4.1f' % r)
    json.dump(allh, open('edges.json', 'w'))
