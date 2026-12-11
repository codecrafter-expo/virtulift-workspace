"""Re-OCR densely, to confirm a video really carries no Halara text.

Detection ran at OCR_FPS 0.5 -- one frame examined every two seconds. That is enough
to FIND a caption that persists, but it is not enough to prove one is absent, and the
easy tiers are exactly the videos being shipped with the picture untouched. A caption
the first pass never sampled would go out legible.

Measured on the probe clip: a wordmark on a garment bag was on screen from frame 148
and the first OCR sample that caught it was frame 175 -- 27 frames, just under a
second, of legible brand on the leading edge alone.

This re-runs the same OCR and the same matching rules at a chosen rate (default 2 fps,
four times the original) with the change-detection gate removed, so every sampled
frame is read. It changes nothing: it reports which videos gained a hit, and those
leave the easy tier.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

ENGINE_DIR = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE_DIR)
import detect as DT     # noqa: E402
import rules as R       # noqa: E402

_CTX = {}


def ctx():
    if 'v' not in _CTX:
        _CTX['v'] = R.build()
    return _CTX['v']


def recheck(args):
    vid, vpath, fps, max_frames = args
    try:
        cap = cv2.VideoCapture(vpath)
        if not cap.isOpened():
            return {"video_id": vid, "error": "unreadable"}
        src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        step = max(1, int(round(src_fps / float(fps))))
        engine = DT.ocr_engine()

        hits, read, idx = [], 0, 0
        while read < max_frames:
            ok = cap.grab()
            if not ok:
                break
            if idx % step == 0:
                ok, frame = cap.retrieve()
                if ok and frame is not None:
                    read += 1
                    H, W = frame.shape[:2]
                    sc = min(1.0, DT.OCR_MAX_W / float(W or 1))
                    small = cv2.resize(frame, (int(W * sc), int(H * sc))) if sc < 1.0 else frame
                    try:
                        res, _ = engine(small)
                    except Exception:
                        res = None
                    for item in (res or []):
                        quad, text = item[0], item[1]
                        found = R.scan(text, ctx())
                        if not found:
                            continue
                        xs = [p[0] / sc for p in quad]
                        ys = [p[1] / sc for p in quad]
                        hits.append({
                            "t": round(idx / src_fps, 2), "frame": idx, "text": text,
                            "x": int(max(0, min(xs))), "y": int(max(0, min(ys))),
                            "w": int(min(W, max(xs)) - max(0, min(xs))),
                            "h": int(min(H, max(ys)) - max(0, min(ys))),
                            "labels": sorted({h['label'] for h in found}),
                        })
            idx += 1
        cap.release()
        return {"video_id": vid, "frames_read": read, "total_frames": total,
                "n_hits": len(hits), "hits": hits[:40]}
    except Exception as exc:
        return {"video_id": vid, "error": str(exc)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', action='append', required=True,
                    help='one or more tier shortlist json files')
    ap.add_argument('--videos', default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'videos'))
    ap.add_argument('--fps', type=float, default=2.0)
    ap.add_argument('--max-frames', type=int, default=240)
    ap.add_argument('--workers', type=int, default=5)
    ap.add_argument('--out', default='ocr_recheck.json')
    a = ap.parse_args()

    ids = []
    for sl in a.shortlist:
        ids += [r['video_id'] for r in json.load(open(sl, encoding='utf-8'))]
    seen, tasks = set(), []
    for v in ids:
        if v in seen:
            continue
        seen.add(v)
        p = os.path.join(a.videos, v + '.mp4')
        if os.path.exists(p):
            tasks.append((v, p, a.fps, a.max_frames))
    print('re-OCR %d videos at %.1f fps on %d workers' % (len(tasks), a.fps, a.workers), flush=True)

    import multiprocessing as mp
    import time
    t0 = time.time()
    rows = []
    with mp.Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(recheck, tasks, chunksize=2), 1):
            rows.append(r)
            if i % 25 == 0 or i == len(tasks):
                el = time.time() - t0
                print('[%d/%d] %.0fs, ETA %.0fs' % (i, len(tasks), el, el / i * (len(tasks) - i)),
                      flush=True)

    gained = [r for r in rows if r.get('n_hits')]
    errs = [r for r in rows if 'error' in r]
    json.dump({"gained": gained, "clean": [r['video_id'] for r in rows if not r.get('n_hits') and 'error' not in r],
               "errors": errs}, open(a.out, 'w'), indent=1)
    print('\n%s' % a.out)
    print('  clean   : %d' % sum(1 for r in rows if not r.get('n_hits') and 'error' not in r))
    print('  GAINED a Halara text hit the first pass missed: %d' % len(gained))
    print('  errors  : %d' % len(errs))
    for r in gained[:15]:
        t = r['hits'][0]
        print('    %s  %d hits, first at t=%.2fs  "%s"' % (r['video_id'], r['n_hits'], t['t'], t['text'][:50]))


if __name__ == '__main__':
    main()
