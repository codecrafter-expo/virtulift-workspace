"""Find the Halara garment glyph by persistence, not by appearance in one frame.

Appearance alone cannot do it. Matching the glyph's shape with multi-scale NCC scored
0.845 on the lowest eye-confirmed positive and 0.906 on the highest eye-confirmed
negative -- no threshold splits them, because a fingernail, a phone camera lens, a bag
snap and an eye catchlight are all small bright blobs on a dark surround, same as the
glyph.

What the glyph has and they do not is a HISTORY. It is printed on the fabric, so it
persists for dozens of consecutive frames and drifts smoothly as the garment moves. A
specular highlight flickers and dies; a fingernail crosses the frame fast and leaves;
a lens flare jumps. So: gather cheap candidates per frame, link them into tracks, and
score the TRACK -- length, smoothness of motion, and consistency of appearance.

Candidates come from a morphological top-hat (small bright structures), which is far
cheaper than full-frame template matching, so this can afford to look at many frames.
"""
import cv2, numpy as np, os, sys, json, argparse, math
from concurrent.futures import ProcessPoolExecutor, as_completed
from _fabric_feat import fabric_frac

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = np.load(os.path.join(HERE, 'sparkle_template.npy'))
TG = cv2.cvtColor(TPL, cv2.COLOR_BGR2GRAY).astype(np.float32)

PATCH = 40            # analysis window around a candidate
TOPHAT_K = 13
MIN_PEAK = 28.0       # top-hat response: the blob must stand off its surround
LINK_DIST = 55.0      # px a real mark can drift between sampled frames
MAX_GAP = 3           # sampled frames a track may vanish for (occlusion, blur)
MIN_TRACK = 6         # a print persists; a flare does not


def _ncc(patch_gray, scales=(0.55, 0.75, 1.0, 1.3, 1.7)):
    best = 0.0
    ph, pw = patch_gray.shape
    for s in scales:
        k = int(TG.shape[0] * s)
        if k < 7 or k >= min(ph, pw):
            continue
        t = cv2.resize(TG, (k, k))
        r = cv2.matchTemplate(patch_gray, t, cv2.TM_CCOEFF_NORMED)
        v = float(r.max())
        if v > best:
            best = v
    return best


_ANG = np.arange(0, 360, 6, dtype=np.float32)
_RAD = np.arange(1.0, 10.0, 1.0, dtype=np.float32)
_COS = np.cos(np.radians(_ANG))[:, None] * _RAD[None, :]
_SIN = np.sin(np.radians(_ANG))[:, None] * _RAD[None, :]


def _lobes(blob):
    """How many angular arms the bright core has. The glyph is four-pointed; a lens,
    a snap and a nail are round or oblong, which reads as 1-2.

    Vectorised: the angle x radius sample grid is precomputed once at import, so this
    is a couple of array ops per candidate instead of 1200 interpreted iterations.
    At 24 candidates x 200 frames x 1265 videos that difference is the whole runtime.
    """
    h, w = blob.shape
    cy, cx = h / 2.0, w / 2.0
    thr = blob.mean() + 1.2 * blob.std()
    ys = np.clip((cy + _SIN).astype(np.int32), 0, h - 1)
    xs = np.clip((cx + _COS).astype(np.int32), 0, w - 1)
    on = blob[ys, xs] >= thr                      # (n_ang, n_rad)
    rad = np.where(on, _RAD[None, :], 0.0).max(axis=1)
    if rad.max() <= 0:
        return 0, 0.0
    p = rad / rad.max()
    hi = p >= 0.65
    runs = int(np.sum(hi & ~np.roll(hi, 1)))
    return runs, float(p.std())


FABRIC_MIN = 0.35     # the mark lives mid-garment; clutter does not
MAX_EVAL = 220        # peaks that get the expensive shape test
MAX_CAND = 24         # kept per frame, ranked by SHAPE not brightness


def candidates(img):
    """Bright specks that look like the glyph, ranked by how much they look like it.

    Ranking by brightness was the bug that made this useless. A busy frame holds ~1300
    peaks above the top-hat floor; the glyph came 265th in one confirmed case, so a
    top-24-by-brightness cut discarded it before a single discriminative feature ran.
    Every feature then said 'perfect' -- on a candidate list it was no longer in.

    So: cheap vectorised filters over ALL peaks first (the glyph sits on dark, neutral
    fabric; skin, pale shoes and bright walls cannot), then the shape test on what
    survives, then rank by shape.
    """
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TOPHAT_K, TOPHAT_K))
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k)
    thb = cv2.GaussianBlur(th, (0, 0), 1.0)
    mx = cv2.dilate(thb, np.ones((9, 9), np.uint8))
    peaks = np.argwhere((thb == mx) & (thb >= MIN_PEAK))
    if len(peaks) == 0:
        return []

    # local surround and saturation for the whole frame at once
    surr = cv2.blur(g, (41, 41))
    satb = cv2.blur(hsv[:, :, 1], (11, 11))
    py, px = peaks[:, 0], peaks[:, 1]
    keep = (surr[py, px] <= 120) & (satb[py, px] <= 90)
    peaks = peaks[keep]
    if len(peaks) == 0:
        return []
    vals = thb[peaks[:, 0], peaks[:, 1]]
    order = np.argsort(-vals)[:MAX_EVAL]

    H, W = g.shape
    gf = g.astype(np.float32)
    out = []
    for i in order:
        y, x = int(peaks[i][0]), int(peaks[i][1])
        R = PATCH // 2
        y0, y1 = max(0, y - R), min(H, y + R)
        x0, x1 = max(0, x - R), min(W, x + R)
        if (y1 - y0) < 20 or (x1 - x0) < 20:
            continue
        patch = gf[y0:y1, x0:x1]
        ncc = _ncc(patch)
        if ncc < 0.40:
            continue
        # where it sits beats what it looks like. Measured on the eye-confirmed sets:
        # positives 0.449-0.719, negatives 0.045-0.255. Nothing in the appearance
        # features came close to that gap.
        frac, satstd = fabric_frac(img, x, y)
        if frac < FABRIC_MIN:
            continue
        core = gf[max(0, y - 9):y + 9, max(0, x - 9):x + 9]
        lob, pstd = _lobes(core) if core.size else (0, 0.0)
        out.append({'x': x, 'y': y, 'ncc': round(ncc, 3), 'lobes': lob,
                    'fabric': round(frac, 3),
                    'surround': round(float(surr[y, x]), 1),
                    'tex': round(float(cv2.Laplacian(patch, cv2.CV_32F).var()), 1),
                    'sat': round(float(satb[y, x]), 1), 'peak': float(thb[y, x])})
    out.sort(key=lambda c: -(c['ncc'] + (0.05 if c['lobes'] >= 3 else 0.0)))
    return out[:MAX_CAND]


def link(frames):
    """frames: list of (frame_index, [cand,...]) -> tracks

    The gap is counted in SAMPLES, not in raw frame numbers. Counting it in frame
    numbers broke this silently: at --step 4 every consecutive sample is 4 frames
    apart, which already exceeded MAX_GAP=3, so no candidate ever linked to an
    existing track. Every track came out length 1, every track fell under MIN_TRACK,
    and the detector reported zero on videos whose glyph it had found perfectly --
    top-hat peak 152, ncc 1.000, four lobes. A clean miss that looked like absence.
    """
    tracks = []
    for si, (fi, cands) in enumerate(frames):
        for c in cands:
            best, bd = None, 1e9
            for t in tracks:
                if t['last_si'] == si or (si - t['last_si']) > MAX_GAP:
                    continue
                d = math.hypot(c['x'] - t['pts'][-1]['x'], c['y'] - t['pts'][-1]['y'])
                if d < LINK_DIST and d < bd:
                    best, bd = t, d
            if best is None:
                tracks.append({'pts': [dict(c, fi=fi)], 'last_si': si})
            else:
                best['pts'].append(dict(c, fi=fi))
                best['last_si'] = si
    return tracks


def score_track(t):
    pts = t['pts']
    n = len(pts)
    if n < MIN_TRACK:
        return None
    ncc = float(np.median([p['ncc'] for p in pts]))
    fab = float(np.median([p.get('fabric', 0.0) for p in pts]))
    lob = float(np.median([p['lobes'] for p in pts]))
    # smooth motion: step-to-step displacement should be small and not erratic
    d = [math.hypot(pts[i]['x'] - pts[i - 1]['x'], pts[i]['y'] - pts[i - 1]['y'])
         for i in range(1, n)]
    md = float(np.median(d)) if d else 0.0
    jit = float(np.std(d)) if d else 0.0
    smooth = 1.0 / (1.0 + jit / 12.0)
    persist = min(1.0, n / 18.0)
    score = ncc * (0.45 + 0.35 * persist + 0.20 * smooth)
    if lob >= 3:
        score += 0.06
    return {'n': n, 'ncc': round(ncc, 3), 'fabric': round(fab, 3), 'lobes': lob, 'med_step': round(md, 1),
            'jitter': round(jit, 1), 'score': round(score, 3),
            'f0': pts[0]['fi'], 'f1': pts[-1]['fi'],
            'x': pts[len(pts) // 2]['x'], 'y': pts[len(pts) // 2]['y']}


def scan_one(path, step, max_frames, crop_dir):
    vid = os.path.splitext(os.path.basename(path))[0]
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return {'video_id': vid, 'error': 'open'}
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    frames, idx, read = [], 0, 0
    while read < max_frames and (not total or idx < total):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, img = cap.read()
        if not ok:
            break
        frames.append((idx, candidates(img)))
        read += 1
        idx += step
    cap.release()
    tr = [score_track(t) for t in link(frames)]
    tr = [t for t in tr if t]
    tr.sort(key=lambda t: -t['score'])
    best = tr[0] if tr else None
    if best and crop_dir:
        os.makedirs(crop_dir, exist_ok=True)
        cap = cv2.VideoCapture(path)
        tiles = []
        for t in tr[:1]:
            for ff in [t['f0'], (t['f0'] + t['f1']) // 2, t['f1']]:
                cap.set(cv2.CAP_PROP_POS_FRAMES, ff)
                ok, img = cap.read()
                if not ok:
                    continue
                R = 55
                y0, y1 = max(0, t['y'] - R), min(img.shape[0], t['y'] + R)
                x0, x1 = max(0, t['x'] - R), min(img.shape[1], t['x'] + R)
                c = cv2.resize(img[y0:y1, x0:x1], (200, 200), interpolation=cv2.INTER_NEAREST)
                cv2.putText(c, 'f%d' % ff, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                            (0, 255, 255), 1, cv2.LINE_AA)
                tiles.append(c)
        cap.release()
        if tiles:
            cv2.imwrite(os.path.join(crop_dir, vid + '.png'), np.hstack(tiles))
    return {'video_id': vid, 'frames_read': read, 'n_tracks': len(tr),
            'best': best, 'tracks': tr[:6]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--videos', default='../videos')
    ap.add_argument('--shortlist')
    ap.add_argument('--step', type=int, default=4)
    ap.add_argument('--max-frames', type=int, default=200)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--crops', default='glyph_crops')
    ap.add_argument('--out', default='glyph_track.json')
    a = ap.parse_args()
    if a.shortlist:
        sl = json.load(open(a.shortlist))
        ids = [x['video_id'] if isinstance(x, dict) else x for x in sl]
    else:
        ids = [f[:-4] for f in os.listdir(a.videos) if f.endswith('.mp4')]
    paths = [os.path.join(a.videos, i + '.mp4') for i in ids]
    paths = [p for p in paths if os.path.exists(p)]
    print('tracking %d videos, every %d frames, up to %d samples'
          % (len(paths), a.step, a.max_frames), flush=True)
    out = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(scan_one, p, a.step, a.max_frames, a.crops): p for p in paths}
        for i, f in enumerate(as_completed(futs), 1):
            r = f.result()
            out.append(r)
            b = r.get('best')
            if b:
                print('  %-22s score=%.3f n=%-3d ncc=%.2f lobes=%.0f jit=%.1f f%d-%d'
                      % (r['video_id'], b['score'], b['n'], b['ncc'], b['lobes'],
                         b['jitter'], b['f0'], b['f1']), flush=True)
            if i % 25 == 0:
                print('[%d/%d]' % (i, len(paths)), flush=True)
                json.dump(out, open(a.out + '.partial', 'w'))
    json.dump(out, open(a.out, 'w'), indent=1)
    print('\nscanned: %d   with a track: %d   errors: %d'
          % (len(out), len([r for r in out if r.get('best')]),
             len([r for r in out if r.get('error')])))


if __name__ == '__main__':
    main()
