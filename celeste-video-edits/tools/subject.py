"""subject.py - where in the frame is the creator, and what must never be covered.

The text audit tells us where the creator's own captions are. It says nothing about
where the creator IS. Dropping an offer block onto a face, or onto the waistband the
whole video exists to show, passes a text-collision check and still ruins the ad.

So this pass measures, band by band (24 horizontal bands over the frame height),
three things a text block must respect:

  faces    Haar frontal + profile over sampled frames. A band that ever holds a face
           is forbidden outright - there is no acceptable amount of face to cover.

  motion   mean absolute difference between consecutive samples. Where the creator
           moves is where the eye goes; a band with high motion is where the demo is
           happening (the squat, the turn, the waistband pull).

  detail   edge density. A flat wall scores near zero; a body, a garment seam or a
           busy room scores high. Text sits best on flat.

Everything is measured only inside the horizontal strip the overlay would actually
occupy (TEXT_X0..TEXT_X1), because the offer block is left-aligned and does not care
what is happening on the right-hand side of the frame.

  python tools/subject.py --ids data/ids.txt --src <dir> [--workers 6]
"""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor, as_completed

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANDS = 24
SAMPLE_FPS = 3.0
MAX_FRAMES = 240
# The offer block is left-aligned starting at x 0.069 and the longest line
# ("GET 1 FREE" at cap height 118) runs to roughly x 0.62. The wordmark is centred.
# Measuring the union keeps one map usable for both.
TEXT_X0, TEXT_X1 = 0.04, 0.70

_frontal = _profile = None


def cascades():
    global _frontal, _profile
    if _frontal is None:
        d = os.path.join(os.path.dirname(cv2.__file__), 'data')
        _frontal = cv2.CascadeClassifier(os.path.join(d, 'haarcascade_frontalface_alt2.xml'))
        _profile = cv2.CascadeClassifier(os.path.join(d, 'haarcascade_profileface.xml'))
    return _frontal, _profile


def analyse(path):
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    step = max(1, int(round(src_fps / SAMPLE_FPS)))

    x0, x1 = int(TEXT_X0 * W), int(TEXT_X1 * W)
    face = np.zeros(BANDS)
    motion = np.zeros(BANDS)
    detail = np.zeros(BANDS)
    n_motion = 0
    n_frames = 0
    prev_strip = None
    frontal, profile = cascades()

    idx = 0
    while n_frames < MAX_FRAMES:
        if not cap.grab():
            break
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok and frame is not None:
                n_frames += 1
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

                # Faces are looked for across the WHOLE frame: a face at x 0.8 still
                # anchors the band, and a block in that band reads as covering her.
                small = cv2.resize(gray, (240, int(240 * H / max(1, W))))
                sc = W / 240.0
                found = []
                for cas, flags in ((frontal, 0), (profile, 0)):
                    try:
                        found += list(cas.detectMultiScale(small, 1.12, 5, flags,
                                                           (24, 24)))
                    except Exception:
                        pass
                for (fx, fy, fw, fh) in found:
                    ty0 = (fy * sc) / H * BANDS
                    ty1 = ((fy + fh) * sc) / H * BANDS
                    for k in range(BANDS):
                        if ty1 > k and ty0 < k + 1:
                            face[k] += 1

                strip = gray[:, x0:x1]
                if prev_strip is not None and prev_strip.shape == strip.shape:
                    diff = cv2.absdiff(strip, prev_strip)
                    n_motion += 1
                    for k in range(BANDS):
                        a, b = int(k * H / BANDS), int((k + 1) * H / BANDS)
                        motion[k] += float(diff[a:b].mean())
                prev_strip = strip

                edges = cv2.Canny(cv2.GaussianBlur(strip, (3, 3), 0), 60, 160)
                for k in range(BANDS):
                    a, b = int(k * H / BANDS), int((k + 1) * H / BANDS)
                    detail[k] += float(edges[a:b].mean())
        idx += 1
    cap.release()

    nf = max(1, n_frames)
    nm = max(1, n_motion)
    face = face / nf                      # fraction of sampled frames with a face here
    motion = motion / nm
    detail = detail / nf
    # Normalise motion and detail to 0..1 against their own maxima: what matters is
    # which band is busiest in THIS clip, not an absolute threshold that would call a
    # dim bedroom clip "empty everywhere" and a bright gym clip "busy everywhere".
    motion = motion / max(1e-6, motion.max())
    detail = detail / max(1e-6, detail.max())
    return {
        'width': W, 'height': H, 'frames': n_frames,
        'face': [round(float(v), 3) for v in face],
        'motion': [round(float(v), 3) for v in motion],
        'detail': [round(float(v), 3) for v in detail],
    }


def one(args):
    vid, src, out = args
    try:
        rec = analyse(os.path.join(src, vid + '.mp4'))
        rec['id'] = vid
        with open(os.path.join(out, vid + '.json'), 'w', encoding='utf-8') as f:
            json.dump(rec, f, indent=1)
        return vid, True, 'faces in %d bands' % sum(1 for v in rec['face'] if v > 0.02)
    except Exception as e:
        return vid, False, '%s: %s' % (type(e).__name__, e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'subject'))
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    os.makedirs(a.out, exist_ok=True)
    todo = [i for i in ids
            if a.force or not os.path.exists(os.path.join(a.out, i + '.json'))]
    print('subject map for %d of %d' % (len(todo), len(ids)), flush=True)
    done = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one, (i, a.src, a.out)) for i in todo]
        for f in as_completed(futs):
            vid, ok, msg = f.result()
            done += 1
            print('[%3d/%3d] %s %s  %s' % (done, len(todo), 'ok ' if ok else 'ERR',
                                           vid, msg), flush=True)


if __name__ == '__main__':
    main()
