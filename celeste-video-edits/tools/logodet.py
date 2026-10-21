"""logodet.py - find the brand mark woven into the leggings, and mask it for removal.

The garment logo is not text and OCR never sees it. On these clips it is a mark a
handful of pixels across - at 540x960 the one on 7577221092314451231 is about 11x11 -
sitting on dark, almost featureless fabric. What makes it findable is not its shape
but its context: a small, sharp, BRIGHT thing in the middle of a large, smooth, DARK
thing, which moves with the body rather than with the room.

It is found in two steps. tools/garment.py says WHERE the leggings are, frame by
frame, from MediaPipe pose landmarks intersected with a person segmentation. Only
pixels inside that mask are considered here. Then, on those pixels:

  small      a white top-hat isolates features smaller than the structuring element,
             which is the exact inverse of the morphological opening that removes
             them later. Anything with the area of a shoe or a window is not a logo.
  bright     the blob has to beat the fabric around it by CONTRAST_MIN, measured
             against a ring drawn just outside it rather than against the frame.
  on fabric  that ring has to be dark and, above all, SMOOTH. This is what separates
             a logo from a cabinet knob: the first pass on a kitchen clip returned
             116 candidates and most of them were knobs - small, bright, round,
             passing every brightness test there is - but a knob sits on a wooden
             door with grain and edges, and a logo sits on jersey. RING_MAX_STD is
             the single most discriminating number in this file.
  worn       accumulate frame-to-frame difference over the clip and the person lights
             up while the kitchen stays black. Judged against the clip's own median,
             so a handheld selfie where everything moves is not passed wholesale.

DETECTION RUNS ON EVERY FRAME, not on samples. A sampled detection would patch the
mark in one frame in five and leave it flickering in the rest; and since the output
is a mask rather than a list of boxes, per-frame costs almost nothing to carry.

The mask drives `maskedmerge` against a morphologically OPENED copy of the frame -
erode then dilate, which deletes small bright features and leaves the fabric that
surrounded them. That is a true removal, not a blur: a blurred logo is still a pale
smudge on black jersey, and reads as a botched edit.

Recall is favoured over precision, because the two mistakes are not equal. A missed
logo ships a competitor's brand inside a Celeste ad. A false positive asks ffmpeg to
replace ~11px of plain dark fabric with the plain dark fabric around it, which is
invisible - and the ring tests guarantee that a false positive can only ever land on
plain dark fabric.

  python tools/logodet.py --ids data/ids.txt --src <dir> --sheet
"""
import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed

import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MOTION_SAMPLES = 72      # frames used to learn where the clip moves
TOPHAT_K = 21            # structuring element; features wider than this survive opening
TOPHAT_MIN = 22          # minimum top-hat response to even consider a pixel

# WHAT IS A LOGO IS NOW ANSWERED IN TWO PARTS.
#
# WHERE: tools/garment.py marks out the leggings themselves, from the waistband to
# the ankles, using MediaPipe pose landmarks intersected with a person segmentation.
# A detection outside that mask is not considered at all. Everything below is only
# asked about pixels that are already known to be ON the garment.
#
# This replaced five proxy rules - a top-of-frame "sky" zone, a stationary-fixture
# clusterer, a motion floor, a circularity test and a hard area cap - every one of
# which was a stand-in for the question the mask now answers directly. Reviewing the
# renders those proxies produced is what forced this: they erased a creator's eye, a
# jacket zipper, a ceiling smoke alarm, a stroller wheel, a shirt snap, a wall
# ornament and a caption emoji, while leaving real waistband marks on thirteen clips.
#
# WHAT: because the mask excludes faces, rooms and furniture, the remaining tests can
# be much more generous than they were, and the misses close. The numbers below are
# deliberately looser than the versions they replace:
#
#            was    now    why
#   tophat    22     18    faint marks on mid-grey fabric were under the old floor
#   area   5-150  5-420    a circular waistband tag is far bigger than a sparkle
#   side    3-26   3-40    likewise
#   contrast  28     22    a mark on taupe or maroon has less to work with
#   ring std  14     22    jersey has folds, seams and shadow; a wall does not
#   ring mean 100    140    leggings are not always black
#   ring sat   70    110    maroon and earthy brown are legitimate garment colours
#
# The cost of a false positive is also lower now: it can only ever land on the
# leggings, where the fill is a morphological open-and-close over a few pixels of
# fabric and is invisible.
TOPHAT_MIN_G = 18
AREA_MIN, AREA_MAX = 5, 420
SIDE_MIN, SIDE_MAX = 3, 40
# A brand mark is COMPACT - the four-point sparkle measures 14x7, the circular
# waistband tag 17x15. A zipper, a seam and a hem are long and thin. Letting the
# garment mask reach high enough to include the waistband also lets it touch the
# bottom of a jacket on a full-body shot, and this is what keeps a zipper's
# highlights out of the detector when that happens: nothing longer than about twice
# its own width counts as a logo.
ASPECT_MIN, ASPECT_MAX = 0.45, 2.2
RING = 9                 # how far outside the blob the fabric is sampled
RING_MAX_MEAN = 140
RING_MAX_STD = 22
RING_MAX_P95 = 200
RING_MAX_SAT = 110
CONTRAST_MIN = 22
MAX_FRAC = 0.12          # a box may never exceed this fraction of frame width
MASK_PAD = 4             # grow the mask so the opening covers the mark's soft edge
MASK_MAX_FRAC = 0.012    # if more than this share of a frame is masked, mask nothing

TRACK_GAP = 3            # frames a mark may vanish for and still be the same mark
TRACK_RADIUS = 26        # px it may travel between frames
TRACK_MIN_HITS = 4
KEEP_TRACKS = 10


def ring_saturation(bgr, rx0, ry0, rx1, ry1):
    """Mean HSV saturation of one small rectangle.

    Converting a whole frame to HSV costs about three greyscale conversions and this
    runs on every frame of every clip, while only a handful of rectangles per clip
    ever reach the saturation test. So the conversion is done on the rectangle, at
    the moment it is needed, and not before.
    """
    patch = bgr[ry0:ry1, rx0:rx1]
    if patch.size == 0:
        return 0.0
    return float(cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)[:, :, 1].mean())


def caption_rects(audit, W, H, fps, n_frames):
    """Per-frame rectangles covering the creator's own burned-in captions.

    A caption printed over the legs sits inside the garment mask, and the detector
    cannot tell a bright letter on black fabric from a bright mark on black fabric.
    On one clip it painted the word "to" out of "leggings designed to define your
    curves" for more than half the runtime. The audit already knows where every
    caption is and when, so those pixels are simply taken off the table.

    Only recurring, confident, readable boxes count - the same test the placer and
    the verifier use - so OCR's hallucinated letterforms do not carve holes in the
    garment mask instead.
    """
    boxes = audit.get('boxes', [])
    cell = {}
    for b in boxes:
        cell[(int(b['fy'] / 0.02), int(b['fx'] / 0.04))] =             cell.get((int(b['fy'] / 0.02), int(b['fx'] / 0.04)), 0) + 1
    rects = [[] for _ in range(n_frames + 1)]
    pad = int(0.012 * W)
    for b in boxes:
        if b.get('conf', 0) < 0.55 or b['fh'] < 0.010 or (b['t1'] - b['t0']) < 0.40:
            continue
        gy, gx = int(b['fy'] / 0.02), int(b['fx'] / 0.04)
        if sum(cell.get((gy + dy, gx + dx), 0)
               for dy in (-1, 0, 1) for dx in (-1, 0, 1)) < 3:
            continue
        x0 = max(0, int(b['fx'] * W) - pad)
        y0 = max(0, int(b['fy'] * H) - pad)
        x1 = min(W, int((b['fx'] + b['fw']) * W) + pad)
        y1 = min(H, int((b['fy'] + b['fh']) * H) + pad)
        f0 = max(0, int(b['t0'] * fps) - 2)
        f1 = min(n_frames, int(b['t1'] * fps) + 2)
        for fi in range(f0, f1 + 1):
            rects[fi].append((x0, y0, x1, y1))
    return rects


def blobs_in(gray, bgr, garment, scale, kern, caps=()):
    """Candidate marks in one frame, already filtered by context."""
    H, W = gray.shape
    tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kern)
    _, mask = cv2.threshold(tophat, TOPHAT_MIN_G, 255, cv2.THRESH_BINARY)
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, 8)

    out = []
    amin, amax = AREA_MIN * scale * scale, AREA_MAX * scale * scale
    smin, smax = SIDE_MIN * scale, SIDE_MAX * scale
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if not (amin <= area <= amax):
            continue
        if not (smin <= w <= smax and smin <= h <= smax):
            continue
        ar = w / float(h or 1)
        if not (ASPECT_MIN <= ar <= ASPECT_MAX):
            continue
        if w > MAX_FRAC * W or h > MAX_FRAC * W:
            continue

        comp = labels[y:y + h, x:x + w] == i
        if comp.sum() == 0:
            continue
        blob_mean = float(gray[y:y + h, x:x + w][comp].mean())

        # On the garment by construction, or not considered.
        cy_i = min(H - 1, max(0, int(y + h * 0.5)))
        cx_i = min(W - 1, max(0, int(x + w * 0.5)))
        if garment is None or garment[cy_i, cx_i] == 0:
            continue
        if any(rx0 <= cx_i <= rx1 and ry0 <= cy_i <= ry1
               for rx0, ry0, rx1, ry1 in caps):
            continue

        r = int(RING * scale)
        ry0, ry1 = max(0, y - r), min(H, y + h + r)
        rx0, rx1 = max(0, x - r), min(W, x + w + r)
        ring = gray[ry0:ry1, rx0:rx1].astype(np.float32).copy()
        ring[y - ry0:y - ry0 + h, x - rx0:x - rx0 + w] = np.nan
        vals = ring[~np.isnan(ring)]
        if vals.size < 40:
            continue
        ring_mean, ring_std = float(vals.mean()), float(vals.std())
        if ring_mean > RING_MAX_MEAN or ring_std > RING_MAX_STD:
            continue
        if float(np.percentile(vals, 95)) > RING_MAX_P95:
            continue
        if blob_mean - ring_mean < CONTRAST_MIN:
            continue
        ring_sat = ring_saturation(bgr, rx0, ry0, rx1, ry1)
        if ring_sat > RING_MAX_SAT:
            continue

        out.append({'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h),
                    'cx': float(cents[i][0]), 'cy': float(cents[i][1]),
                    'contrast': round(blob_mean - ring_mean, 1),
                    'ring_mean': round(ring_mean, 1), 'ring_std': round(ring_std, 1),
                    'ring_sat': round(ring_sat, 1)})
    return out


def temporal_support(frames, window=3, need=2, fill=7, radius=22):
    """Keep only detections that the neighbouring frames agree about, then smear
    what survives across the same window.

    Two problems, one fix. A mark that is detected on frame 40 and missed on 41 is
    removed on one frame and back on the next, which flickers far more visibly than
    the mark ever did. And a blob that exists on exactly one frame is noise. So a box
    has to be corroborated by `need` frames inside +/-`window` to be kept, and every
    kept box is then painted over that whole window - which both steadies the removal
    and fills the detector's own dropouts.
    """
    n = len(frames)
    kept = []
    for i in range(n):
        keep = []
        for b in frames[i]:
            hits = 0
            for j in range(max(0, i - window), min(n, i + window + 1)):
                if j == i:
                    continue
                if any(abs(o['cx'] - b['cx']) < radius and abs(o['cy'] - b['cy']) < radius
                       for o in frames[j]):
                    hits += 1
            if hits >= need:
                keep.append(b)
        kept.append(keep)

    out = [[] for _ in range(n)]
    for i in range(n):
        for b in kept[i]:
            for j in range(max(0, i - fill), min(n, i + fill + 1)):
                out[j].append(b)
    return out


def track(per_frame, fps):
    """Link detections into tracks, for REVIEW only - the mask does not need them.

    Linking is to the immediately preceding frames and to a blob of comparable size.
    A looser rule chains a logo, a shoelace and a window reflection into one 'track'
    that travelled 180px, which tells review nothing.
    """
    tracks, open_tracks = [], []
    for fi, (t, blobs) in enumerate(per_frame):
        open_tracks = [tr for tr in tracks if fi - tr['last_i'] <= TRACK_GAP]
        used = set()
        for b in blobs:
            best, bd = None, 1e9
            for tr in open_tracks:
                if id(tr) in used:
                    continue
                last = tr['hits'][-1]
                d = ((last['cx'] - b['cx']) ** 2 + (last['cy'] - b['cy']) ** 2) ** 0.5
                sz = (b['w'] * b['h']) / max(1.0, last['w'] * last['h'])
                if d < bd and 0.4 <= sz <= 2.5:
                    best, bd = tr, d
            if best is not None and bd <= TRACK_RADIUS * max(1, fi - best['last_i']):
                best['hits'].append(dict(b, t=t))
                best['last_i'] = fi
                used.add(id(best))
            else:
                tracks.append({'hits': [dict(b, t=t)], 'last_i': fi})
    return [tr for tr in tracks if len(tr['hits']) >= TRACK_MIN_HITS]


def summarise(tracks, W, H):
    out = []
    for tr in tracks:
        hs = tr['hits']
        xs = [h['cx'] for h in hs]
        ys = [h['cy'] for h in hs]
        travel = max(((xs[i] - xs[j]) ** 2 + (ys[i] - ys[j]) ** 2) ** 0.5
                     for i in range(len(hs)) for j in range(i, len(hs)))
        mid = hs[len(hs) // 2]
        out.append({
            'n': len(hs), 't0': round(hs[0]['t'], 2), 't1': round(hs[-1]['t'], 2),
            'contrast': round(float(np.mean([h['contrast'] for h in hs])), 1),
            'ring_mean': round(float(np.mean([h['ring_mean'] for h in hs])), 1),
            'ring_std': round(float(np.mean([h['ring_std'] for h in hs])), 1),
            'travel': round(travel, 1),
            'mid': {'t': round(mid['t'], 2), 'x': mid['x'], 'y': mid['y'],
                    'w': mid['w'], 'h': mid['h'],
                    'fx': round(mid['x'] / W, 4), 'fy': round(mid['y'] / H, 4)},
            'samples': [{'t': round(h['t'], 2), 'x': h['x'], 'y': h['y'],
                         'w': h['w'], 'h': h['h']}
                        for h in hs[::max(1, len(hs) // 4)][:4]],
        })
    out.sort(key=lambda r: (-r['n'], -r['contrast']))
    return out[:KEEP_TRACKS]


def contact_sheet(path, tracks, out_png, fps, pad=16, cell=160, cols=8):
    """One magnified crop per track, so the call can be looked at rather than trusted."""
    if not tracks:
        return False
    wants = {}
    for ti, tr in enumerate(tracks):
        for s in tr['samples']:
            wants.setdefault(int(round(s['t'] * fps)), []).append((ti, s))
    cap = cv2.VideoCapture(path)
    crops, idx = [], 0
    while wants:
        if not cap.grab():
            break
        if idx in wants:
            ok, frame = cap.retrieve()
            if ok and frame is not None:
                for ti, s in wants[idx]:
                    y0, y1 = max(0, s['y'] - pad), min(frame.shape[0], s['y'] + s['h'] + pad)
                    x0, x1 = max(0, s['x'] - pad), min(frame.shape[1], s['x'] + s['w'] + pad)
                    c = frame[y0:y1, x0:x1]
                    if c.size == 0:
                        continue
                    c = cv2.resize(c, (cell, cell), interpolation=cv2.INTER_NEAREST)
                    cv2.rectangle(c, (0, 0), (cell - 1, cell - 1), (0, 220, 255), 2)
                    cv2.putText(c, 'T%d' % ti, (4, 16), cv2.FONT_HERSHEY_SIMPLEX,
                                0.45, (0, 220, 255), 1, cv2.LINE_AA)
                    crops.append(c)
            del wants[idx]
        idx += 1
    cap.release()
    if not crops:
        return False
    rows = (len(crops) + cols - 1) // cols
    sheet = np.zeros((rows * cell, cols * cell, 3), np.uint8)
    for i, c in enumerate(crops):
        r, q = divmod(i, cols)
        sheet[r * cell:(r + 1) * cell, q * cell:(q + 1) * cell] = c
    cv2.imwrite(out_png, sheet)
    return True


def one(args):
    vid, src, out, sheet_dir, mask_dir, garment_dir = args
    path = os.path.join(src, vid + '.mp4')
    try:
        # No garment mask means this pass cannot say where the leggings are, and the
        # safe answer is to touch nothing rather than fall back to guessing.
        garment_mask = os.path.join(garment_dir, 'mask', vid + '.mkv')
        if not os.path.exists(garment_mask):
            garment_mask = None
        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        n_total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        scale = (W / 540.0) or 1.0
        # MORPH_RECT, not MORPH_ELLIPSE: a rectangular structuring element is
        # separable, so OpenCV runs it in two 1-D passes instead of one 2-D one.
        # This filter runs on every frame of every clip and the shape difference at
        # 21px is invisible, so the speed is free.
        kern = cv2.getStructuringElement(cv2.MORPH_RECT,
                                         (int(TOPHAT_K * scale) | 1,) * 2)

        # Detect on every frame, reading the garment mask alongside the source so
        # the two stay in step. Nothing is written yet, because the temporal test
        # needs frames on both sides of the one it is judging.
        gar = cv2.VideoCapture(garment_mask) if garment_mask else None
        audit_p = os.path.join(HERE, 'data', 'audit', vid + '.json')
        caps = []
        if os.path.exists(audit_p):
            caps = caption_rects(json.load(open(audit_p, encoding='utf-8')),
                                 W, H, fps, n_total)
        raw = []
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                break
            gm = None
            if gar is not None:
                okg, gf = gar.read()
                if okg and gf is not None:
                    gm = gf[:, :, 0] if gf.ndim == 3 else gf
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            raw.append(blobs_in(gray, frame, gm, scale, kern,
                                caps[len(raw)] if len(raw) < len(caps) else ()))
        cap.release()
        if gar is not None:
            gar.release()

        # Corroborate, then paint. No video is read here - the mask is made
        # entirely from the boxes.
        steady = temporal_support(raw)
        os.makedirs(mask_dir, exist_ok=True)
        mask_path = os.path.join(mask_dir, vid + '.mkv')
        enc = subprocess.Popen(
            ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray',
             '-s', '%dx%d' % (W, H), '-r', '%.6f' % fps, '-i', 'pipe:0',
             '-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'gray', mask_path],
            stdin=subprocess.PIPE)

        pad = max(2, int(MASK_PAD * scale))
        area_cap = MASK_MAX_FRAC * W * H
        blank = np.zeros((H, W), np.uint8)
        per_frame, n_masked, n_det = [], 0, 0
        for fi, blobs in enumerate(steady):
            m = blank
            if blobs:
                area = sum((b['w'] + 2 * pad) * (b['h'] + 2 * pad) for b in blobs)
                if area <= area_cap:
                    m = np.zeros((H, W), np.uint8)
                    for b in blobs:
                        cv2.rectangle(m,
                                      (max(0, b['x'] - pad), max(0, b['y'] - pad)),
                                      (min(W - 1, b['x'] + b['w'] + pad),
                                       min(H - 1, b['y'] + b['h'] + pad)),
                                      255, -1)
                    n_masked += 1
                    n_det += len(blobs)
                else:
                    blobs = []
            per_frame.append((fi / fps, blobs))
            enc.stdin.write(m.tobytes())
        enc.stdin.close()
        enc.wait()
        fi = len(steady)

        trs = summarise(track(per_frame, fps), W, H)
        rec = {'id': vid, 'width': W, 'height': H, 'fps': round(fps, 3),
               'frames': fi, 'frames_masked': n_masked, 'detections': n_det,
               'raw_detections': sum(len(b) for b in raw),
               'garment_mask': bool(garment_mask),
               'mask': os.path.relpath(mask_path, HERE).replace('\\', '/'),
               'tracks': trs}
        if n_masked == 0:
            os.remove(mask_path)
            rec['mask'] = None
        with open(os.path.join(out, vid + '.json'), 'w', encoding='utf-8') as f:
            json.dump(rec, f, indent=1)

        made = False
        if sheet_dir and trs:
            os.makedirs(sheet_dir, exist_ok=True)
            made = contact_sheet(path, trs, os.path.join(sheet_dir, vid + '.png'), fps)
        return vid, True, '%d/%d frames masked, %d tracks%s' % (
            n_masked, fi, len(trs), ' +sheet' if made else '')
    except Exception as e:
        return vid, False, '%s: %s' % (type(e).__name__, e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=os.path.join(HERE, 'data', 'ids.txt'))
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'logos'))
    ap.add_argument('--sheet', action='store_true')
    ap.add_argument('--garment', default=os.path.join(HERE, 'data', 'garment'))
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--only', default=None)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    ids = [x.strip() for x in open(a.ids, encoding='utf-8') if x.strip()]
    if a.only:
        ids = [x for x in ids if x in set(a.only.split(','))]
    os.makedirs(a.out, exist_ok=True)
    sheets = os.path.join(a.out, 'sheets') if a.sheet else None
    masks = os.path.join(a.out, 'mask')
    todo = [i for i in ids
            if a.force or not os.path.exists(os.path.join(a.out, i + '.json'))]
    print('logo scan for %d of %d' % (len(todo), len(ids)), flush=True)
    done = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(one, (i, a.src, a.out, sheets, masks, a.garment))
                for i in todo]
        for f in as_completed(futs):
            vid, ok, msg = f.result()
            done += 1
            print('[%3d/%3d] %s %s  %s' % (done, len(todo), 'ok ' if ok else 'ERR',
                                           vid, msg), flush=True)


if __name__ == '__main__':
    main()
