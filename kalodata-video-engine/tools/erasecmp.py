"""Original, old fill, new fill -- the same frames side by side.

A fill change is only safe if it is checked where it was failing AND where it was
already working. The second half is the one that gets skipped, and it is how a fix for
one video breaks nine others.

    python erasecmp.py <src_dir> <vid> <out.png> f,x,y [f,x,y ...]
"""
import cv2, importlib, numpy as np, sys
import glyph_remove as NEW
try:                                  # a copy of the previous eraser, if one is kept
    OLD = importlib.import_module('glyph_remove_old')
except ImportError:
    OLD = None

src, vid, out = sys.argv[1], sys.argv[2], sys.argv[3]
spots = [tuple(int(z) for z in a.split(',')) for a in sys.argv[4:]]
want = {f for f, _, _ in spots}
cap = cv2.VideoCapture('%s/%s.mp4' % (src, vid)); got = {}; i = 0; mx = max(want)
while i <= mx:
    ok, img = cap.read()
    if not ok: break
    if i in want: got[i] = img
    i += 1
cap.release()

T, R = 230, 55
cols = []
for f, x, y in spots:
    img = got.get(f)
    if img is None: continue
    H, W = img.shape[:2]
    cut = lambda a: cv2.resize(a[max(0, y-R):min(H, y+R), max(0, x-R):min(W, x+R)],
                               (T, T), interpolation=cv2.INTER_NEAREST)
    a = cut(img)
    c = cut(NEW.erase(img.copy(), x, y, np.random.default_rng(7)))
    panes = [(a, 'f%d orig' % f)]
    if OLD is not None:
        panes.append((cut(OLD.erase(img.copy(), x, y, np.random.default_rng(7))), 'old'))
    panes.append((c, 'NEW'))
    col = np.zeros((len(panes) * (T + 22), T, 3), np.uint8)
    for k, (tile, lab) in enumerate(panes):
        col[k * (T + 22) + 22:(k + 1) * (T + 22)] = tile
        cv2.putText(col, lab, (3, k * (T + 22) + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                    (120, 255, 120), 1)
    cols.append(col)
cv2.imwrite(out, np.hstack(cols)); print(out, len(cols))
