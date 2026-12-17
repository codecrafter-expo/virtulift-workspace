"""Follow a confirmed mark through the whole shot it appears in.

Why this exists. The sweep reports chains above a global floor, the painter covers those
chains, and everyone assumed that was the mark's life on screen. It is not. Across the
batch-5 carriers the painted span runs 3% to 34% of the video, and on two of eight the
mark is plainly there the frame AFTER the span ends: 7618978136344104205 is clean to f7
and shows the dot at f8; 7549727642426101022 is clean to f37 and shows the sparkle from
f38 to the end of the shot. Every painted frame looks right, which is exactly what made
it easy to miss. A chain that stops is not a mark that stopped.

The fix is not a lower floor -- that was tried, and 16,284 chains sit in [0.55, 0.66)
on these videos, nearly all of them fabric noise. The floor is global, and it has to be,
because the sweep does not know what it is looking for. This does. By the time a mark is
confirmed we have it in dozens of frames: its own pixels, its own brightness against its
own fabric, its own size. Matching against THAT, in a window anchored to where it just
was, separates it from the scenery a drawn template never could.

What is deliberately not done here:

- The template is never replaced by what was just matched. Updating an appearance model
  from your own output is how a tracker walks off a garment onto a wall over thirty
  frames, each step defensible. The model is built once, from the confirmed frames only.
- The search window SHRINKS as the mark goes unseen, it does not grow. Widening does not
  find a mark that has gone; it finds the next brightest thing.
- A run stops at a cut. Position means nothing across one.
- There is NO free re-acquisition. It was measured before being ruled out: sample the
  best match in windows all over the frame, keep only the ones that also pass the blob
  tests, and on 7618978136344104205 those rivals reach 613 against a mark that scores
  287-350, while on 7593205894683364621 they reach 471 against a mark at 27-72. Looking
  anywhere in the frame finds something better than the mark on most videos, so a
  re-acquisition would be a guess wearing a number. What makes the walk safe is not the
  score, it is the 12 px anchor: within that window the mark is the only candidate.

    python track_mark.py <video> <spots_in.json> <spots_out.json> [--max-miss 6]
"""
import argparse, json, os, sys
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mark_gate as MG

R = 13          # half-size of the appearance patch; a mark runs 8-30 px
BAND = 4.0      # band-pass sigma: subtract the local average, keep the mark


def band(patch):
    """Band-pass, then DO NOT normalise.

    Normalisation is what lets fabric noise score as highly as a mark: divide by the
    local standard deviation and a faint ripple in flat cloth becomes a perfect match.
    Subtracting a blur keeps the mark's actual contrast in the number, so a real mark
    scores an order of magnitude above cloth instead of the same.
    """
    p = patch.astype(np.float32)
    return p - cv2.GaussianBlur(p, (0, 0), BAND)


def cut_frames(gray_seq):
    """Frames where the shot changes.

    A cut is not simply a big frame-to-frame change: shaking a garment at the lens holds
    the change high for twenty frames and every one of them looked like a cut the first
    time this was written. A cut is an ISOLATED spike -- the frames either side are
    ordinary.
    """
    d = {}
    prev = None
    for f, g in gray_seq:
        if prev is not None:
            d[f] = float(np.abs(g.astype(np.int16) - prev.astype(np.int16)).mean())
        prev = g
    if not d:
        return set()
    v = np.array(list(d.values()))
    med = float(np.median(v))
    mad = float(np.median(np.abs(v - med))) + 1e-6
    thr = max(med + 5.0 * mad, med * 3.0, 3.0)
    out = set()
    for f, x in d.items():
        if x < thr:
            continue
        nb = [d[j] for j in (f - 2, f - 1, f + 1, f + 2) if j in d]
        if not nb or x >= 2.5 * max(nb):
            out.add(f)
    return out


class Mark:
    """What a confirmed mark looks like, measured only on the frames that confirmed it."""

    def __init__(self, tiles, peaks, exts):
        self.tpl = np.median(np.stack(tiles), 0)
        self.tpl -= self.tpl.mean()
        self.energy = float(np.sqrt((self.tpl ** 2).sum())) + 1e-6
        # the bar is the mark's own worst showing, not a constant: a faint mark on a
        # dark legging and a bright one on pale cloth do not share a threshold
        self.score_bar = None
        self.peak_bar = max(8.0, 0.45 * float(np.min(peaks)))
        self.ext_cap = min(40.0, max(2.0 * float(np.max(exts)), 16.0))
        self.bg_lo = self.bg_hi = None

    def score(self, tile):
        t = tile - tile.mean()
        return float((t * self.tpl).sum() / self.energy)

    def ncc(self, tile):
        """Shape only: does this LOOK like the mark, whatever its contrast.

        score() deliberately leaves the contrast in, because normalising lets a ripple
        in flat cloth match as well as a real mark. That is the right call for finding
        a mark and the wrong one for identifying what is about to be erased: contrast
        is exactly what caption text, a wristwatch and a chain necklace have plenty of,
        and all three were being painted out. The two measures cover each other --
        fabric noise fails the contrast floor, a bright wrong thing fails this.
        """
        t = tile - tile.mean()
        n = float(np.sqrt((t ** 2).sum()))
        if n < 1e-6:
            return 0.0
        return float((t * self.tpl).sum() / (n * self.energy))


def peak_and_extent(gray, x, y, win):
    """The brightest compact bright thing near (x, y): where, how bright, how big."""
    H, W = gray.shape
    x0, y0 = max(0, int(x) - win), max(0, int(y) - win)
    x1, y1 = min(W, int(x) + win), min(H, int(y) + win)
    if x1 - x0 < 10 or y1 - y0 < 10:
        return None
    g = gray[y0:y1, x0:x1]
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    th = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k), (0, 0), 1.0)
    _, mv, _, ml = cv2.minMaxLoc(th)
    if mv <= 0:
        return None
    blob = (th >= 0.5 * mv).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(blob, 8)
    li = lab[ml[1], ml[0]]
    ext = float(max(st[li, cv2.CC_STAT_WIDTH], st[li, cv2.CC_STAT_HEIGHT])) if li else 1e9
    return (x0 + ml[0], y0 + ml[1], float(mv), ext)


def annulus_level(gray, x, y, r0=10, r1=17):
    """The fabric the mark is sitting ON, read as a ring around it.

    With the score bar low enough to follow a mark that is shrinking into the distance,
    something has to stop a walk that has quietly stepped off the garment onto a wall or
    a floorboard and is now happily tracking a speck of grout. The ring answers that:
    the mark moves with the fabric, so the fabric under it stays the same colour, and a
    walk that leaves it changes level sharply.
    """
    H, W = gray.shape
    x0, y0 = max(0, int(x) - r1), max(0, int(y) - r1)
    x1, y1 = min(W, int(x) + r1), min(H, int(y) + r1)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((yy - y) ** 2 + (xx - x) ** 2)
    m = (d >= r0) & (d <= r1)
    if m.sum() < 20:
        return None
    return float(np.median(gray[y0:y1, x0:x1][m]))


def tile_at(gray, x, y):
    H, W = gray.shape
    x0, y0 = int(x) - R, int(y) - R
    if x0 < 0 or y0 < 0 or x0 + 2 * R >= W or y0 + 2 * R >= H:
        return None
    return band(gray[y0:y0 + 2 * R, x0:x0 + 2 * R])


def best_near(gray, mk, px, py, win):
    """Best appearance match within `win` px, reported with its blob reading."""
    H, W = gray.shape
    cand = None
    step = 1 if win <= 10 else 2
    for dy in range(-win, win + 1, step):
        for dx in range(-win, win + 1, step):
            x, y = int(px) + dx, int(py) + dy
            if x - R < 0 or y - R < 0 or x + R >= W or y + R >= H:
                continue
            t = gray[y - R:y + R, x - R:x + R]
            s = mk.score(band(t))
            if cand is None or s > cand[2]:
                cand = (x, y, s)
    if cand is None:
        return None
    pe = peak_and_extent(gray, cand[0], cand[1], 9)
    return (cand[0], cand[1], cand[2], pe)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('spots_in')
    ap.add_argument('spots_out')
    ap.add_argument('--strict', action='store_true',
                    help='hold the walk to the mark\'s own score and blob statistics '
                         'instead of letting the eraser judge each frame')
    ap.add_argument('--max-miss', type=int, default=20,
                    help='frames a run may go unseen before it is closed')
    ap.add_argument('--max-gap', type=int, default=30,
                    help='longest hole between two runs of the same mark to bridge')
    ap.add_argument('--max-gap-px', type=float, default=80.0,
                    help='how far the mark may have moved across a bridged gap')
    ap.add_argument('--max-run', type=int, default=400,
                    help='frames a walk may add beyond its confirmed run')
    a = ap.parse_args()

    seed = {int(k): [tuple(p) for p in v]
            for k, v in json.load(open(a.spots_in)).items()}
    if not seed:
        json.dump({}, open(a.spots_out, 'w'))
        print(json.dumps({'video': os.path.basename(a.video), 'seeded': 0}))
        return

    cap = cv2.VideoCapture(a.video)
    grays, frames = [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        grays.append(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
        frames += 1
    cap.release()
    if not grays:
        sys.exit('could not read %s' % a.video)

    cuts = cut_frames(list(enumerate(grays)))

    # ---- the appearance model, from the confirmed frames only -------------------
    tiles, peaks, exts, levels = [], [], [], []
    for f in sorted(seed):
        if f >= len(grays):
            continue
        for (x, y) in seed[f]:
            t = tile_at(grays[f], x, y)
            if t is None:
                continue
            pe = peak_and_extent(grays[f], x, y, 9)
            if pe is None:
                continue
            lv = annulus_level(grays[f], x, y)
            if lv is None:
                continue
            tiles.append(t)
            peaks.append(pe[2])
            exts.append(pe[3])
            levels.append(lv)
    if len(tiles) < 3:
        json.dump({str(k): [list(p) for p in v] for k, v in seed.items()},
                  open(a.spots_out, 'w'))
        print(json.dumps({'video': os.path.basename(a.video), 'seeded': len(seed),
                          'added': 0, 'why': 'too few clean confirmations to model'}))
        return
    mk = Mark(tiles, peaks, exts)
    # Sharpen: some seeded positions are coasted or bridged and never sat on the mark,
    # and averaging those into the template blurs it. Drop the worst quarter and rebuild
    # from what agrees.
    sc = [mk.score(t) for t in tiles]
    keep = [i for i, v in enumerate(sc) if v >= sorted(sc)[len(sc) // 4]]
    if len(keep) >= 3:
        mk = Mark([tiles[i] for i in keep], [peaks[i] for i in keep],
                  [exts[i] for i in keep])
        tiles = [tiles[i] for i in keep]
        levels = [levels[i] for i in keep]
    # how well the model matches the frames it was built from: the continuation bar is
    # the mark's own worst showing, so a mark that is faint by nature is not held to a
    # bright mark's standard
    own = sorted(mk.score(t) for t in tiles)
    # Low on purpose. The score's job inside an anchored 12 px window is to say "still
    # something here", not to identify the mark -- the blob tests and the window do that.
    # Held at 0.55 of the mark's own tenth percentile, 7549727642426101022 stopped at f50
    # on a score decaying from 509 to 353 while the sparkle is plainly on screen through
    # f62: she is walking away and the mark is getting smaller, which is not the mark
    # leaving.
    mk.score_bar = max(8.0, 0.30 * own[len(own) // 10])
    if not a.strict:
        # Over-tracking is cheap and under-tracking is not. erase() already refuses a
        # spot where nothing mark-shaped stands up under a top-hat and returns the frame
        # untouched, so a tracked frame with no mark on it costs nothing, while a frame
        # the tracker declined to reach costs a logo on screen. Let the eraser be the
        # judge of what is a mark; the tracker's job is only to keep the window over the
        # right piece of cloth.
        mk.score_bar = 0.0
        mk.peak_bar = 0.0
        mk.ext_cap = 1e9
    mk.bg_lo = min(levels) - 55.0
    mk.bg_hi = max(levels) + 55.0

    out = {f: list(v) for f, v in seed.items()}
    added = 0
    stats = {'run_fwd': 0, 'run_back': 0, 'stop_cut': 0, 'stop_miss': 0,
             'stop_size': 0, 'stop_offcloth': 0, 'stop_cap': 0,
             'gap_filled': 0, 'gap_cut': 0, 'gap_far': 0}

    def walk(f0, x0, y0, direction):
        """Carry the mark from a confirmed frame until the evidence runs out."""
        nonlocal added
        x, y = float(x0), float(y0)
        vx = vy = 0.0
        miss = 0
        f = f0 + direction
        steps = 0
        while 0 <= f < len(grays):
            steps += 1
            if steps > a.max_run:
                stats['stop_cap'] += 1
                return
            if (f if direction > 0 else f + 1) in cuts:
                stats['stop_cut'] += 1
                return
            # The window shrinks as the mark goes unseen: widening finds the next
            # brightest thing, never a mark that has gone. It starts at 12 rather than
            # 9 because the seed position is the PAINTER's, which can sit 14 px off the
            # mark after a coast, and because a mark on a turning hip crosses 10 px in a
            # frame -- at 9 the very first step of every walk missed and the run died
            # before it began.
            win = max(4, 12 - 2 * miss)
            r = best_near(grays[f], mk, x + vx * direction, y + vy * direction, win)
            ok = False
            if r is not None and r[2] >= mk.score_bar and r[3] is not None:
                if r[3][2] >= mk.peak_bar and r[3][3] <= mk.ext_cap:
                    lv = annulus_level(grays[f], r[0], r[1])
                    if lv is not None and mk.bg_lo <= lv <= mk.bg_hi:
                        ok = True
                    else:
                        # count it as a frame unseen, not as the end: a mark crossing a
                        # waistband passes over skin for two frames and comes back
                        stats['stop_offcloth'] += 1
                elif r[3][3] > mk.ext_cap:
                    stats['stop_size'] += 1
            if ok:
                nvx, nvy = (r[0] - x) * direction, (r[1] - y) * direction
                vx, vy = 0.5 * vx + 0.5 * nvx, 0.5 * vy + 0.5 * nvy
                x, y = float(r[0]), float(r[1])
                lst = out.setdefault(f, [])
                if not any((x - u) ** 2 + (y - v) ** 2 < 36 for u, v in lst):
                    lst.append((int(x), int(y)))
                    added += 1
                    stats['run_fwd' if direction > 0 else 'run_back'] += 1
                miss = 0
            else:
                miss += 1
                if miss > a.max_miss:
                    stats['stop_miss'] += 1
                    return
            f += direction

    conf = sorted(seed)
    runs = []
    start = prev = conf[0]
    for f in conf[1:]:
        if f - prev > 1:
            runs.append((start, prev))
            start = f
        prev = f
    runs.append((start, prev))
    for (s, e) in runs:
        walk(e, seed[e][0][0], seed[e][0][1], +1)
        walk(s, seed[s][0][0], seed[s][0][1], -1)

    # ---- bridge the gaps between runs of the same mark -------------------------
    # A walk stops when the mark goes behind a leg or out of the light, and starts again
    # when it comes back -- two runs with a hole between them. The verifier caught the
    # hole: at f374 and f375 of 7701010234139217183 the mark is on screen and the render
    # is untouched, sitting in a nine-frame gap between a run that ends at f366 and one
    # that starts at f376, with no cut anywhere between them. There is no re-acquisition
    # in this tracker on purpose -- searching the frame for a mark finds something better
    # than the mark on most videos -- but a gap bounded by the SAME mark at both ends is
    # not a search. Both ends are known, so interpolate across and let the eraser judge
    # each frame, which is what it does on every other frame anyway.
    fr = sorted(out)
    spans = []
    st = pv = fr[0]
    for f in fr[1:]:
        if f - pv > 1:
            spans.append((st, pv)); st = f
        pv = f
    spans.append((st, pv))
    for (a0, b0), (a1, b1) in zip(spans, spans[1:]):
        gap = a1 - b0 - 1
        if gap <= 0 or gap > a.max_gap:
            continue
        if any(b0 < c <= a1 for c in cuts):
            stats['gap_cut'] += 1
            continue
        x0, y0 = out[b0][0]
        x1, y1 = out[a1][0]
        if (x1 - x0) ** 2 + (y1 - y0) ** 2 > a.max_gap_px ** 2:
            stats['gap_far'] += 1
            continue
        for k in range(1, gap + 1):
            t = k / float(gap + 1)
            out.setdefault(b0 + k, []).append(
                (int(round(x0 + t * (x1 - x0))), int(round(y0 + t * (y1 - y0)))))
            added += 1
            stats['gap_filled'] += 1

    # ---- put wrong points right, before anything is painted --------------------
    # Up to here every point the walk produced is kept as given, and two kinds of wrong
    # point get through: a seed the sweep's own chain placed off the mark (f8 of
    # 7618978136344104205, a +9 px jump between two frames one pixel apart) and a step
    # the walk took onto the wrong bright thing. Both are isolated -- the frames either
    # side are right -- which is exactly what a median over five frames removes, while
    # leaving real motion untouched. Nothing is moved toward contrast here: see the
    # note in mark_gate on the snap that was tried and measured out.
    moved = 0
    sm = {}
    for ch in MG.chains(out, cuts):
        for (f, x, y) in MG.smooth(ch):
            sm.setdefault(f, []).append((int(x), int(y)))
    for f, pts in sm.items():
        was = set(map(tuple, out.get(f, [])))
        moved += sum(1 for p in pts if p not in was)
    out = sm
    stats['path_moved'] = moved

    # How much each emitted point actually looks like the mark, for the painter to
    # judge. Written beside the spots rather than inside them so that every existing
    # reader of a spots file keeps working.
    nc = {}
    for f, pts in out.items():
        if f >= len(grays):
            continue
        for (x, y) in pts:
            t = tile_at(grays[f], x, y)
            nc['%d:%d:%d' % (f, x, y)] = round(mk.ncc(t), 4) if t is not None else 0.0
    json.dump(nc, open(os.path.splitext(a.spots_out)[0] + '.ncc.json', 'w'))

    json.dump({str(k): [list(p) for p in sorted(set(map(tuple, v)))]
               for k, v in sorted(out.items())}, open(a.spots_out, 'w'))
    print(json.dumps({'video': os.path.basename(a.video)[:-4], 'frames': frames,
                      'cuts': len(cuts), 'seeded_frames': len(seed),
                      'final_frames': len(out), 'added': added,
                      'score_bar': round(mk.score_bar, 3),
                      'peak_bar': round(mk.peak_bar, 1),
                      'ext_cap': round(mk.ext_cap, 1), **stats}))


if __name__ == '__main__':
    main()
