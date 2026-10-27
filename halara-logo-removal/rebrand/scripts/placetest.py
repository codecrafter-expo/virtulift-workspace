"""Draw the derived wordmark rect and block quad on sample frames."""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blockart

F, placep, out = sys.argv[1], sys.argv[2], sys.argv[3]
frames = json.loads(sys.argv[4])
place = json.load(open(placep))
tiles = []
for n in frames:
    im = cv2.imread(os.path.join(F, "f%04d.png" % n))
    if im is None:
        continue
    vis = im.copy()
    p = place.get(str(n))
    if p:
        cx, cy, w, h, ang = p["cx"], p["cy"], p["w"], p["h"], p["angle"]
        # the measured wordmark rect
        box = cv2.boxPoints(((cx, cy), (w, h), ang)).astype(int)
        cv2.polylines(vis, [box], True, (0, 255, 0), 2)
        # the block that will be blanked and restamped
        q = blockart.block_quad(cx, cy, 1.0, ang, w, h)
        cv2.polylines(vis, [q.astype(int)], True, (0, 255, 255), 2)
        cv2.putText(vis, "f%d %s ang=%.0f w=%.0f" % (n, p["src"], ang, w),
                    (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 255), 2)
        x0, y0 = q.min(axis=0)
        x1, y1 = q.max(axis=0)
    else:
        cv2.putText(vis, "f%d NO PLACEMENT" % n, (8, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 0, 255), 2)
        x0, y0, x1, y1 = 0, 0, im.shape[1], im.shape[0]
    pad = 70
    x0, y0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
    x1, y1 = min(im.shape[1], int(x1 + pad)), min(im.shape[0], int(y1 + pad))
    c = vis[y0:y1, x0:x1]
    sc = 480.0 / max(1, c.shape[0])
    tiles.append(cv2.resize(c, (max(1, int(c.shape[1] * sc)), 480),
                            interpolation=cv2.INTER_CUBIC))
W = max(t.shape[1] for t in tiles)
tiles = [cv2.copyMakeBorder(t, 0, 0, 0, W - t.shape[1], cv2.BORDER_CONSTANT,
                            value=(0, 0, 0)) for t in tiles]
cv2.imwrite(out, np.vstack(tiles))
print("wrote", out)
