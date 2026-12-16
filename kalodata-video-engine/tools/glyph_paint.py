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


def blob_peak(img, cx, cy, win):
    """The brightest small bright thing within `win` px of (cx, cy), and how bright.

    Inside a short bridge the template score is the wrong instrument. Measured across the
    ten frames between two accepted chains it ran 0.42-0.50 against a 0.46 floor, so half
    the frames failed and one "match" landed 100 px away on a different object -- the
    drawn template simply does not separate this mark from fabric, which is why the sweep
    stopped trusting it too. What IS true in a window this small, anchored at both ends,
    is that the mark is the brightest compact bright spot in it: the hair is dark, the
    fabric is flat, and nothing else of that brightness is within 50 px. So look for the
    thing, and calibrate "bright enough" against the same measurement taken at the two
    anchor frames, where the mark is known to be.

    Brightness alone is not enough. Where a garment edge crosses a pale wall, the
    brightest thing in the window is the WALL, and a top-hat does not reject it -- the
    sliver of wall showing between an arm and the fabric is narrow enough to survive an
    opening. Painting there smears background INTO the garment, which is a worse mark
    than the one being removed. So the peak also reports the SIZE of the bright thing it
    sits on, measured as the connected blob around it, and the caller holds that against
    the size measured at the anchors. A sparkle is small and closed; a wall is not.
    """
    H, W = img.shape[:2]
    x0, y0 = max(0, int(cx) - win), max(0, int(cy) - win)
    x1, y1 = min(W, int(cx) + win), min(H, int(cy) + win)
    if x1 - x0 < 12 or y1 - y0 < 12:
        return None
    g = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    th = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k), (0, 0), 1.0)
    _, mv, _, ml = cv2.minMaxLoc(th)
    if mv <= 0:
        return None
    blob = (th >= 0.5 * mv).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(blob, 8)
    li = lab[ml[1], ml[0]]
    ext = float(max(stats[li, cv2.CC_STAT_WIDTH], stats[li, cv2.CC_STAT_HEIGHT])) if li else 1e9
    return (x0 + ml[0], y0 + ml[1], float(mv), ext)


def compact(img, x, y, cap=34.0):
    """Is the bright thing at (x, y) small and closed, or is it scenery?

    A coast relocates by template score alone, and that score was already shown not to
    separate this mark from its surroundings: on 7680724255134240031 a coast walked off
    the end of a chain straight onto the sliver of pale wall showing past a garment edge
    and painted twelve frames of background INTO the fabric -- a bigger, whiter mark than
    the sparkle it was chasing. Size is the property that tells them apart, so a coast
    only continues while the thing it has found is still the size of a mark.
    """
    b = blob_peak(img, x, y, 9)
    return b is None or b[3] <= cap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--sweep', required=True)
    ap.add_argument('--accept', required=True)
    ap.add_argument('--win', type=int, default=22)
    ap.add_argument('--spots-out', default=None,
                    help='write the painted spots, so a render can be checked where it '
                         'was actually touched rather than where it was convenient.')
    ap.add_argument('--floor', type=float, default=0.46)
    ap.add_argument('--max-gap', type=int, default=3)
    # A coast is anchored at ONE end only, so every frame it travels is a frame further
    # from its evidence. Twelve was too many: three of this round's visible failures were
    # coasts that had walked far enough to be on something else -- a chevron-printed top
    # twelve frames back from a chain on the leggings, a garment edge, a bracelet. Long
    # range belongs to bridges, which are pinned at BOTH ends and cannot drift that way.
    ap.add_argument('--coast', type=int, default=4)
    ap.add_argument('--groups', help='accepted. Kept so callers that pass it still run; '
                                     'bridging pairs chains by time and motion instead, '
                                     'because one mark can span two groups.')
    ap.add_argument('--bridge', type=int, default=24, help='longest gap to bridge')
    ap.add_argument('--bridge-speed', type=float, default=45.0, help='px/frame above '
                    'which two chains are treated as different marks, not one')
    a = ap.parse_args()

    d = json.load(open(a.sweep))
    idx = [int(i) for i in a.accept.split(',') if i.strip() != '']
    chains = [d['tracks'][i] for i in idx]
    chains_by_t = sorted(chains, key=lambda c: c['pts'][0]['f'])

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
                                 a1['y'] + w * (b1['y'] - a1['y']), sc, a.win, True, -1))
        # The velocity the mark carried at each end of the run. A coast that only looks
        # where the mark WAS cannot follow one that is still moving: on
        # 7680724255134240031 the sparkle was crossing the frame at 10 px a frame when
        # its chain ended, and the next three frames put it past the search window.
        def vel(p, q, n):
            return ((q['x'] - p['x']) / float(n), (q['y'] - p['y']) / float(n))
        k = min(4, len(pts) - 1)
        v0 = vel(pts[k], pts[0], k) if k else (0.0, 0.0)
        v1 = vel(pts[-1 - k], pts[-1], k) if k else (0.0, 0.0)
        # A coast's own bar, taken from the chain it extends. The global floor is the bar
        # for FINDING a mark at all; it is far too low for deciding that a coast is still
        # on the SAME mark. Three of this round's visible failures were coasts walking
        # off the end of a run onto something else -- a chevron-printed top twelve frames
        # back from a chain on the leggings, a garment edge, a bracelet -- each of them
        # scoring over the floor while scoring well under what the chain itself held.
        med = float(np.median([q['ncc'] for q in pts]))
        bar = max(a.floor, 0.90 * med)
        ends.append((pts[0]['f'], pts[0]['x'], pts[0]['y'], sc, -1, v0, bar))
        ends.append((pts[-1]['f'], pts[-1]['x'], pts[-1]['y'], sc, +1, v1, bar))

    # ---- bridge the gap BETWEEN two accepted chains -------------------------
    #
    # The sweep fragments one mark into several chains. It links frame to frame and gives
    # up after max_gap, so a mark that dips under the threshold for a few frames -- under
    # hair, through motion blur, as the fabric folds -- comes back as a NEW chain.
    # Painting the chains separately leaves every frame between them bare, and the mark
    # is on screen in all of them. That is how the sparkle survived f244-253 of
    # 7705915796551126302: chains f232-243 and f254-281, both accepted, both painted, ten
    # frames of glyph in between.
    #
    # The end coast does not save it. A coast stops at the first frame it cannot measure,
    # and that frame is the obstacle which broke the chain in the first place -- here,
    # hair crossing the mark. A coast can never reach past the thing that ended the run.
    #
    # Nor is the GROUPING enough to find these pairs: it splits on the same continuity
    # the sweep does, so one mark broken by a long occlusion becomes two groups, and on
    # this video it did. The pairing is therefore over all accepted chains, with two
    # guards so that two different marks are never joined: the gap must be short, and the
    # implied motion must be in keeping with how fast the mark is already moving inside
    # the chains themselves.
    #
    # Where the search finds nothing, the straight line is used only within `--max-gap`
    # frames of a measured end. Further in than that, nothing is painted. A guessed
    # position next to an anchor is worth a small patch on fabric; a guessed position in
    # the middle of a long gap is how a patch lands somewhere it can be seen, and if the
    # mark really is off screen there the search failing is the correct answer.
    def step_of(ch):
        p = ch['pts']
        if len(p) < 2:
            return 0.0
        d = [((b['x'] - a1['x']) ** 2 + (b['y'] - a1['y']) ** 2) ** 0.5 / max(1, b['f'] - a1['f'])
             for a1, b in zip(p, p[1:])]
        return float(np.median(d))

    # The search window inside a bridge grows only a little with distance from an anchor,
    # and stops at 34 px. It used to reach 70, on the reasoning that the further from a
    # known position the less sure we are -- which gets the remedy backwards. A wide
    # window does not find a mark that is no longer there; it finds the next brightest
    # thing, and on 7680724255134240031 that was the pale wall past a swinging garment's
    # edge, caught at 60 px from the line across six frames while the mark itself had
    # gone. Low confidence calls for a SMALLER window, so that frames with nothing to
    # paint come back empty and are dropped.
    bridges = []
    for A, B in zip(chains_by_t, chains_by_t[1:]):
        pa, pb = A['pts'][-1], B['pts'][0]
        span = pb['f'] - pa['f']
        if not (1 < span <= a.bridge + 1):
            continue
        dist = ((pb['x'] - pa['x']) ** 2 + (pb['y'] - pa['y']) ** 2) ** 0.5
        own = max(step_of(A), step_of(B))
        if dist / float(span) > min(a.bridge_speed, max(3.0 * own, 12.0)):
            continue
        sc = float(np.median([p['scale'] for p in A['pts'] + B['pts']]))
        bridges.append((pa, pb, span, sc))
        for f in range(pa['f'] + 1, pb['f']):
            w = (f - pa['f']) / float(span)
            anchor = min(f - pa['f'], pb['f'] - f)
            gaps.append((f, pa['x'] + w * (pb['x'] - pa['x']),
                         pa['y'] + w * (pb['y'] - pa['y']), sc,
                         min(a.win + 3 * anchor, 34), anchor <= a.max_gap, len(bridges) - 1))

    # ---- pass 1: decide what to paint, where -------------------------------
    spots = {}
    stats = {'measured': 0, 'gap_found': 0, 'gap_guessed': 0, 'gap_dropped': 0, 'gap_wrongsize': 0, 'coast_offmark': 0, 'bridge_cut': 0, 'coast_fwd': 0, 'coast_back': 0}
    for f, lst in measured.items():
        for (x, y, sc, _c) in lst:
            spots.setdefault(f, []).append((x, y)); stats['measured'] += 1

    gap_by_f = {}
    for f, x, y, sc, wn, gok, bi in gaps:
        gap_by_f.setdefault(f, []).append((x, y, sc, wn, gok, bi))

    # How bright the mark reads at the two frames where it is known to be. Measured on
    # the real video rather than assumed, because brightness depends on the garment, the
    # light and the compression, and a fixed number would be wrong on the next video.
    bthr, bsz = {}, {}
    if bridges:
        capb = cv2.VideoCapture(a.video)
        need = {}
        for i, (pa, pb, span, sc) in enumerate(bridges):
            need.setdefault(pa['f'], []).append((i, pa['x'], pa['y']))
            need.setdefault(pb['f'], []).append((i, pb['x'], pb['y']))
        seen, fj = {}, 0
        while need:
            ok, img = capb.read()
            if not ok:
                break
            for (i, x, y) in need.pop(fj, []):
                hit = blob_peak(img, x, y, 12)
                if hit:
                    seen.setdefault(i, []).append((hit[2], hit[3]))
            fj += 1
        capb.release()
        for i in range(len(bridges)):
            v = seen.get(i) or [(40.0, 12.0)]
            bthr[i] = max(10.0, 0.45 * float(min(b for b, _ in v)))
            # A ceiling on how big the bright thing may be, taken from the anchors and
            # capped outright: past about 34 px it is scenery, not a mark.
            bsz[i] = min(34.0, max(2.0 * float(max(e for _, e in v)), 14.0))
    starts, finishes = {}, {}
    for (f, x, y, sc, dr, vv, bar) in ends:
        (starts if dr < 0 else finishes).setdefault(f, []).append((x, y, sc, vv, bar))

    # Spots a bridge put down, so they can be taken back if the bridge turns out to
    # span a shot change.
    from collections import defaultdict
    by_bridge = defaultdict(list)
    cuts, prev_small, diffs = set(), None, []

    from collections import deque
    buf = deque(maxlen=a.coast + 2)
    fwd = []            # live forward coasts: [x, y, sc, left]
    cap = cv2.VideoCapture(a.video)
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        for (x, y, sc, wn, gok, bi) in gap_by_f.get(fi, []):
            hit = local(img, x, y, sc, wn, a.floor)
            if hit is None and bi >= 0:
                b = blob_peak(img, x, y, wn)
                if b and b[2] >= bthr.get(bi, 1e9) and b[3] <= bsz.get(bi, 0.0):
                    hit = b
                elif b is not None:
                    stats['gap_wrongsize'] += b[3] > bsz.get(bi, 0.0)
            if hit is None:
                hit = local(img, x, y, sc, wn * 2, a.floor - 0.08) if bi < 0 else None
            if hit:
                spots.setdefault(fi, []).append((hit[0], hit[1])); stats['gap_found'] += 1
                if bi >= 0:
                    by_bridge[bi].append((fi, hit[0], hit[1]))
            elif not gok:
                stats['gap_dropped'] += 1
            else:
                # Erase at the straight-line position anyway. The gap is short and
                # anchored at both ends, so the error is small, and the trade is not
                # symmetric: a patch on clean fabric for two frames is invisible, a logo
                # for two frames is the thing we are here to stop.
                spots.setdefault(fi, []).append((int(x), int(y))); stats['gap_guessed'] += 1
                if bi >= 0:
                    by_bridge[bi].append((fi, int(x), int(y)))

        # A coast that only looks where the mark WAS cannot follow one that is still
        # moving: on 7680724255134240031 the sparkle was crossing at 10 px a frame when
        # its chain ended, and the next frames put it outside the window. So the coast
        # carries the velocity the chain ended with, and when the template fails -- which
        # at a garment edge it does while the mark is still plainly there -- it looks for
        # the thing itself at the predicted spot, in a tight window, and only accepts
        # something still mark-bright and mark-sized.
        for c in fwd:
            if c[3] <= 0:
                continue
            px, py = c[0] + c[4], c[1] + c[5]
            hit = local(img, px, py, c[2], a.win, c[8])
            if hit is None:
                b = blob_peak(img, px, py, 14)
                if b and b[2] >= c[6] and b[3] <= c[7]:
                    hit = b
            if hit and compact(img, hit[0], hit[1]):
                spots.setdefault(fi, []).append((hit[0], hit[1])); stats['coast_fwd'] += 1
                c[4], c[5] = hit[0] - c[0], hit[1] - c[1]
                c[0], c[1] = hit[0], hit[1]; c[3] -= 1
            else:
                if hit:
                    stats['coast_offmark'] += 1
                c[3] = 0
        for (x, y, sc, vv, bar) in finishes.get(fi, []):
            cal = blob_peak(img, x, y, 12)
            bt = max(10.0, 0.45 * cal[2]) if cal else 1e9
            bs = min(34.0, max(2.0 * cal[3], 14.0)) if cal else 0.0
            fwd.append([x, y, sc, a.coast, vv[0], vv[1], bt, bs, bar])

        # look back through the buffer when a chain begins here
        for (x, y, sc, vv, bar) in starts.get(fi, []):
            cx, cy = x, y
            cal = blob_peak(img, x, y, 12)
            bt = max(10.0, 0.45 * cal[2]) if cal else 1e9
            bs = min(34.0, max(2.0 * cal[3], 14.0)) if cal else 0.0
            vx, vy = vv
            for (pf, pimg) in reversed(buf):
                px, py = cx + vx, cy + vy
                hit = local(pimg, px, py, sc, a.win, bar)
                if hit is None:
                    b = blob_peak(pimg, px, py, 14)
                    if b and b[2] >= bt and b[3] <= bs:
                        hit = b
                if not hit:
                    break
                if not compact(pimg, hit[0], hit[1]):
                    stats['coast_offmark'] += 1
                    break
                spots.setdefault(pf, []).append((hit[0], hit[1])); stats['coast_back'] += 1
                vx, vy = hit[0] - cx, hit[1] - cy
                cx, cy = hit[0], hit[1]

        # A shot change inside a bridge makes the whole bridge meaningless: after a cut
        # the mark is somewhere else and a different size, and a straight line between
        # the two anchors runs through nothing. Worse than useless -- on
        # 7701010234139217183 a bridge spanned a cut and the search, reaching 57 px for a
        # frame far from its anchor, caught the mark in the NEW shot on two frames out of
        # eleven. Two frames erased and nine left is a flicker, which draws the eye
        # harder than leaving all eleven alone. Measure the change between frames now and
        # throw those bridges away before anything is painted.
        sm = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (64, 64))
        if prev_small is not None:
            dv = float(np.abs(sm.astype(np.float32) - prev_small).mean())
            diffs.append((fi, dv))
        prev_small = sm.astype(np.float32)

        buf.append((fi, img.copy()))
        fi += 1
    cap.release()

    if diffs:
        vals = np.array([d for _, d in diffs], np.float32)
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med))) + 1e-6
        # Scaled to the video's own shake, not an absolute number. A first try used a
        # floor of 14 on mean frame difference and missed the very cut it was written
        # for: a hard cut between two similarly lit shots of the same room scored 8.3
        # where the video's median was 0.93 -- unmistakable against this footage, far
        # under any fixed bar that also survives a handheld pan.
        # Biased toward calling a cut. A false one only cancels a bridge, which puts
        # the painter back where it was before bridging existed; a missed one leaves a
        # flicker. The first threshold tried missed a plain hard cut by four thousandths
        # -- 8.3465 against a bar of 8.3511 -- which is not a margin to rely on.
        thr = max(med + 5.0 * mad, med * 3.0, 3.0)
        # Being above the bar is not enough: a hand shaking a garment at the lens holds
        # the frame difference high for twenty frames together, and a bar low enough to
        # catch a real cut sits under all of them. What tells a CUT apart is that it is
        # ALONE -- the frames on either side of it are ordinary, because each belongs to
        # one shot or the other. Motion is a run; a cut is a spike.
        dmap = dict(diffs)
        cuts = set()
        for f, d in diffs:
            if d < thr:
                continue
            nb = [dmap[j] for j in (f - 2, f - 1, f + 1, f + 2) if j in dmap]
            if not nb or d >= 2.5 * max(nb):
                cuts.add(f)
    for bi, (pa, pb, span, sc) in enumerate(bridges):
        if any(pa['f'] < c <= pb['f'] for c in cuts):
            for (f, x, y) in by_bridge.get(bi, []):
                lst = spots.get(f) or []
                if (x, y) in lst:
                    lst.remove((x, y)); stats['bridge_cut'] += 1
                if not lst:
                    spots.pop(f, None)

    if a.spots_out:
        with open(a.spots_out, 'w') as fh:
            json.dump({str(k): v for k, v in sorted(spots.items())}, fh)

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
