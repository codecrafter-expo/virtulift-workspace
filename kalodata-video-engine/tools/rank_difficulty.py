"""Rank the corpus from easiest to hardest to de-brand.

WHAT THE CORPUS ACTUALLY LOOKS LIKE. The probe clip used to build the logo pass was
a rack of hangers in a store, dense with garment marks. The corpus is not that. In a
random sample of twelve, not one legging showed a Halara mark -- they are plain --
while the loose mark detector fired 2 to 20 times a frame on jewellery, teeth, skin
highlights, a phone and cabinet hardware. Running the mark pass blind over this
corpus would paint patches over all of those and make the videos obviously edited.

What does carry the brand here: burned-in captions ("Halaras buttery soft
ULTRASCULPT leggings..."), the spoken name, and the green swing tag held up to
camera. So the mark count used for ranking is gated hard -- a mark has to be
template-like AND small AND white AND strongly separated from the cloth -- and a
video only lands in the visual-repair tier on that evidence or a tag.

Difficulty here means RISK OF A VISIBLE EDIT, not how long the pass takes. A video
whose only Halara is spoken is trivial: the mute is exact and the picture is copied
untouched. One where the brand sits large on moving cloth is where a repair shows.

The free signals come from the detection JSON (OCR boxes, mute spans). The garment
mark and the swing tag need the picture, so each video is sampled: 12 frames evenly
spaced, and 12 more interleaved when the first pass finds nothing, because a video
wrongly called clean is the costly mistake.

Sampling sets ORDER only. Every video still goes through the full per-frame pass and
is verified before it can be called postable.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import logo_scan as S          # noqa: E402
import logo_clean as C         # noqa: E402

SAMPLES = 12
STRICT_CLS = 0.85      # a loose bar is meaningless here: see the note above
STRICT_R_MAX = 20.0    # a real garment mark is small; a big one is a highlight
STRICT_RING = 90.0
_TPL = {}


def _templates(tdir):
    if 'v' not in _TPL:
        _TPL['v'] = S.load_templates(tdir)
    return _TPL['v']


def _scan_frames(cap, idxs, templates, zones):
    """Marks that clear a strict bar, and tag presence, on the given frames.

    Walks the file with grab(), which skips the colour conversion, and only decodes
    at the sample points. Seeking to twelve arbitrary frames costs more than this on
    a long video, because each seek decodes from the preceding keyframe.
    """
    marks_per, radii, tags, seen = [], [], 0, 0
    want = set(int(i) for i in idxs)
    last = max(want) if want else -1
    pos = 0
    while pos <= last:
        if pos not in want:
            if not cap.grab():
                break
            pos += 1
            continue
        ok, frame = cap.retrieve() if cap.grab() else (False, None)
        pos += 1
        if not ok:
            continue
        seen += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        n = 0
        for (cx, cy, w, h) in C.find_blobs(gray, hsv, zones):
            cs, _t = C.classify(gray, cx, cy, w, h, templates)
            if cs < STRICT_CLS:
                continue
            if C.ring_contrast(gray, cx, cy, w, h) < STRICT_RING:
                continue
            rr = C.refine_mark(gray, cx, cy, w, h, hsv)[2]
            if rr > STRICT_R_MAX:
                continue
            n += 1
            radii.append(rr)
        marks_per.append(n)
        if C.tag_print_mask(frame, hsv) is not None:
            tags += 1
    return marks_per, radii, tags, seen


def analyse(args):
    vid, vpath, djson, tdir = args
    out = {"video_id": vid}
    try:
        det = json.load(open(djson, encoding='utf-8'))
    except Exception as exc:
        return {"video_id": vid, "error": "det: %s" % exc}

    dur = float(det.get('duration') or 0.0)
    boxes = det.get('boxes') or []
    mutes = det.get('mutes') or []
    W = float(det.get('width') or 720)
    H = float(det.get('height') or 1280)

    box_area = sum(float(b.get('w', 0)) * float(b.get('h', 0)) for b in boxes)
    box_secs = sum(max(0.0, float(b.get('t1', 0)) - float(b.get('t0', 0))) for b in boxes)
    # mute spans carry s/e, not t0/t1 -- the box keys. Using the box keys here read
    # every mute as zero seconds long.
    mute_secs = sum(max(0.0, float(m.get('e', 0)) - float(m.get('s', 0)))
                    for m in mutes if isinstance(m, dict))
    # a box that never moves is a caption; one that drifts is a thing in the scene,
    # and a fixed blur window will slide off it
    box_drift = 0.0
    if len(boxes) >= 2:
        xs = [float(b.get('x', 0)) for b in boxes]
        ys = [float(b.get('y', 0)) for b in boxes]
        box_drift = (max(xs) - min(xs) + max(ys) - min(ys)) / max(1.0, W)

    cap = cv2.VideoCapture(vpath)
    if not cap.isOpened():
        return {"video_id": vid, "error": "unreadable"}
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    if total <= 1:
        cap.release()
        return {"video_id": vid, "error": "no frames"}
    zones = S.caption_zones(djson)
    templates = _templates(tdir)

    idxs = np.linspace(2, min(total - 2, 2 + 30 * 60), SAMPLES).astype(int)
    marks_per, radii, tags, seen = _scan_frames(cap, idxs, templates, zones)
    if sum(marks_per) == 0 and tags == 0:
        # confirm a clean reading before trusting it
        mid = np.linspace(2, total - 2, SAMPLES * 2 + 1).astype(int)[1::2]
        m2, r2, t2, s2 = _scan_frames(cap, mid, templates, zones)
        marks_per += m2
        radii += r2
        tags += t2
        seen += s2
    cap.release()

    seen = max(1, seen)
    frac_marked = sum(1 for n in marks_per if n) / float(seen)
    max_marks = max(marks_per) if marks_per else 0
    r_max = max(radii) if radii else 0.0
    r_mean = float(np.mean(radii)) if radii else 0.0
    frac_tag = tags / float(seen)

    score = 0.0
    score += 40.0 * frac_marked              # how much of the video needs painting
    score += 3.0 * max_marks                 # how many at once
    score += 1.2 * max(0.0, r_max - 10.0)    # a big mark is a big repair
    score += 25.0 * frac_tag                 # the tag is its own surface
    score += 2.0 * len(boxes)
    score += 12.0 * (box_area / max(1.0, W * H))
    score += 20.0 * min(1.0, box_drift)      # a moving box is not a caption
    score += 0.5 * len(mutes)

    visual = (max_marks > 0) or (frac_tag > 0)
    if not visual and not boxes and not mutes:
        tier, label = 0, "nothing-found"
    elif not visual and not boxes:
        tier, label = 1, "audio-only"
    elif not visual and not mutes:
        tier, label = 2, "text-only"
    elif not visual:
        tier, label = 3, "text+audio"
    elif frac_tag > 0 and max_marks == 0:
        tier, label = 4, "tag"
    else:
        tier, label = 5, "marks"

    out.update({
        "tier": tier, "label": label, "score": round(score, 2),
        "duration": round(dur, 2), "frames": total, "sampled": seen,
        "frac_frames_marked": round(frac_marked, 3),
        "max_marks_in_frame": max_marks,
        "mark_r_max": round(float(r_max), 1), "mark_r_mean": round(r_mean, 1),
        "frac_frames_tag": round(frac_tag, 3),
        "n_boxes": len(boxes), "box_seconds": round(box_secs, 2),
        "box_area_frac": round(box_area / max(1.0, W * H), 4),
        "box_drift": round(box_drift, 3),
        "n_mutes": len(mutes), "mute_seconds": round(mute_secs, 2),
        "has_audio": bool(det.get('has_audio')),
    })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--videos', default=os.path.join(os.path.dirname(HERE), 'videos'))
    ap.add_argument('--det', default=os.path.join(HERE, 'detections'))
    ap.add_argument('--templates', default=os.path.join(HERE, 'templates'))
    ap.add_argument('--out', default=os.path.join(HERE, 'difficulty.json'))
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()

    tasks = []
    for fn in sorted(os.listdir(a.det)):
        if not fn.endswith('.json'):
            continue
        vid = os.path.splitext(fn)[0]
        vp = os.path.join(a.videos, vid + '.mp4')
        if os.path.exists(vp):
            tasks.append((vid, vp, os.path.join(a.det, fn), a.templates))
    if a.limit:
        tasks = tasks[:a.limit]
    print('ranking %d videos on %d workers' % (len(tasks), a.workers), flush=True)

    import multiprocessing as mp
    import time
    t0 = time.time()
    rows = []
    with mp.Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(analyse, tasks, chunksize=4), 1):
            rows.append(r)
            if i % 50 == 0 or i == len(tasks):
                el = time.time() - t0
                print('[%d/%d] %.0fs elapsed, ETA %.0fs'
                      % (i, len(tasks), el, el / i * (len(tasks) - i)), flush=True)

    ok = [r for r in rows if 'error' not in r]
    bad = [r for r in rows if 'error' in r]
    ok.sort(key=lambda r: (r['tier'], r['score']))
    json.dump({"ranked": ok, "errors": bad}, open(a.out, 'w'), indent=1)

    import collections
    cnt = collections.Counter((r['tier'], r['label']) for r in ok)
    print('\nwrote %s  (%d ranked, %d errors)' % (a.out, len(ok), len(bad)))
    for (t, lab), n in sorted(cnt.items()):
        print('  tier %d  %-14s %5d' % (t, lab, n))


if __name__ == '__main__':
    main()
