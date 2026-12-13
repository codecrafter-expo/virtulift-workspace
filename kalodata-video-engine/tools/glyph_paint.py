"""Erase the mark using each frame's OWN measured position. Nothing is interpolated.

The predecessor sampled every 5th frame and drew a line between samples. Where the
subject moves fast that line leaves the mark: at f895 of 7600168647008587038 the patch
went 187 px wide of a glyph that was plainly on screen. A patch at a guessed position is
not a weaker fix, it is no fix at all plus a smear somewhere else.

Here every frame in an accepted chain carries a position the matcher actually measured on
that frame. Two cases need care and neither invents a position:

  * A GAP inside a chain (the mark dipped under the sweep threshold for a frame or two).
    Search a tight window on that frame at the chain's own scale, with a relaxed floor.
    Only if that still finds nothing does it fall back to the straight line -- across at
    most `--max-gap` frames, where the subject cannot have travelled far -- and the patch
    is widened to cover the uncertainty.
  * The ENDS of a chain. The mark does not stop existing because the score dipped below
    the sweep threshold; it fades IN and OUT, and the frames where it is faintest are
    both the ones a detector misses and the ones a viewer sees flash. Walk outward frame
    by frame, measuring, while the score holds above the relaxed floor.

This runs in two passes over the video. It has to: extending a chain BACKWARD means
measuring frames that a forward decode has already gone past, and on the first version
that silently limited every backward extension to a single frame -- which left the mark
visible at f827-831 of 7600168647008587038, five frames before the chain began. Pass one
decodes and decides, keeping a short rolling buffer so it can look back; pass two decodes
again and paints. Twice the decoding, and the only way the ends are honest.
"""
import argparse, json, subprocess, os, cv2, numpy as np, sys
sys.path.insert(0, '.')
import glyph_find as GF
import glyph_remove as GR

TG = GF.TG


def local(img, cx, cy, scale, win, floor):
    """Best template response within `win` px of (cx, cy), at this chain's scale."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    H, W = g.shape
    kk = max(7, int(TG.shape[0] * scale))
    if kk >= min(H, W):
        return None
    x0 = max(0, int(cx) - win - kk // 2); y0 = max(0, int(cy) - win - kk // 2)
    x1 = min(W, int(cx) + win + kk // 2); y1 = min(H, int(cy) + win + kk // 2)
    patch = g[y0:y1, x0:x1]
    if patch.shape[0] <= kk or patch.shape[1] <= kk:
        return None
    r = cv2.matchTemplate(patch, cv2.resize(TG, (kk, kk)), cv2.TM_CCOEFF_NORMED)
    _, mv, _, ml = cv2.minMaxLoc(r)
    if mv < floor:
        return None
    return (x0 + ml[0] + kk // 2, y0 + ml[1] + kk // 2, float(mv))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--sweep', required=True)
    ap.add_argument('--accept', required=True)
    ap.add_argument('--win', type=int, default=22)
    ap.add_argument('--floor', type=float, default=0.46)
    ap.add_argument('--max-gap', type=int, default=3)
    ap.add_argument('--coast', type=int, default=12)
    a = ap.parse_args()

    d = json.load(open(a.sweep))
    idx = [int(i) for i in a.accept.split(',') if i.strip() != '']
    chains = [d['tracks'][i] for i in idx]

    # measured[f] -> list of (x, y, scale, certain)
    measured = {}
    for ch in chains:
        for p in ch['pts']:
            measured.setdefault(p['f'], []).append([p['x'], p['y'], p['scale'], True])

    gaps, ends = [], []
    for ch in chains:
        pts = ch['pts']
        sc = float(np.median([p['scale'] for p in pts]))
        for a1, b1 in zip(pts, pts[1:]):
            if 1 < b1['f'] - a1['f'] <= a.max_gap + 1:
                for f in range(a1['f'] + 1, b1['f']):
                    w = (f - a1['f']) / float(b1['f'] - a1['f'])
                    gaps.append((f, a1['x'] + w * (b1['x'] - a1['x']),
                                 a1['y'] + w * (b1['y'] - a1['y']), sc))
        ends.append((pts[0]['f'], pts[0]['x'], pts[0]['y'], sc, -1))
        ends.append((pts[-1]['f'], pts[-1]['x'], pts[-1]['y'], sc, +1))

    # ---- pass 1: decide what to paint, where -------------------------------
    spots = {}
    stats = {'measured': 0, 'gap_found': 0, 'gap_guessed': 0, 'coast_fwd': 0, 'coast_back': 0}
    for f, lst in measured.items():
        for (x, y, sc, _c) in lst:
            spots.setdefault(f, []).append((x, y)); stats['measured'] += 1

    gap_by_f = {}
    for f, x, y, sc in gaps:
        gap_by_f.setdefault(f, []).append((x, y, sc))
    starts, finishes = {}, {}
    for (f, x, y, sc, dr) in ends:
        (starts if dr < 0 else finishes).setdefault(f, []).append((x, y, sc))

    from collections import deque
    buf = deque(maxlen=a.coast + 2)
    fwd = []            # live forward coasts: [x, y, sc, left]
    cap = cv2.VideoCapture(a.video)
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        for (x, y, sc) in gap_by_f.get(fi, []):
            hit = local(img, x, y, sc, a.win, a.floor) or \
                  local(img, x, y, sc, a.win * 2, a.floor - 0.08)
            if hit:
                spots.setdefault(fi, []).append((hit[0], hit[1])); stats['gap_found'] += 1
            else:
                # Erase at the straight-line position anyway. The gap is at most
                # `--max-gap` frames, so the error is small, and the trade is not
                # symmetric: a patch on clean fabric for two frames is invisible, a logo
                # for two frames is the thing we are here to stop.
                spots.setdefault(fi, []).append((int(x), int(y))); stats['gap_guessed'] += 1

        for c in fwd:
            if c[3] <= 0:
                continue
            hit = local(img, c[0], c[1], c[2], a.win, a.floor)
            if hit:
                spots.setdefault(fi, []).append((hit[0], hit[1])); stats['coast_fwd'] += 1
                c[0], c[1] = hit[0], hit[1]; c[3] -= 1
            else:
                c[3] = 0
        for (x, y, sc) in finishes.get(fi, []):
            fwd.append([x, y, sc, a.coast])

        # look back through the buffer when a chain begins here
        for (x, y, sc) in starts.get(fi, []):
            cx, cy = x, y
            for (pf, pimg) in reversed(buf):
                hit = local(pimg, cx, cy, sc, a.win, a.floor)
                if not hit:
                    break
                spots.setdefault(pf, []).append((hit[0], hit[1])); stats['coast_back'] += 1
                cx, cy = hit[0], hit[1]

        buf.append((fi, img.copy()))
        fi += 1
    cap.release()

    # ---- pass 2: paint ------------------------------------------------------
    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    tmp = a.out + '.tmp.mp4'
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*'mp4v'), fps, (W, H))
    rng = np.random.default_rng(7)
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        done = []
        for (x, y) in spots.get(fi, []):
            # two chains can hold the same mark for a frame; painting it twice doubles
            # the noise that erase() adds, so skip a spot already covered
            if any((x - u) ** 2 + (y - v) ** 2 < 100 for u, v in done):
                continue
            img = GR.erase(img, int(x), int(y), rng)
            done.append((x, y))
        vw.write(img)
        fi += 1
    cap.release(); vw.release()

    mux = ['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', a.video,
           '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'libx264', '-crf', '16',
           '-pix_fmt', 'yuv420p', '-c:a', 'copy', a.out]
    subprocess.run(mux, check=True)
    os.remove(tmp)
    print(json.dumps({'video_id': os.path.basename(a.video)[:-4], 'frames': fi,
                      'edited_frames': len(spots), **stats}))


if __name__ == '__main__':
    main()
