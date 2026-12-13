"""Find every appearance of THIS video's own mark, using the mark itself as the template.

The drawn template cannot separate a glyph from fabric across the corpus, and neither can
matching against confirmed marks from OTHER videos -- different garment, light and camera.
Within one video none of that varies. So once a chain is confirmed by eye, cut the real
patch out of the frame it was confirmed on and look for THAT everywhere.

This is the safety net for an appearance no chain reached. A chain ends where the score
dipped under the sweep floor; the mark does not stop existing, and it comes back when she
turns again. On 7600168647008587038 the only confirmed chain covers f825-943 of 1389.

COARSE TO FINE, or it does not finish. Twenty-five template variants against every full
frame is 35k matchTemplate calls on 1080x1920 and ran past ten minutes for one video. The
coarse pass runs at half scale with six variants; only frames that respond at all are then
measured at full resolution. Half scale is enough to notice a 20 px sparkle is there --
deciding exactly where it sits is the fine pass's job.
"""
import json
import os
import sys

import cv2
import numpy as np

ANG = (-15, 0, 15)
SCL = (0.9, 1.15)
COARSE_KEEP = 0.45          # measure at full res above this; below it there is nothing


def patches(img, x, y, scale, div=1):
    r = max(8, int(13 * scale))
    h, w = img.shape[:2]
    x0, y0 = max(0, x - r), max(0, y - r)
    p = cv2.cvtColor(img[y0:min(h, y + r + 1), x0:min(w, x + r + 1)],
                     cv2.COLOR_BGR2GRAY).astype(np.float32)
    if min(p.shape) < 9:
        return []
    out = []
    for s in SCL:
        k = max(9, int(p.shape[0] * s / div))
        q = cv2.resize(p, (k, k))
        c = (k / 2.0 - 0.5, k / 2.0 - 0.5)
        for a in ANG:
            M = cv2.getRotationMatrix2D(c, a, 1.0)
            out.append(cv2.warpAffine(q, M, (k, k), flags=cv2.INTER_LINEAR,
                                      borderMode=cv2.BORDER_REFLECT))
    return out


def best_of(g, tpl):
    bv, bx, by = -1.0, 0, 0
    for t in tpl:
        if t.shape[0] >= min(g.shape):
            continue
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > bv:
            bv, bx, by = mv, ml[0] + t.shape[1] // 2, ml[1] + t.shape[0] // 2
    return bv, bx, by


def main(vid, anchors, out_path, vdir='../videos'):
    path = os.path.join(vdir, vid + '.mp4')
    cap = cv2.VideoCapture(path)
    need = {int(a[0]) for a in anchors}
    tc, tf, fi = [], [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in need:
            for a in anchors:
                if int(a[0]) == fi:
                    tc.extend(patches(img, int(a[1]), int(a[2]), float(a[3]), div=2))
                    tf.extend(patches(img, int(a[1]), int(a[2]), float(a[3]), div=1))
        fi += 1
    cap.release()
    if not tc:
        print('NO TEMPLATE', vid)
        return
    cap = cv2.VideoCapture(path)
    best, fi = [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        half = cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2))
        cv, cx, cy = best_of(half, tc)
        if cv >= COARSE_KEEP:
            fv, fx, fy = best_of(g, tf)
        else:
            fv, fx, fy = cv, cx * 2, cy * 2
        best.append({'f': fi, 'ncc': round(float(fv), 3), 'x': int(fx), 'y': int(fy)})
        fi += 1
    cap.release()
    json.dump({'video': vid, 'anchors': anchors, 'best': best}, open(out_path, 'w'))
    v = sorted(b['ncc'] for b in best)
    print(vid, 'frames', len(best), 'median', v[len(v) // 2],
          'p90', v[int(len(v) * .9)], 'max', v[-1], flush=True)


if __name__ == '__main__':
    main(sys.argv[1], json.loads(sys.argv[2]), sys.argv[3])
