"""How much of the neighbourhood is one continuous field of fabric.

Every false positive so far lives somewhere cluttered: an earring against hair and
skin, a ring against fingers, an anklet against a rug, a pole against sky and road.
The glyph lives in the middle of a legging -- tens of thousands of pixels of nearly
one colour. Measured over a window far wider than the mark itself, that is a strong,
cheap prior that none of the appearance features capture.
"""
import cv2, numpy as np

WIN = 161
TOL = 14


def fabric_frac(img, x, y, win=WIN, tol=TOL):
    H, W = img.shape[:2]
    h = win // 2
    y0, y1 = max(0, y - h), min(H, y + h)
    x0, x1 = max(0, x - h), min(W, x + h)
    reg = img[y0:y1, x0:x1]
    if reg.size == 0:
        return 0.0, 0.0
    lab = cv2.cvtColor(reg, cv2.COLOR_BGR2LAB).astype(np.float32)
    med = np.median(lab.reshape(-1, 3), axis=0)
    d = np.linalg.norm(lab - med[None, None, :], axis=2)
    frac = float((d <= tol).mean())
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV)
    satstd = float(np.std(hsv[:, :, 1]))
    return frac, satstd
