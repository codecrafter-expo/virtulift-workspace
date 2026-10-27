"""Before/after of the tag rebrand on sample frames."""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blockart
from render_rebrand import stamp

F, placep, monop, out = sys.argv[1:5]
frames = json.loads(sys.argv[5])
place = json.load(open(placep))
art = blockart.build(560, int(560 * blockart.BH / blockart.BW), monop)
rng = np.random.default_rng(7)
tiles = []
for n in frames:
    im = cv2.imread(os.path.join(F, "f%04d.png" % n))
    if im is None:
        continue
    before = im.copy()
    p = place.get(str(n))
    px = 0
    if p:
        q = blockart.block_quad(p["cx"], p["cy"], 1.0, p["angle"], p["w"], p["h"])
        px = stamp(im, q, art, rng)
        x0, y0 = q.min(axis=0)
        x1, y1 = q.max(axis=0)
    else:
        x0, y0, x1, y1 = 0, 0, im.shape[1], im.shape[0]
    pad = 55
    x0, y0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
    x1, y1 = min(im.shape[1], int(x1 + pad)), min(im.shape[0], int(y1 + pad))
    a = before[y0:y1, x0:x1]
    b = im[y0:y1, x0:x1]
    sc = 440.0 / max(1, a.shape[0])
    a = cv2.resize(a, (max(1, int(a.shape[1] * sc)), 440), interpolation=cv2.INTER_CUBIC)
    b = cv2.resize(b, (max(1, int(b.shape[1] * sc)), 440), interpolation=cv2.INTER_CUBIC)
    t = np.hstack([a, np.full((440, 5, 3), (0, 255, 255), np.uint8), b])
    cv2.putText(t, "f%d px=%d" % (n, px), (6, 22), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 255, 255), 2)
    tiles.append(t)
W = max(t.shape[1] for t in tiles)
tiles = [cv2.copyMakeBorder(t, 0, 0, 0, W - t.shape[1], cv2.BORDER_CONSTANT,
                            value=(0, 0, 0)) for t in tiles]
cv2.imwrite(out, np.vstack(tiles))
print("wrote", out)
