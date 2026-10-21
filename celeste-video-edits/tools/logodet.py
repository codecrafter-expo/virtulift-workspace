"""logodet.py - find the brand mark woven into the leggings, and mask it for removal.

The garment logo is not text and OCR never sees it. On these clips it is a mark a
handful of pixels across - at 540x960 the one on 7577221092314451231 is about 11x11 -
sitting on dark, almost featureless fabric. What makes it findable is not its shape
but its context: a small, sharp, BRIGHT thing in the middle of a large, smooth, DARK
thing, which moves with the body rather than with the room.

Four conditions, all of which must hold:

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

# These three numbers were set by measuring, on one frame of 7577221092314451231, the
# logo against the three cabinet knobs that the first version kept mistaking for it:
#
#            w x h   area  ring_mean  ring_std
#   logo     14x7      51       65.7       3.1
#   knob a   17x18    231       82.5      10.1
#   knob b   17x18    233       75.1       5.6
#   knob c   26x18    194       44.4      18.0
#
# Brightness, contrast and smoothness all overlap. AREA is what separates them: a
# knob is a solid disc four times the size of a four-point star. Capping area at 150
# removes all three knobs and every other candidate in that frame, and leaves the
# logo as the only survivor.
AREA_MIN, AREA_MAX = 5, 150
SIDE_MIN, SIDE_MAX = 3, 26
ASPECT_MIN, ASPECT_MAX = 0.2, 5.0

# Area alone still let the knobs through whenever the camera moved far enough to
# shrink them. SHAPE is what finally separates the two, and it does so at any scale:
# the Halara mark is a four-point star, which is concave and spindly, while a knob is
# a disc. Circularity (4*pi*area / perimeter^2) is 1.0 for a perfect circle.
#
#            circularity   fill
#   logo            0.59   0.55
#   knob a          0.89   0.76
#   knob b          0.95   0.76
#
# Below AREA_FOR_SHAPE the perimeter of a handful of pixels is too noisy to mean
# anything, so the test is simply not applied - those blobs are too small to read as
# anybody's brand anyway.
CIRC_MAX = 0.72
AREA_FOR_SHAPE = 20
RING = 9                 # how far outside the blob the fabric is sampled
RING_MAX_MEAN = 100      # the fabric has to be dark
RING_MAX_STD = 14        # ...and smooth. Jersey, not a wood-grain cabinet door.
RING_MAX_P95 = 150       # nothing bright may be touching it. A sneaker has a small
                         # dark-rimmed highlight that passes mean and std, because the
                         # rest of the shoe sits just outside the ring - the 95th
                         # percentile is what notices the shoe.
RING_MAX_SAT = 70        # and the fabric is neutral: black, grey, earthy brown. The
                         # rim of a teal jar is not.
CONTRAST_MIN = 28        # blob mean minus ring mean
MAX_FRAC = 0.085         # a box may never exceed this fraction of frame width
MASK_PAD = 4             # grow the mask so the opening covers the mark's soft edge
MASK_MAX_FRAC = 0.012    # if more than this share of a frame is masked, mask nothing:
                         # something has gone wrong and a big patch is a visible one

# Motion was a hard gate in the first version and it threw the logo away. On a
# handheld clip the camera moves the whole frame, the creator happens to be still in
# the shot where the waistband is clearest, and the mark scored 0.94x the frame's
# median - below a 1.30x threshold that was only ever meant to catch furniture. It is
# kept as a weak floor: something with NO motion at all, in a clip that has motion,
# is bolted to the room. Everything else is decided by area and by the ring.
MOTION_ABS_MIN = 1.0

# ...which left the other half of the problem: things bolted to the room. Reviewing
# all 85 contact sheets turned up whole clips whose every detection was a smoke
# alarm, a ceiling vent or a highlight on a dark wall - one of them masked in 61% of
# its frames. They pass every per-frame test there is, because at a glance they ARE
# small bright compact marks on smooth dark neutral surfaces.
#
# Two rules, and between them they covered every false positive in the set.
#
# SKY. Leggings are worn below the waist. In a standing try-on the waistband never
# reaches the top eighth of the frame, and everything that was found up there turned
# out to be a ceiling: fan motors, downlights, a smoke alarm, a vent. Measured on the
# clips that were wrong, those marks sat at y 0.02-0.07; the real logo on
# 7577221092314451231 sits at 0.34-0.40. There is a lot of daylight between them.
#
# STILL. Of what is left, anything that holds the same few pixels for a large part of
# the clip, in a part of the frame that barely moves, belongs to the room. The marks
# this catches scored 0.9-2.9px of spread at 0.09-0.29 relative motion; the real logo
# spreads 8.6-12.3px at 1.00-1.15, because it travels with the hips. The cluster also
# has to be big, so that a logo glimpsed for a few frames can never qualify.
#
# An earlier version measured spread against an estimate of the camera's own motion,
# on the theory that a fixture is stationary in the ROOM rather than in the frame.
# Phase correlation on these clips was too noisy to pay for itself: it pushed a wall
# fixture's spread from 0.9px to 10.3px and stopped it being caught at all. Raw frame
# coordinates, with the sky rule to cover what drifts, do the job.
SKY_ZONE = 0.12          # fraction of frame height that cannot hold a garment logo
FIXTURE_SPREAD = 5.0     # px at 540 wide: radius the cluster stays inside
FIXTURE_MIN_N = 20       # detections, so a brief glimpse of a real logo never applies
FIXTURE_MOTION = 0.60    # local motion over frame median, below which it is scenery
FIXTURE_LINK = 9.0       # px: how close two detections must be to be one cluster

TRACK_GAP = 3            # frames a mark may vanish for and still be the same mark
TRACK_RADIUS = 26        # px it may travel between frames
TRACK_MIN_HITS = 4
KEEP_TRACKS = 10


def motion_map(grays):
    """Where the clip moves, accumulated over evenly spaced frames.

    Blurred, because a one-pixel edge of motion is camera shake and a hip is forty
    pixels wide.
    """
    if len(grays) < 2:
        return None
    acc = np.zeros(grays[0].shape, np.float32)
    for a, b in zip(grays, grays[1:]):
        acc += cv2.absdiff(a, b).astype(np.float32)
    acc /= max(1, len(grays) - 1)
    return cv2.GaussianBlur(acc, (0, 0), 7)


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


def blobs_in(gray, bgr, scale, mmap, mmed, kern):
    """Candidate marks in one frame, already filtered by context."""
    H, W = gray.shape
    tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kern)
    _, mask = cv2.threshold(tophat, TOPHAT_MIN, 255, cv2.THRESH_BINARY)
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

        if (y + h * 0.5) < SKY_ZONE * H:
            continue
        comp = labels[y:y + h, x:x + w] == i
        if comp.sum() == 0:
            continue
        blob_mean = float(gray[y:y + h, x:x + w][comp].mean())

        circ = None
        if area >= AREA_FOR_SHAPE * scale * scale:
            cnts, _ = cv2.findContours((comp.astype(np.uint8)) * 255,
                                       cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            if cnts:
                c = max(cnts, key=cv2.contourArea)
                per = cv2.arcLength(c, True)
                circ = 4 * np.pi * area / max(1.0, per * per)
                if circ > CIRC_MAX:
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

        local = float(mmap[ry0:ry1, rx0:rx1].mean()) if mmap is not None else 0.0
        rel = local / max(1e-3, mmed)
        if mmed > MOTION_ABS_MIN and local < MOTION_ABS_MIN:
            continue

        out.append({'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h),
                    'cx': float(cents[i][0]), 'cy': float(cents[i][1]),
                    'contrast': round(blob_mean - ring_mean, 1),
                    'ring_mean': round(ring_mean, 1), 'ring_std': round(ring_std, 1),
                    'ring_sat': round(ring_sat, 1),
                    'circ': round(circ, 2) if circ is not None else None,
                    'motion': round(local, 2), 'motion_rel': round(rel, 2)})
    return out


def drop_fixtures(frames, scale):
    """Remove detections that belong to the room rather than to the garment.

    Clusters every detection in the clip by position, then discards a cluster that
    is simultaneously stationary, long-lived and quiet. Returns the filtered frames
    and a record of what was dropped, so the decision is reviewable rather than
    silent.
    """
    n = max(1, len(frames))
    clusters = []            # each: [sum_x, sum_y, count, frames_set, motions, xs, ys]
    link = FIXTURE_LINK * scale
    for fi, blobs in enumerate(frames):
        for b in blobs:
            sx, sy = b['cx'], b['cy']
            hit = None
            for c in clusters:
                if abs(c[0] / c[2] - sx) <= link and abs(c[1] / c[2] - sy) <= link:
                    hit = c
                    break
            if hit is None:
                clusters.append([sx, sy, 1, {fi}, [b['motion_rel']], [sx], [sy],
                                 [(b['cx'], b['cy'])]])
            else:
                hit[0] += sx
                hit[1] += sy
                hit[2] += 1
                hit[3].add(fi)
                hit[4].append(b['motion_rel'])
                hit[5].append(sx)
                hit[6].append(sy)
                hit[7].append((b['cx'], b['cy']))

    dropped = []
    bad = []
    for c in clusters:
        cx, cy = c[0] / c[2], c[1] / c[2]
        spread = max(max(abs(x - cx) for x in c[5]), max(abs(y - cy) for y in c[6]))
        persist = len(c[3]) / float(n)
        motion = sum(c[4]) / len(c[4])
        if (c[2] >= FIXTURE_MIN_N and spread <= FIXTURE_SPREAD * scale
                and motion < FIXTURE_MOTION):
            bad.append(set(c[7]))
            dropped.append({'cx': round(cx, 1), 'cy': round(cy, 1),
                            'spread': round(spread, 1), 'persist': round(persist, 3),
                            'motion_rel': round(motion, 2), 'n': c[2]})
    if not bad:
        return frames, dropped
    # Discard by identity, not by position: the cluster's own detections are known,
    # and re-matching them by a frame-space radius would be the same mistake the
    # stabilisation was added to fix.
    doomed = set()
    for s in bad:
        doomed |= s
    out = []
    for blobs in frames:
        out.append([b for b in blobs if (b['cx'], b['cy']) not in doomed])
    return out, dropped


def temporal_support(frames, window=2, need=2, radius=22):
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
            for j in range(max(0, i - window), min(n, i + window + 1)):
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
            'motion_rel': round(float(np.mean([h['motion_rel'] for h in hs])), 2),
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
    vid, src, out, sheet_dir, mask_dir = args
    path = os.path.join(src, vid + '.mp4')
    try:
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

        # Pass one: learn where the clip moves. The gate needs the whole clip before
        # any single frame can be judged, so this cannot share the detection sweep.
        mstep = max(1, n_total // MOTION_SAMPLES) if n_total else 10
        grays, idx = [], 0
        while len(grays) < MOTION_SAMPLES:
            if not cap.grab():
                break
            if idx % mstep == 0:
                ok, f = cap.retrieve()
                if ok and f is not None:
                    grays.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
            idx += 1
        mmap = motion_map(grays)
        mmed = float(np.median(mmap)) if mmap is not None else 0.0
        del grays

        # Pass two: detect on every frame. Nothing is written yet, because the
        # temporal test needs frames on both sides of the one it is judging.
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        raw = []
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            raw.append(blobs_in(gray, frame, scale, mmap, mmed, kern))
        cap.release()

        # Pass three: throw away the room, corroborate what is left, then paint.
        # No video is read here - the mask is made entirely from the boxes.
        kept, fixtures = drop_fixtures(raw, scale)
        steady = temporal_support(kept)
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
               'fixtures_dropped': fixtures,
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
        futs = [ex.submit(one, (i, a.src, a.out, sheets, masks)) for i in todo]
        for f in as_completed(futs):
            vid, ok, msg = f.result()
            done += 1
            print('[%3d/%3d] %s %s  %s' % (done, len(todo), 'ok ' if ok else 'ERR',
                                           vid, msg), flush=True)


if __name__ == '__main__':
    main()
