"""Scan a shortlist densely for the garment mark and the green hang tag.

The ranking sampled 12 frames to set an ORDER; that is not enough to call a video
clean. This samples many more, keeps the strict gate (a mark has to be template-like
AND small AND white AND strongly separated from the cloth), and saves a crop of every
hit so a person can look rather than trust a count.
"""
import argparse
import json
import multiprocessing as mp
import os
import sys
import time

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import logo_clean as C      # noqa: E402
import logo_scan as S       # noqa: E402

STRICT_CLS = 0.85
STRICT_R_MAX = 20.0
STRICT_RING = 90.0
_TPL = {}


def tpl():
    if 'v' not in _TPL:
        _TPL['v'] = S.load_templates(os.path.join(HERE, 'templates'))
    return _TPL['v']


def scan_one(args):
    vid, vpath, det_path, samples = args
    try:
        cap = cv2.VideoCapture(vpath)
        if not cap.isOpened():
            return {"video_id": vid, "error": "unreadable"}
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if total < 4:
            cap.release()
            return {"video_id": vid, "error": "no frames"}
        zones = S.caption_zones(det_path) if os.path.exists(det_path) else []
        want = sorted(set(np.linspace(1, total - 2, samples).astype(int).tolist()))
        marks, tags, crops = [], [], []
        pos, wi = 0, 0
        while wi < len(want):
            if not cap.grab():
                break
            if pos == want[wi]:
                wi += 1
                ok, frame = cap.retrieve()
                if ok and frame is not None:
                    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                    for (cx, cy, w, h) in C.find_blobs(g, hsv, zones):
                        cs, _t = C.classify(g, cx, cy, w, h, tpl())
                        if cs < STRICT_CLS:
                            continue
                        if C.ring_contrast(g, cx, cy, w, h) < STRICT_RING:
                            continue
                        r = C.refine_mark(g, cx, cy, w, h, hsv)[2]
                        if r > STRICT_R_MAX:
                            continue
                        marks.append({"frame": pos, "x": round(cx, 1), "y": round(cy, 1),
                                      "r": round(r, 1), "cls": round(cs, 3)})
                        if len(crops) < 6:
                            x0, y0 = max(0, int(cx) - 48), max(0, int(cy) - 48)
                            crops.append((pos, frame[y0:y0 + 96, x0:x0 + 96].copy(),
                                          int(cx) - x0, int(cy) - y0, r))
                    try:
                        _m, fill = C.tag_print_mask(frame, hsv)
                        if fill and fill > 0:
                            tags.append({"frame": pos, "fill": round(float(fill), 3)})
                    except Exception:
                        pass
            pos += 1
        cap.release()
        if crops:
            tiles = []
            for fnum, img, cx, cy, r in crops:
                if img.size == 0:
                    continue
                t = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
                cv2.circle(t, (cx * 3, cy * 3), max(6, int(r * 3)), (0, 0, 255), 2)
                cv2.putText(t, 'f%d' % fnum, (4, 16), 0, 0.45, (0, 255, 255), 1)
                tiles.append(t)
            if tiles:
                hgt = max(t.shape[0] for t in tiles)
                tiles = [cv2.copyMakeBorder(t, 0, hgt - t.shape[0], 0, 0,
                                            cv2.BORDER_CONSTANT, value=(255, 255, 255))
                         for t in tiles]
                os.makedirs(os.path.join(HERE, 'tier0_crops'), exist_ok=True)
                cv2.imwrite(os.path.join(HERE, 'tier0_crops', vid + '.png'), np.hstack(tiles))
        return {"video_id": vid, "frames_scanned": len(want), "total_frames": total,
                "n_marks": len(marks), "n_tag_frames": len(tags),
                "marks": marks[:25], "tags": tags[:25]}
    except Exception as exc:
        return {"video_id": vid, "error": str(exc)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', default=os.path.join(HERE, 'shortlist_tier0_nothing_found.json'))
    ap.add_argument('--videos', default=os.path.join(os.path.dirname(HERE), 'videos'))
    ap.add_argument('--det', default=os.path.join(HERE, 'detections'))
    ap.add_argument('--samples', type=int, default=40)
    ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--out', default=os.path.join(HERE, 'tier0_visual_scan.json'))
    a = ap.parse_args()

    ids = [r['video_id'] for r in json.load(open(a.shortlist, encoding='utf-8'))]
    tasks = [(v, os.path.join(a.videos, v + '.mp4'),
              os.path.join(a.det, v + '.json'), a.samples)
             for v in ids if os.path.exists(os.path.join(a.videos, v + '.mp4'))]
    print('visual scan: %d videos, %d frames each, %d workers'
          % (len(tasks), a.samples, a.workers), flush=True)

    t0, rows = time.time(), []
    with mp.Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(scan_one, tasks, chunksize=1), 1):
            rows.append(r)
            if i % 20 == 0 or i == len(tasks):
                el = time.time() - t0
                print('[%d/%d] %.0fs, ETA %.0fs' % (i, len(tasks), el, el / i * (len(tasks) - i)),
                      flush=True)

    hit = [r for r in rows if r.get('n_marks') or r.get('n_tag_frames')]
    err = [r for r in rows if 'error' in r]
    json.dump({"hits": hit, "errors": err,
               "clean": [r['video_id'] for r in rows if not r.get('n_marks')
                         and not r.get('n_tag_frames') and 'error' not in r]},
              open(a.out, 'w'), indent=1)
    print('\n%s' % a.out)
    print('  clean (no mark, no tag): %d' % sum(1 for r in rows if not r.get('n_marks')
                                                and not r.get('n_tag_frames') and 'error' not in r))
    print('  with a strict mark hit : %d' % sum(1 for r in rows if r.get('n_marks')))
    print('  with a tag hit         : %d' % sum(1 for r in rows if r.get('n_tag_frames')))
    print('  errors                 : %d' % len(err))
    for r in sorted(hit, key=lambda x: -(x.get('n_marks') or 0))[:15]:
        print('    %s  marks %d  tagframes %d' % (r['video_id'], r.get('n_marks') or 0,
                                                  r.get('n_tag_frames') or 0))


if __name__ == '__main__':
    main()
