"""Erase the garment glyph frame by frame, and leave no trace that anything was erased.

Two things give a patch away on video. The first is a smooth fill: stretch fabric under
phone compression carries grain, and an inpainted disc that carries none reads as a
plastic smear even when the colour is perfect. So the fill gets noise matched to a ring
of real fabric around it, re-rolled every frame, because real grain changes every frame.
The second is flicker: a patch that jumps or pulses draws the eye straight to it. So the
mark is tracked in EVERY frame -- in a small search window around where it was last --
rather than sampled and interpolated, and the mask is feathered so no edge appears.

Audio is copied untouched. Video is re-encoded because a picture edit must be, at a
quality high enough that the re-encode is not itself the visible change.
"""
import cv2, numpy as np, os, sys, json, argparse, subprocess, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fabric_feat import fabric_frac

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = np.load(os.path.join(HERE, 'sparkle_template.npy'))
TG = cv2.cvtColor(TPL, cv2.COLOR_BGR2GRAY).astype(np.float32)

SEARCH = 46        # px around the last position to look in
MASK_R = 18        # erase radius
FEATHER = 7        # px of soft edge
COAST = 10         # frames the track may be lost before it is dropped
MIN_PEAK = 20.0


NCC_ACQUIRE = 0.40     # to START following a mark (only at a reviewed track position)
NCC_KEEP = 0.32        # to keep following one already being followed
MAX_INTERP = 45        # frames a confirmed mark may be interpolated across
EDGE_COAST = 6         # frames to keep erasing past the last confirmation
FABRIC_MIN = 0.40      # the mark is printed ON the garment, so its surround must BE garment


def find_in_window(img, cx, cy, keep=NCC_KEEP):
    """Best glyph candidate near (cx,cy). Returns (x,y,score) or None.

    Brightness alone is not enough to follow: when the mark leaves frame the window
    still contains SOMETHING bright, and the first render duly inpainted a knuckle and
    a trainer. So a candidate has to match the glyph template to be followed at all --
    otherwise it counts as a miss and the track is allowed to die.
    """
    H, W = img.shape[:2]
    x0, y0 = max(0, cx - SEARCH), max(0, cy - SEARCH)
    x1, y1 = min(W, cx + SEARCH), min(H, cy + SEARCH)
    if x1 - x0 < 16 or y1 - y0 < 16:
        return None
    win = img[y0:y1, x0:x1]
    g = cv2.cvtColor(win, cv2.COLOR_BGR2GRAY)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    th = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k), (0, 0), 1.0)
    _, mv, _, ml = cv2.minMaxLoc(th)
    if mv < MIN_PEAK:
        return None
    px, py = x0 + ml[0], y0 + ml[1]
    R = 22
    pa = cv2.cvtColor(img[max(0, py - R):py + R, max(0, px - R):px + R],
                      cv2.COLOR_BGR2GRAY).astype(np.float32)
    best = 0.0
    for s in (0.6, 0.8, 1.0, 1.3, 1.7):
        kk = int(TG.shape[0] * s)
        if kk < 7 or kk >= min(pa.shape[:2]):
            continue
        r = cv2.matchTemplate(pa, cv2.resize(TG, (kk, kk)), cv2.TM_CCOEFF_NORMED)
        best = max(best, float(r.max()))
    if best < keep:
        return None
    # Template score alone put the patch on fingernails, a thumb and a trainer: a bright
    # specular blob scores like a small bright glyph. The mark is PRINTED on the garment,
    # so whatever surrounds it has to be garment -- one large, evenly coloured surface.
    frac, _ = fabric_frac(img, px, py)
    if frac < FABRIC_MIN:
        return None
    return (px, py, best)


def blob_radius(img, x, y):
    """How big the bright mark actually is here, so the disc covers all of it.

    A fixed radius is wrong: when the fabric swings the mark smears across more pixels
    than when it is still, and the first renders left a crescent of it behind on exactly
    those frames."""
    H, W = img.shape[:2]
    R = 34
    y0, y1 = max(0, y - R), min(H, y + R)
    x0, x1 = max(0, x - R), min(W, x + R)
    g = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    if g.size == 0:
        return MASK_R
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, k)
    pk = float(th.max())
    if pk < 8:
        return MASK_R
    ys, xs = np.where(th >= pk * 0.38)
    if len(xs) < 3:
        return MASK_R
    d = np.sqrt((xs - (x - x0)) ** 2.0 + (ys - (y - y0)) ** 2.0)
    r = float(np.percentile(d, 92)) + 5.0
    # 32 was far too generous: on a ~12 px mark it produced a 32 px disc that swallowed
    # the waistband, which both enlarged the visible patch and poisoned the ring stats.
    return int(np.clip(r, MASK_R, 22))


def erase(img, x, y, rng):
    """Replace the mark with fabric synthesised from the fabric touching it.

    Three things had to be true at once, and each was learned from a render that failed:

    1. Nothing may be propagated inward. TELEA pulls structure from the mask boundary,
       so near a waistband it paints a bright wedge into the leggings: the logo goes and
       an obvious pale cone takes its place.
    2. Only the mark may be painted. A blind disc at the edge of the garment spills onto
       the wall behind her and fills it with fabric colour, so the leggings grow a bulge.
    3. The fabric must be sampled NEXT TO the mark, not from a wide ring. At a garment
       edge a wide ring is half black leggings and half white wall; fit a colour to that
       and you get a grey disc painted over her hip -- which is what the wide ring did.

    So: find the blob that actually deviates from its local background, take the fabric
    in a narrow collar around THAT blob, fit a gradient through it, and lay it down only
    where the blob is.
    """
    H, W = img.shape[:2]
    P = 34
    y0, y1 = max(0, y - P), min(H, y + P)
    x0, x1 = max(0, x - P), min(W, x + P)
    win = img[y0:y1, x0:x1].astype(np.float32)
    if win.size == 0 or min(win.shape[:2]) < 12:
        return img
    wh, ww = win.shape[:2]
    cy, cx = y - y0, x - x0
    yy, xx = np.mgrid[0:wh, 0:ww].astype(np.float32)
    dy, dx = yy - cy, xx - cx
    rad = np.sqrt(dy * dy + dx * dx)
    W3 = np.array([0.114, 0.587, 0.299], np.float32)
    gray = win @ W3

    # the mark stands out from the fabric it sits on; a median over ~19 px is that fabric
    bg = cv2.medianBlur(gray.astype(np.uint8), 19).astype(np.float32)
    diff = np.abs(gray - bg)
    out_r = rad > 18
    noise_lvl = float(np.median(diff[out_r])) if out_r.any() else 4.0
    tol = max(3.0 * (noise_lvl + 1e-6), 10.0)
    # 17 px was too tight. Held up to camera, or caught mid-turn, the mark smears to
    # 30 px across; a search that stops at 17 clips it and leaves the ends on screen.
    # Escalate the threshold until the mark separates from whatever it is touching.
    # At one frame the mark sits against bright hair and the two fuse into a single
    # 663 px blob that reaches the rim; the rule "touches the rim means background"
    # then threw the MARK away and the patch landed on a stray pixel, leaving the logo
    # on screen. The mark is brighter than the clutter, so raising the bar splits them.
    rim = rad >= 25.0
    sel = np.zeros((wh, ww), np.uint8)
    for mult in (1.0, 1.5, 2.1, 2.9, 3.8):
        dv = ((diff > tol * mult) & (rad <= 26)).astype(np.uint8)
        dv = cv2.morphologyEx(dv, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        n, lab = cv2.connectedComponents(dv)
        if n <= 1:
            break
        best, bestd = 0, 1e9
        for k in range(1, n):
            comp = lab == k
            if (comp & rim).any():
                continue
            cys, cxs = np.where(comp)
            dd = float(np.sqrt(((cys - cy) ** 2 + (cxs - cx) ** 2).min()))
            if dd < bestd:
                bestd, best = dd, k
        if best and bestd <= 11.0 and (lab == best).sum() >= 6:
            sel = (lab == best).astype(np.uint8)
            break
    if sel.sum() == 0:
        # still fused: take the part of the centre blob that is near the centre, so the
        # mark is covered without painting over the hair it is lying against
        dv = ((diff > tol * 2.1) & (rad <= 18)).astype(np.uint8)
        n, lab = cv2.connectedComponents(dv)
        hit = lab[int(round(cy)), int(round(cx))]
        if hit == 0:
            ys_, xs_ = np.where(dv > 0)
            if len(ys_):
                j = int(np.argmin((ys_ - cy) ** 2 + (xs_ - cx) ** 2))
                hit = lab[ys_[j], xs_[j]]
        if hit:
            sel = ((lab == hit) & (rad <= 15.0)).astype(np.uint8)
    if sel.sum() == 0:
        sel = (rad <= 9.0).astype(np.uint8)

    sel = cv2.dilate(sel, np.ones((3, 3), np.uint8), iterations=2)
    # Always cover the core. On two frames the search latched onto a 6 px speck and the
    # patch came to 44 px where neighbouring frames needed 400, so the mark stayed on
    # screen at the exact position the detector had reported it. A small guaranteed disc
    # costs nothing on fabric and closes that gap.
    sel = ((sel > 0) | (rad <= 7.0)).astype(np.uint8)
    sb = sel > 0
    rb = float(np.sqrt(((np.where(sb)[0] - cy) ** 2 + (np.where(sb)[1] - cx) ** 2).max())) + 1.0

    # fabric in a narrow collar around the blob -- same material, same lighting
    collar = (rad > rb + 1.5) & (rad <= rb + 11.0)
    if collar.sum() < 40:
        collar = (rad > rb + 1.0) & (rad <= rb + 16.0)
    cp = win[collar]
    clum = cp @ W3
    med = float(np.median(clum))
    mad = float(np.median(np.abs(clum - med))) + 1e-6
    keep = np.abs(clum - med) <= 2.5 * mad
    if keep.sum() < 25:
        keep = np.ones(len(clum), bool)

    ry = dy[collar][keep]
    rx = dx[collar][keep]
    vals = cp[keep]
    A = np.stack([np.ones_like(rx), rx, ry], 1)
    try:
        coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    except np.linalg.LinAlgError:
        coef = np.stack([vals.mean(0), np.zeros(3, np.float32), np.zeros(3, np.float32)])
    plane = np.stack([np.ones_like(dx), dx, dy], -1) @ coef
    # never let the fit run away from the fabric it was measured on
    lo, hi = vals.min(0) - 12.0, vals.max(0) + 12.0
    plane = np.clip(plane, lo, hi)

    base = cv2.GaussianBlur(win, (0, 0), 2.0)
    resid = (win - base)[collar][keep]
    sigma = float(np.clip((float(np.std(resid)) if resid.size else 2.0) * 0.7, 0.5, 3.2))
    plane = plane + rng.normal(0.0, sigma, plane.shape).astype(np.float32)

    soft = cv2.GaussianBlur(sb.astype(np.float32), (0, 0), 1.8)
    if soft[sb].size:
        soft = np.clip(soft / max(float(soft[sb].min()), 1e-6), 0.0, 1.0)
    soft = soft[..., None]

    out = img.copy()
    out[y0:y1, x0:x1] = np.clip(win * (1.0 - soft) + plane * soft, 0, 255).astype(np.uint8)
    return out

def anchors(src, seeds, window=None, leash=None):
    """Pass 1: every frame where the mark is CONFIRMED by template match.

    Deliberately strict. A frame it cannot confirm is not evidence the mark is gone --
    it is usually motion blur or the fabric folding -- so pass 2 fills those in. Getting
    this wrong in the other direction is worse: a loose gate followed a knuckle.
    """
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        return {}, 0
    seed_at = {}
    for s in seeds:
        for f in range(int(s['f0']), int(s['f1']) + 1):
            seed_at.setdefault(f, (int(s['x']), int(s['y'])))
    w0, w1 = (window if window else (0, 10 ** 9))
    home = (seeds[0]['x'], seeds[0]['y']) if (leash and seeds) else None
    found, last, miss, fi = {}, None, 0, 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        hit = None
        if fi < w0 or fi > w1:
            fi += 1
            continue
        if last is not None:
            hit = find_in_window(img, last[0], last[1], NCC_KEEP)
        if hit is None and fi in seed_at:
            sx, sy = seed_at[fi]
            hit = find_in_window(img, sx, sy, NCC_ACQUIRE)
        # A leash keeps the track near where the mark was SEEN. Without one it walked
        # off onto a skirting board and a trainer, which are the strongest straight
        # bright edges in a room and pass every surround test a flat garment does.
        if hit and home is not None:
            if math.hypot(hit[0] - home[0], hit[1] - home[1]) > leash:
                hit = None
        if hit:
            found[fi] = (hit[0], hit[1])
            last, miss = (hit[0], hit[1]), 0
        elif last is not None:
            miss += 1
            if miss > MAX_INTERP:
                last, miss = None, 0
        fi += 1
    cap.release()
    return found, fi


def runs_of(found, max_gap=20):
    """Group confirmed frames into spans, so each can be judged on its own.

    One video can hold a true span and a false one -- the mark on the leggings early,
    a trainer's bright edge late -- and no score I have separates them reliably. So the
    spans get shown and accepted by eye rather than guessed at.
    """
    if not found:
        return []
    ks = sorted(found)
    out, cur = [], [ks[0]]
    for a, b in zip(ks, ks[1:]):
        if b - a <= max_gap:
            cur.append(b)
        else:
            out.append(cur); cur = [b]
    out.append(cur)
    return [{'f0': r[0], 'f1': r[-1], 'n': len(r)} for r in out]


def fill(found, total):
    """Pass 2 plan: a position for every frame the mark is physically present in.

    If it is confirmed at f10 and again at f26 it was on the garment at f18 too, however
    blurred -- so interpolate between confirmations instead of skipping. The first render
    skipped them and left the logo legible on exactly those frames.
    """
    if not found:
        return {}
    ks = sorted(found)
    plan = dict(found)
    for a, b in zip(ks, ks[1:]):
        gap = b - a
        if gap <= 1 or gap > MAX_INTERP:
            continue
        (xa, ya), (xb, yb) = found[a], found[b]
        for i in range(1, gap):
            t = i / float(gap)
            plan[a + i] = (int(round(xa + (xb - xa) * t)), int(round(ya + (yb - ya) * t)))
    for e in range(1, EDGE_COAST + 1):                     # a few frames either side
        if ks[0] - e >= 0:
            plan.setdefault(ks[0] - e, found[ks[0]])
        if ks[-1] + e < total:
            plan.setdefault(ks[-1] + e, found[ks[-1]])
    return plan


def process(src, dst, seeds, crf=16, preview=None, keep_runs=None, window=None, leash=None):
    found, total = anchors(src, seeds, window, leash)
    if keep_runs is not None:
        rs = runs_of(found)
        ok_f = set()
        for i, r in enumerate(rs):
            if i in keep_runs:
                ok_f.update(f for f in found if r['f0'] <= f <= r['f1'])
        found = {f: found[f] for f in ok_f}
    plan = fill(found, total)
    if not plan:
        return {'frames': total, 'edited': 0, 'confirmed': 0, 'note': 'nothing confirmed'}

    cap = cv2.VideoCapture(src)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    tmp = dst + '.video.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
           '-s', '%dx%d' % (W, H), '-r', '%.5f' % fps, '-i', '-',
           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf),
           '-pix_fmt', 'yuv420p', tmp]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    rng = np.random.default_rng(1234)
    edited, fi, shots = 0, 0, []
    want = sorted(plan)
    pick = set(want[::max(1, len(want) // 6)][:6])
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if fi in plan:
            x, y = plan[fi]
            if preview and fi in pick:
                shots.append((fi, img.copy(), x, y))
            img = erase(img, x, y, rng)
            edited += 1
        pipe.stdin.write(img.tobytes())
        fi += 1
    cap.release()
    pipe.stdin.close()
    pipe.wait()

    mux = ['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', src,
           '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'copy', '-c:a', 'copy',
           '-shortest', dst]
    subprocess.run(mux, check=False)
    if os.path.exists(tmp):
        os.remove(tmp)
    if preview and shots:
        tiles = []
        cap2 = cv2.VideoCapture(dst)
        for f, before, x, y in shots:
            cap2.set(cv2.CAP_PROP_POS_FRAMES, f)
            ok, after = cap2.read()
            if not ok:
                continue
            R = 60
            b = before[max(0, y - R):y + R, max(0, x - R):x + R]
            a = after[max(0, y - R):y + R, max(0, x - R):x + R]
            if b.size == 0 or a.size == 0:
                continue
            b = cv2.resize(b, (200, 200), interpolation=cv2.INTER_NEAREST)
            a = cv2.resize(a, (200, 200), interpolation=cv2.INTER_NEAREST)
            tag = 'f%d%s' % (f, '' if f in found else ' interp')
            cv2.putText(b, tag, (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1)
            cv2.putText(a, 'after', (4, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
            tiles.append(np.vstack([b, a]))
        cap2.release()
        if tiles:
            cv2.imwrite(preview, np.hstack(tiles))
    return {'frames': total, 'edited': edited, 'confirmed': len(found)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--tracks', required=True, help='glyph_track.json')
    ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--preview')
    ap.add_argument('--mask-r', type=int, default=15)
    ap.add_argument('--survey', help='write a sheet of one crop per confirmed run and stop')
    ap.add_argument('--runs', help='comma-separated run indices to erase (from --survey)')
    ap.add_argument('--window', help='f0:f1 -- only look inside this frame range')
    ap.add_argument('--leash', type=float, help='px the track may stray from the seed')
    a = ap.parse_args()
    vid = os.path.splitext(os.path.basename(a.video))[0]
    d = {r['video_id']: r for r in json.load(open(a.tracks))}
    r = d.get(vid) or {}
    seeds = [t for t in (r.get('tracks') or [])]
    if not seeds:
        print('no track for', vid)
        return
    globals()['MASK_R'] = a.mask_r
    win = None
    if a.window:
        p = a.window.split(':'); win = (int(p[0]), int(p[1]))
    if a.survey:
        found, total = anchors(a.video, seeds, win, a.leash)
        rs = runs_of(found)
        cap = cv2.VideoCapture(a.video)
        tiles = []
        for i, r in enumerate(rs):
            mid = (r['f0'] + r['f1']) // 2
            fr = min(sorted(found), key=lambda f: abs(f - mid))
            x, y = found[fr]
            cap.set(cv2.CAP_PROP_POS_FRAMES, fr)
            ok, img = cap.read()
            if not ok:
                continue
            R = 52
            c = cv2.resize(img[max(0, y - R):y + R, max(0, x - R):x + R], (170, 170),
                           interpolation=cv2.INTER_NEAREST)
            cv2.putText(c, '#%d f%d-%d' % (i, r['f0'], r['f1']), (3, 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
            cv2.putText(c, 'n=%d' % r['n'], (3, 164), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                        (0, 255, 255), 1)
            tiles.append(c)
        cap.release()
        if tiles:
            cv2.imwrite(a.survey, np.hstack(tiles))
        print(json.dumps({'video': vid, 'runs': rs}))
        return
    keep = None
    if a.runs:
        keep = set(int(z) for z in a.runs.split(',') if z.strip() != '')
    res = process(a.video, a.out, seeds, a.crf, a.preview, keep_runs=keep)
    print(vid, res)


if __name__ == '__main__':
    main()
