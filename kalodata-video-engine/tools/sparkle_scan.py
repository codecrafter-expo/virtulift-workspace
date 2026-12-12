"""Find the garment glyph by its SHAPE, not by brightness.

The strict mark gate keys on 'small bright compact blob'. That fires on earrings, phone
flashes, eye catchlights and slipper studs -- 45 of 51 crops were exactly that -- and it
reported only 2 hits on a video where the glyph is visible in every frame I sampled. A
gate that loose in one direction and that tight in the other hides its own population.

So: match the glyph itself. Normalised cross-correlation against a template cut from a
confirmed frame, multi-scale, and only where the surround is dark, smooth fabric -- which
is what separates a printed mark from a highlight on skin, metal or a shoe.
"""
import cv2, numpy as np, os, sys, json, argparse
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = np.load(os.path.join(HERE, 'sparkle_template.npy'))
SCALES = [0.6, 0.8, 1.0, 1.25, 1.6]
NCC_MIN = 0.70
SURROUND_MAX = 110.0   # fabric is dark; skin/metal/shoe is not
CORE_MIN_DELTA = 45.0  # the glyph must stand clear of its own surround


def _prep(t):
    g = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return g


def scan_one(path, step, max_frames, crop_dir):
    vid = os.path.splitext(os.path.basename(path))[0]
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return {'video_id': vid, 'error': 'open'}
    tpls = []
    base = _prep(TPL)
    for s in SCALES:
        h = max(8, int(base.shape[0] * s))
        tt = cv2.resize(base, (h, h))
        tt = (tt - tt.mean()) / (tt.std() + 1e-6)
        tpls.append((s, tt))
    hits, n, read = [], 0, 0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    idx = 0
    while read < max_frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, img = cap.read()
        if not ok:
            break
        read += 1
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        best = None
        for s, tt in tpls:
            th = tt.shape[0]
            if g.shape[0] <= th or g.shape[1] <= th:
                continue
            r = cv2.matchTemplate(g, tt.astype(np.float32), cv2.TM_CCOEFF_NORMED)
            mv, _, _, ml = cv2.minMaxLoc(r)[1], None, None, cv2.minMaxLoc(r)[3]
            if mv >= NCC_MIN:
                cx, cy = ml[0] + th // 2, ml[1] + th // 2
                R = int(th * 1.9)
                y0, y1 = max(0, cy - R), min(g.shape[0], cy + R)
                x0, x1 = max(0, cx - R), min(g.shape[1], cx + R)
                ring = g[y0:y1, x0:x1]
                core = g[max(0, cy - th // 3):cy + th // 3, max(0, cx - th // 3):cx + th // 3]
                if core.size == 0 or ring.size == 0:
                    continue
                surround = float(np.median(ring))
                delta = float(core.max()) - surround
                if surround <= SURROUND_MAX and delta >= CORE_MIN_DELTA:
                    if best is None or mv > best['ncc']:
                        best = {'frame': idx, 'ncc': round(float(mv), 3), 'scale': s,
                                'x': cx, 'y': cy, 'surround': round(surround, 1),
                                'delta': round(delta, 1)}
        if best:
            hits.append(best)
        idx += step
        if total and idx >= total:
            break
    cap.release()
    if hits and crop_dir:
        os.makedirs(crop_dir, exist_ok=True)
        hits.sort(key=lambda h: -h['ncc'])
        cap = cv2.VideoCapture(path)
        tiles = []
        for h in hits[:4]:
            cap.set(cv2.CAP_PROP_POS_FRAMES, h['frame'])
            ok, img = cap.read()
            if not ok:
                continue
            R = 60
            y0, y1 = max(0, h['y'] - R), min(img.shape[0], h['y'] + R)
            x0, x1 = max(0, h['x'] - R), min(img.shape[1], h['x'] + R)
            c = cv2.resize(img[y0:y1, x0:x1], (240, 240), interpolation=cv2.INTER_NEAREST)
            cv2.putText(c, 'f%d %.2f' % (h['frame'], h['ncc']), (4, 18),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
            tiles.append(c)
        cap.release()
        if tiles:
            cv2.imwrite(os.path.join(crop_dir, vid + '.png'), np.hstack(tiles))
    return {'video_id': vid, 'frames_read': read, 'n_hits': len(hits),
            'best': hits[0] if hits else None, 'hits': hits[:40]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--videos', default='../videos')
    ap.add_argument('--shortlist')
    ap.add_argument('--step', type=int, default=15)
    ap.add_argument('--max-frames', type=int, default=80)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--crops', default='sparkle_crops')
    ap.add_argument('--out', default='sparkle_scan.json')
    a = ap.parse_args()
    if a.shortlist:
        sl = json.load(open(a.shortlist))
        ids = [x['video_id'] if isinstance(x, dict) else x for x in sl]
    else:
        ids = [f[:-4] for f in os.listdir(a.videos) if f.endswith('.mp4')]
    paths = [os.path.join(a.videos, i + '.mp4') for i in ids]
    paths = [p for p in paths if os.path.exists(p)]
    print('scanning %d videos, every %d frames, max %d' % (len(paths), a.step, a.max_frames), flush=True)
    out = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(scan_one, p, a.step, a.max_frames, a.crops): p for p in paths}
        for i, f in enumerate(as_completed(futs), 1):
            r = f.result()
            out.append(r)
            if r.get('n_hits'):
                print('  %-22s %2d hit(s) best ncc=%.2f f%d' % (
                    r['video_id'], r['n_hits'], r['best']['ncc'], r['best']['frame']), flush=True)
            if i % 25 == 0:
                print('[%d/%d]' % (i, len(paths)), flush=True)
                json.dump(out, open(a.out + '.partial', 'w'))
    json.dump(out, open(a.out, 'w'), indent=1)
    withhit = [r for r in out if r.get('n_hits')]
    print('\nvideos scanned : %d' % len(out))
    print('with the glyph : %d' % len(withhit))
    print('errors         : %d' % len([r for r in out if r.get('error')]))


if __name__ == '__main__':
    main()
