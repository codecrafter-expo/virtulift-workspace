"""Put many flagged boundaries on one sheet, so they can be judged by eye in batches.

verify_edges.py reports frames; what matters is CLUSTERS, because a boundary that fires
fires for most of the ten frames it is looked at. Nine sampled clusters came out one
real to eight false -- trophies on a shelf, a bracelet, hair, a bare midriff -- so the
report is a screen and the eye is the verdict, and the eye needs them side by side.

Each cluster gets two columns: the frame that scored highest and one three frames later.
Original on top, render below. A real survivor shows the same bright speck in both rows.

    python cluster_sheet.py <page> [per_page]
"""
import json, os, sys
import cv2
import numpy as np
from srcvid import video_path

T = 104
page = int(sys.argv[1]) if len(sys.argv) > 1 else 0
per = int(sys.argv[2]) if len(sys.argv) > 2 else 18

e = json.load(open('edges.json'))
best = {}
for v, f, end, sc, bar in e:
    k = (v, end)
    if k not in best or sc > best[k][1]:
        best[k] = (f, sc)
cl = sorted(best.items(), key=lambda kv: -kv[1][1])
total = (len(cl) + per - 1) // per
chunk = cl[page * per:(page + 1) * per]
if not chunk:
    print('no clusters on page %d (of %d)' % (page, total)); sys.exit()

spots = {}
rows_o, rows_r, labels = [], [], []
for (v, end), (f, sc) in chunk:
    if v not in spots:
        spots[v] = json.load(open('spots_t/%s.json' % v))
    x, y = spots[v][str(end)][0]
    want = [f, f + 3]
    og, rn = {}, {}
    for path, store in ((video_path(v), og), ('clean/%s.mp4' % v, rn)):
        cap = cv2.VideoCapture(path); i = 0
        while i <= max(want):
            ok, im = cap.read()
            if not ok:
                break
            if i in want:
                store[i] = im
            i += 1
        cap.release()
    for i in want:
        for store, dst in ((og, rows_o), (rn, rows_r)):
            if i not in store:
                dst.append(np.zeros((T, T, 3), np.uint8)); continue
            im = store[i]; H, W = im.shape[:2]
            x0, y0 = max(0, x - 42), max(0, y - 42)
            x1, y1 = min(W, x + 42), min(H, y + 42)
            t = cv2.resize(im[y0:y1, x0:x1], (T, T), interpolation=cv2.INTER_NEAREST)
            dst.append(t)
    labels.append('%s f%d' % (v[-6:], f))

sheet = np.vstack([np.hstack(rows_o), np.hstack(rows_r)])
bar = np.zeros((20, sheet.shape[1], 3), np.uint8)
for j, lab in enumerate(labels):
    cv2.putText(bar, lab, (j * T * 2 + 3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.38,
                (0, 255, 0), 1)
out = 'sheet_edges_%d.png' % page
cv2.imwrite(out, np.vstack([bar, sheet]))
print('%s  page %d of %d  (%d clusters, %d in all)'
      % (out, page, total - 1, len(chunk), len(cl)))
