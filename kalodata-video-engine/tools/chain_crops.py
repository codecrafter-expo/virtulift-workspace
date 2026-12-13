"""Keep a normalised picture of every chain, so review and matching never re-decode.

One crop per chain, taken at its peak frame, at the scale the match was made on, resized
to a fixed box and contrast-normalised. Two uses:
  * the review sheets, so a person sees the shape rather than a 12 px speck;
  * matching against the marks already CONFIRMED BY EYE. The drawn template cannot tell
    a glyph from fabric -- fabric scores 0.78 on it and a real glyph 0.69 -- but the
    confirmed crops are the artwork itself, photographed on real garments in real light.
"""
import json
import os
import sys

import cv2
import numpy as np

BOX = 48


def crop(img, x, y, scale):
    r = max(10, int(16 * scale))
    h, w = img.shape[:2]
    x0, y0, x1, y1 = x - r, y - r, x + r + 1, y + r + 1
    if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
        pad = max(-x0, -y0, x1 - w, y1 - h, 0)
        img = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
        x0 += pad; y0 += pad; x1 += pad; y1 += pad
    c = img[y0:y1, x0:x1]
    return cv2.resize(c, (BOX, BOX), interpolation=cv2.INTER_CUBIC)


def run(vid, sweep_dir, vdir, out_dir):
    d = json.load(open(os.path.join(sweep_dir, vid + '.json')))
    want = {}
    for j, ch in enumerate(d['tracks']):
        pk = max(ch['pts'], key=lambda p: p['ncc'])
        want.setdefault(pk['f'], []).append((j, pk))
    cap = cv2.VideoCapture(os.path.join(vdir, vid + '.mp4'))
    out = np.zeros((len(d['tracks']), BOX, BOX, 3), np.uint8)
    got = np.zeros(len(d['tracks']), bool)
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in want:
            for j, pk in want[fi]:
                out[j] = crop(img, pk['x'], pk['y'], pk.get('scale', 1.0))
                got[j] = True
        fi += 1
    cap.release()
    np.savez_compressed(os.path.join(out_dir, vid + '.npz'), crops=out, got=got)
    return vid, int(got.sum())


if __name__ == '__main__':
    os.makedirs(sys.argv[4], exist_ok=True)
    print(*run(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]))
