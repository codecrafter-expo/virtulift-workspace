"""Try several fills on one frame and look at them together."""
import cv2, numpy as np, sys
import glyph_remove as G

src, vid, out = sys.argv[1], sys.argv[2], sys.argv[3]
spots = [tuple(int(z) for z in a.split(',')) for a in sys.argv[4:]]
want = {f for f, _, _ in spots}
cap = cv2.VideoCapture('%s/%s.mp4' % (src, vid)); got = {}; i = 0
while i <= max(want):
    ok, img = cap.read()
    if not ok: break
    if i in want: got[i] = img
    i += 1
cap.release()

def mask_of(img, x, y):
    """The same blob the eraser picks, as a mask on the full frame."""
    H, W = img.shape[:2]; P = 34
    y0, y1 = max(0, y - P), min(H, y + P); x0, x1 = max(0, x - P), min(W, x + P)
    win = img[y0:y1, x0:x1].astype(np.float32)
    wh, ww = win.shape[:2]; cy, cx = y - y0, x - x0
    yy, xx = np.mgrid[0:wh, 0:ww].astype(np.float32)
    rad = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
    gray = win @ np.array([0.114, 0.587, 0.299], np.float32)
    bg = cv2.medianBlur(gray.astype(np.uint8), 19).astype(np.float32)
    diff = np.abs(gray - bg)
    out_r = rad > 18
    tol = max(3.0 * (float(np.median(diff[out_r])) if out_r.any() else 4.0), 10.0)
    dv = ((diff > tol * 1.5) & (rad <= 22)).astype(np.uint8)
    n, lab = cv2.connectedComponents(dv)
    hit = lab[int(cy), int(cx)]
    if hit == 0 and n > 1:
        ys_, xs_ = np.where(dv > 0)
        j = int(np.argmin((ys_ - cy) ** 2 + (xs_ - cx) ** 2)); hit = lab[ys_[j], xs_[j]]
    sel = ((lab == hit) & (rad <= 16)).astype(np.uint8) if hit else (rad <= 9).astype(np.uint8)
    sel = cv2.dilate(sel, np.ones((3, 3), np.uint8), 2)
    m = np.zeros(img.shape[:2], np.uint8); m[y0:y1, x0:x1] = sel * 255
    return m

T, R = 230, 55
rows = []
for f, x, y in spots:
    img = got[f]; H, W = img.shape[:2]
    cut = lambda a: cv2.resize(a[max(0, y-R):min(H, y+R), max(0, x-R):min(W, x+R)],
                               (T, T), interpolation=cv2.INTER_NEAREST)
    m = mask_of(img, x, y)
    variants = [(img, 'orig'),
                (G.erase(img.copy(), x, y, np.random.default_rng(7)), 'plane'),
                (cv2.inpaint(img, m, 4, cv2.INPAINT_NS), 'NS r4'),
                (cv2.inpaint(img, m, 4, cv2.INPAINT_TELEA), 'TELEA r4')]
    col = np.zeros((len(variants) * (T + 22), T, 3), np.uint8)
    for k, (a, lab) in enumerate(variants):
        col[k * (T + 22) + 22:(k + 1) * (T + 22)] = cut(a)
        cv2.putText(col, '%s f%d' % (lab, f), (3, k * (T + 22) + 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (120, 255, 120), 1)
    rows.append(col)
cv2.imwrite(out, np.hstack(rows)); print(out)
