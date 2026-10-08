import os, glob, numpy as np, cv2, sys
import heroqc_lib as L
def mask_of(rgb, T=5.0):
    lab = L.srgb_to_lab(rgb)
    fr = np.concatenate([lab[:16].reshape(-1,3), lab[-16:].reshape(-1,3), lab[:, :16].reshape(-1,3), lab[:, -16:].reshape(-1,3)])
    ref = np.median(fr, 0)
    d = np.sqrt(((lab - ref)**2).sum(-1))
    m = (d > T).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 800: keep[lbl == i] = 1
    return keep, lab, ref, d
for name in sys.argv[1:]:
    rgb = L.load_rgb(os.path.join(L.DL, name + ".png"))
    m, lab, ref, d = mask_of(rgb)
    ys, xs = np.nonzero(m)
    print(name, "bbox x %d-%d y %d-%d" % (xs.min(), xs.max(), ys.min(), ys.max()))
    top = np.array([np.argmax(m[:, x]) if m[:, x].any() else -1 for x in range(m.shape[1])])
    bot = np.array([m.shape[0]-1-np.argmax(m[::-1, x]) if m[:, x].any() else -1 for x in range(m.shape[1])])
    xs_ = np.nonzero(top >= 0)[0]
    s = " ".join("%d:%d/%d" % (x, top[x], bot[x]) for x in xs_[::8])
    print(s)
