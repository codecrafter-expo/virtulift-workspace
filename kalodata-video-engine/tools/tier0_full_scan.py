"""One dense pass per video answering every surface at once: text, garment mark, hang tag.

Two separate scans decoded the same 271 videos twice and still left a hole. The text pass
matched OCR output exactly, so a caption rendered "HALARASULTRASCULPT" or "Jalara" read as
no text at all -- measured at 11% of brand fragments on videos whose captions are known to
carry the name. It also threw away every fragment that did not match, so closing the hole
meant decoding everything again.

So: decode once, OCR at 2 fps, match with scan + scan_ocr, and KEEP ALL TEXT. A better
matcher can then be run over the stored fragments in seconds instead of hours. The mark and
tag detectors run on the same frames, which makes the picture pass denser than the 40-sample
scan it replaces and costs nothing extra in decoding.

The strict mark gate is unchanged, and still earns no trust by itself: on this corpus it
fires on earrings, phone flashes and toenails. Every hit saves a crop to be looked at.
"""
import argparse, json, os, sys, time
import multiprocessing as mp

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = r'C:\Users\keita\OneDrive\Desktop\.claude\worktrees\elated-ptolemy-8e22a8\kalodata-video-engine\tools'
sys.path.insert(0, ENGINE_DIR)
import detect as DT         # noqa: E402
import rules as R           # noqa: E402
import logo_clean as C      # noqa: E402
import logo_scan as S       # noqa: E402

STRICT_CLS = 0.85
STRICT_R_MAX = 20.0
STRICT_RING = 90.0
_TPL, _CTX = {}, {}


def tpl():
    if 'v' not in _TPL:
        _TPL['v'] = S.load_templates(os.path.join(HERE, 'templates'))
    return _TPL['v']


def ctx():
    if 'v' not in _CTX:
        _CTX['v'] = R.build()
    return _CTX['v']


def scan_one(args):
    vid, vpath, det_path, fps, max_frames = args
    try:
        cap = cv2.VideoCapture(vpath)
        if not cap.isOpened():
            return {'video_id': vid, 'error': 'unreadable'}
        src_fps = cap.get(cv2.CAP_PROP_FRAME_COUNT) and (cap.get(cv2.CAP_PROP_FPS) or 30.0)
        src_fps = src_fps or 30.0
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        step = max(1, int(round(src_fps / float(fps))))
        zones = S.caption_zones(det_path) if os.path.exists(det_path) else []
        engine = DT.ocr_engine()

        text_hits, all_text = [], {}
        marks, tags, crops = [], [], []
        read = idx = 0
        while read < max_frames:
            if not cap.grab():
                break
            if idx % step == 0:
                ok, frame = cap.retrieve()
                if ok and frame is not None:
                    read += 1
                    t = idx / src_fps
                    H, W = frame.shape[:2]

                    sc = min(1.0, DT.OCR_MAX_W / float(W or 1))
                    small = cv2.resize(frame, (int(W*sc), int(H*sc))) if sc < 1.0 else frame
                    try:
                        res, _ = engine(small)
                    except Exception:
                        res = None
                    for item in (res or []):
                        quad, txt = item[0], item[1]
                        key = (txt or '').strip()
                        if key:
                            all_text[key] = all_text.get(key, 0) + 1
                        found = R.scan(txt, ctx()) + R.scan_ocr(txt, ctx())
                        if not found:
                            continue
                        xs = [p[0]/sc for p in quad]
                        ys = [p[1]/sc for p in quad]
                        text_hits.append({
                            't': round(t, 2), 'frame': idx, 'text': txt,
                            'x': int(max(0, min(xs))), 'y': int(max(0, min(ys))),
                            'w': int(min(W, max(xs)) - max(0, min(xs))),
                            'h': int(min(H, max(ys)) - max(0, min(ys))),
                            'kinds': sorted({h['kind'] for h in found}),
                            'labels': sorted({h['label'] for h in found}),
                        })

                    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                    for (cx, cy, w, h) in C.find_blobs(g, hsv, zones):
                        cs, _t2 = C.classify(g, cx, cy, w, h, tpl())
                        if cs < STRICT_CLS:
                            continue
                        if C.ring_contrast(g, cx, cy, w, h) < STRICT_RING:
                            continue
                        r = C.refine_mark(g, cx, cy, w, h, hsv)[2]
                        if r > STRICT_R_MAX:
                            continue
                        marks.append({'frame': idx, 'x': round(cx, 1), 'y': round(cy, 1),
                                      'r': round(r, 1), 'cls': round(cs, 3)})
                        if len(crops) < 6:
                            x0, y0 = max(0, int(cx)-48), max(0, int(cy)-48)
                            crops.append((idx, frame[y0:y0+96, x0:x0+96].copy(),
                                          int(cx)-x0, int(cy)-y0, r))
                    try:
                        _m, fill = C.tag_print_mask(frame, hsv)
                        if fill and fill > 0:
                            tags.append({'frame': idx, 'fill': round(float(fill), 3)})
                    except Exception:
                        pass
            idx += 1
        cap.release()

        if crops:
            tiles = []
            for fnum, img, cx, cy, r in crops:
                if img.size == 0:
                    continue
                t2 = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
                cv2.circle(t2, (cx*3, cy*3), max(6, int(r*3)), (0, 0, 255), 2)
                cv2.putText(t2, 'f%d' % fnum, (4, 16), 0, 0.45, (0, 255, 255), 1)
                tiles.append(t2)
            if tiles:
                hgt = max(t2.shape[0] for t2 in tiles)
                tiles = [cv2.copyMakeBorder(t2, 0, hgt - t2.shape[0], 0, 0,
                                            cv2.BORDER_CONSTANT, value=(255, 255, 255))
                         for t2 in tiles]
                os.makedirs(os.path.join(HERE, 'full_crops'), exist_ok=True)
                cv2.imwrite(os.path.join(HERE, 'full_crops', vid + '.png'), np.hstack(tiles))

        return {'video_id': vid, 'frames_read': read, 'total_frames': total,
                'n_text_hits': len(text_hits), 'n_marks': len(marks),
                'n_tag_frames': len(tags),
                'text_hits': text_hits[:60], 'marks': marks[:25], 'tags': tags[:25],
                'all_text': sorted(all_text.items(), key=lambda kv: -kv[1])[:120]}
    except Exception as exc:
        return {'video_id': vid, 'error': '%s: %s' % (type(exc).__name__, exc)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shortlist', action='append', required=True)
    ap.add_argument('--videos', default=os.path.join(os.path.dirname(HERE), 'videos'))
    ap.add_argument('--det', default=os.path.join(HERE, 'detections'))
    ap.add_argument('--fps', type=float, default=2.0)
    ap.add_argument('--max-frames', type=int, default=240)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--out', default=os.path.join(HERE, 'tier0_full_scan.json'))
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
            tasks.append((v, p, os.path.join(a.det, v + '.json'), a.fps, a.max_frames))
    print('full scan: %d videos at %.1f fps, %d workers' % (len(tasks), a.fps, a.workers),
          flush=True)

    t0, rows = time.time(), []
    # write as we go: the scan this replaces saved nothing until the end, so stopping it
    # threw away every video it had already done.
    part = a.out + '.partial'
    with mp.Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(scan_one, tasks, chunksize=1), 1):
            rows.append(r)
            if i % 10 == 0 or i == len(tasks):
                el = time.time() - t0
                json.dump(rows, open(part, 'w', encoding='utf-8'))
                print('[%d/%d] %.0fs, ETA %.0fs' % (i, len(tasks), el, el/i*(len(tasks)-i)),
                      flush=True)

    json.dump(rows, open(a.out, 'w', encoding='utf-8'), indent=1)
    if os.path.exists(part):
        os.remove(part)
    txt = [r for r in rows if r.get('n_text_hits')]
    mk = [r for r in rows if r.get('n_marks')]
    tg = [r for r in rows if r.get('n_tag_frames')]
    er = [r for r in rows if 'error' in r]
    print('\n%s' % a.out)
    print('  videos              : %d' % len(rows))
    print('  with brand TEXT     : %d' % len(txt))
    print('  with a strict MARK  : %d  (look at full_crops/ before believing any)' % len(mk))
    print('  with a TAG hit      : %d' % len(tg))
    print('  errors              : %d' % len(er))
    for r in txt[:25]:
        h = r['text_hits'][0]
        print('    %s  %d hit(s)  t=%.2f  %-18s %r'
              % (r['video_id'], r['n_text_hits'], h['t'], ','.join(h['kinds']), h['text'][:44]))


if __name__ == '__main__':
    main()
