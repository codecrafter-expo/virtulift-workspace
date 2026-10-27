"""Before/after using the TRACKED quads rather than per-frame colour fits."""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card import card_blob
import tagart, retag

F, canonp, monop, trackp, out = sys.argv[1:6]
frames = json.loads(sys.argv[6])
canon = json.load(open(canonp))
track = json.load(open(trackp))
art = tagart.build(520, 1000, canon, monop)
rng = np.random.default_rng(7)
tiles = []
for n in frames:
    im = cv2.imread(os.path.join(F, "f%04d.png" % n))
    if im is None: continue
    before = im.copy()
    rec = track.get(str(n))
    px, cc = 0, 0.0
    if rec:
        q = np.float32(rec["quad"]); cc = rec["cc"]
        # the card mask only limits spill onto hands and hair, so a partial mask
        # is fine here: the geometry comes from the track, not from the colour
        blob = card_blob(im)
        if blob is not None:
            blob = cv2.dilate(blob, np.ones((15, 15), np.uint8), 2)
        px = retag.apply(im, q, art, blob, rng)
        x0, y0 = q.min(axis=0); x1, y1 = q.max(axis=0)
    else:
        x0, y0, x1, y1 = 0, 0, im.shape[1], im.shape[0]
    pad = 34
    x0, y0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
    x1, y1 = min(im.shape[1], int(x1 + pad)), min(im.shape[0], int(y1 + pad))
    a = before[y0:y1, x0:x1]; b = im[y0:y1, x0:x1]
    sc = 500.0 / max(1, a.shape[0])
    a = cv2.resize(a, (max(1, int(a.shape[1]*sc)), 500), interpolation=cv2.INTER_CUBIC)
    b = cv2.resize(b, (max(1, int(b.shape[1]*sc)), 500), interpolation=cv2.INTER_CUBIC)
    t = np.hstack([a, np.full((500, 5, 3), (0, 255, 255), np.uint8), b])
    cv2.putText(t, "f%d cc=%.2f px=%d" % (n, cc, px), (6, 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    tiles.append(t)
W = max(t.shape[1] for t in tiles)
tiles = [cv2.copyMakeBorder(t,0,0,0,W-t.shape[1],cv2.BORDER_CONSTANT,value=(0,0,0)) for t in tiles]
cv2.imwrite(out, np.vstack(tiles)); print("wrote", out)
