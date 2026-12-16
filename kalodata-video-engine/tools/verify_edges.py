"""Does the mark outlive its painted run?

Looks ONLY at the frames after each run ends, which is where the failure lives: the
sampled panels show the frames the chains measured, and those are the frames most likely
to be painted well.

The first version of this scored "bright and compact" in the render and reported 708
frames, nearly all of them kitchen equipment, jewellery and window light -- a screening
list, not an answer. The question is not whether something bright is there. It is
whether THE MARK is, so ask the mark: build the same appearance model the tracker builds,
from the frames that confirmed it, and score the ORIGINAL at the mark's last known
position. Scoring against the model is only trustworthy inside a small anchored window,
which is exactly the situation here.

A frame is reported when the original still matches the mark AND the render was left
untouched there -- mark present, nothing done about it.
"""
import json, os, sys
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import track_mark as TM
from srcvid import video_path

LOOK = 10


def runs_of(fr):
    out, start, prev = [], fr[0], fr[0]
    for f in fr[1:]:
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
    hi = max(max(want), max(sp))
    cap = cv2.VideoCapture(video_path(v))
    og, i = {}, 0
    while i <= hi:
        ok, im = cap.read()
        if not ok:
            break
        if i in want or i in sp:
            og[i] = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        i += 1
    cap.release()
    tiles, peaks, exts = [], [], []
    for f in sorted(sp):
        if f not in og:
            continue
        for (x, y) in sp[f]:
            t = TM.tile_at(og[f], x, y)
            pe = TM.peak_and_extent(og[f], x, y, 9)
            if t is not None and pe is not None:
                tiles.append(t); peaks.append(pe[2]); exts.append(pe[3])
    if len(tiles) < 5:
        return []
    mk = TM.Mark(tiles, peaks, exts)
    sc = sorted(mk.score(t) for t in tiles)
    # Both obvious bars are wrong, and each was measured rather than argued.
    # The median (the mark's typical showing) misses the real thing: on a deliberately
    # truncated paint of 7549727642426101022 the survivors score 571 to 685 while that
    # model's median is around 700, so the check reported zero. At 0.35 of the tenth
    # percentile it instead matched a white waistband edge at f232 of 7623074617455807757
    # and a bare midriff at f5 of 7679857990484102430, neither of which carries a mark.
    # Just under the tenth percentile catches the survivors and not those two.
    bar = 0.8 * sc[len(sc) // 10]
    # the render: was anything done at this position?
    cap = cv2.VideoCapture('clean/%s.mp4' % v)
    rn, i = {}, 0
    while i <= hi:
        ok, im = cap.read()
        if not ok:
            break
        if i in want:
            rn[i] = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        i += 1
    cap.release()
    hits = []
    for f, (x, y, e) in sorted(want.items()):
        if f not in og or f not in rn:
            continue
        r = TM.best_near(og[f], mk, x, y, 12)
        if r is None or r[2] < bar:
            continue
        H, W = og[f].shape
        x0, y0 = max(0, r[0] - 16), max(0, r[1] - 16)
        x1, y1 = min(W, r[0] + 16), min(H, r[1] + 16)
        # "Untouched" cannot be read as "identical": clean/ is re-encoded at crf 16, so
        # an untouched frame still differs from its source. Measured on a truncated paint
        # of 7549727642426101022, untouched patches read 2.4 to 3.0 and painted ones 5.3
        # to 6.5 -- an absolute threshold of 1.0 was unreachable and reported zero.
        # Compare the patch against the encode noise of the same frame instead.
        d = float(np.abs(og[f][y0:y1, x0:x1].astype(np.int16)
                         - rn[f][y0:y1, x0:x1].astype(np.int16)).mean())
        noise = float(np.abs(og[f].astype(np.int16)
                             - rn[f].astype(np.int16)).mean()) + 0.2
        if d < 1.6 * noise:         # nothing was done where the mark still is
            hits.append((v, f, e, round(r[2], 1), round(bar, 1)))
    return hits


if __name__ == '__main__':
    vids = sorted(f[:-5] for f in os.listdir('spots_t')
                  if f.endswith('.json') and f != 'g.json')
    allh = []
    with ThreadPoolExecutor(6) as ex:
        for h in ex.map(one, vids):
            allh += h
    allh.sort(key=lambda r: -r[3])
    byv = {}
    for h in allh:
        byv.setdefault(h[0], []).append(h)
    print('%d videos checked, %d frames where the mark is still there and the render '
          'was not touched' % (len(vids), len(allh)))
    for v in sorted(byv, key=lambda k: -len(byv[k])):
        fs = sorted(h[1] for h in byv[v])
        print('%-20s %3d frames  %s%s' % (v, len(fs), fs[:12],
                                          ' ...' if len(fs) > 12 else ''))
    json.dump(allh, open('edges.json', 'w'))
