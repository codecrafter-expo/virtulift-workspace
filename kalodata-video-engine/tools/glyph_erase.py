"""Erase accepted glyph tracks across the WHOLE video.

The previous remover took a frame window, which is how a logo shipped: the window was
added to stop the tracker wandering, and it also stopped it looking. One video had the
mark at f60, f205 and f515 while the window only covered 440-580. There is no window
here. Accepted tracks come from a human looking at glyph_find.py's candidates, and every
frame they span is covered, with the mark re-located per frame and interpolated where it
cannot be matched.
"""
import cv2, numpy as np, os, sys, json, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyph_find as GF
import glyph_remove as GR

PAD = 10          # frames to cover either side of an accepted track
WIN = 60          # px around the predicted spot to re-locate in
KEEP = 0.34       # match needed to trust a per-frame relocation


def locate(img, cx, cy, win=WIN, keep=KEEP):
    H, W = img.shape[:2]
    x0, y0 = max(0, cx - win), max(0, cy - win)
    x1, y1 = min(W, cx + win), min(H, cy + win)
    sub = img[y0:y1, x0:x1]
    if sub.shape[0] < 20 or sub.shape[1] < 20:
        return None
    c = GF.dense(sub, thresh=keep, topn=1)
    if not c:
        return None
    return (x0 + c[0]['x'], y0 + c[0]['y'], c[0]['ncc'])


def plan_for(path, tracks):
    """frame -> [(x,y), ...], built PER TRACK.

    Merging every accepted track's points into one timeline and interpolating across it
    is wrong, and it left a logo on screen: two tracks are two different marks in two
    different places, so interpolating from one to the other walks the patch through the
    space between them and paints neither. Each track gets its own timeline; a frame
    covered by two tracks simply gets two erasures.
    """
    cap = cv2.VideoCapture(path)
    tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    cap.release()
    plan = {}
    for t in tracks:
        anc = {p['f']: (p['x'], p['y']) for p in t['pts']}
        ks = sorted(anc)
        if not ks:
            continue
        f0 = max(0, t['f0'] - PAD)
        f1 = min(tot - 1, t['f1'] + PAD)
        for fi in range(f0, f1 + 1):
            if fi in anc:
                pos = anc[fi] + (True,)
            else:
                prev = [k for k in ks if k <= fi]
                nxt = [k for k in ks if k >= fi]
                if prev and nxt and nxt[0] != prev[-1]:
                    a0, b0 = prev[-1], nxt[0]
                    r = (fi - a0) / float(b0 - a0)
                    (xa, ya), (xb, yb) = anc[a0], anc[b0]
                    pos = (int(xa + (xb - xa) * r), int(ya + (yb - ya) * r), False)
                else:
                    pos = (anc[prev[-1]] if prev else anc[nxt[0]]) + (False,)
            plan.setdefault(fi, []).append(pos)
    return plan, tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--find', required=True)
    ap.add_argument('--accept', required=True, help='comma-separated track indices')
    ap.add_argument('--crf', type=int, default=16)
    ap.add_argument('--mask-r', type=int, default=18)
    a = ap.parse_args()
    GR.MASK_R = a.mask_r
    d = json.load(open(a.find))
    idx = [int(z) for z in a.accept.split(',') if z.strip() != '']
    tracks = [d['tracks'][i] for i in idx if i < len(d['tracks'])]
    if not tracks:
        print('no accepted tracks'); return
    plan, tot = plan_for(a.video, tracks)
    cap = cv2.VideoCapture(a.video)
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    tmp = a.out + '.v.mp4'
    pipe = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo',
        '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '%.5f' % fps, '-i', '-',
        '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(a.crf),
        '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    rng = np.random.default_rng(1234)
    edited = relocated = 0
    fi = 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        for (px, py, anchor) in plan.get(fi, []):
            # An ANCHOR frame is one the detector actually matched the mark on, so its
            # position is known. Re-searching a 120 px window there is not a refinement,
            # it is a chance to be wrong: at f110 of 7706927397483875597 the mark sits
            # against bright hair, the search locked onto the hair, and the patch landed
            # 40 px away while the logo stayed on screen. Trust the anchor; relocate only
            # on the frames that were interpolated, where nothing was ever measured.
            if not anchor:
                hit = locate(img, px, py)
                if hit:
                    px, py = hit[0], hit[1]
                    relocated += 1
            img = GR.erase(img, px, py, rng)
            edited += 1
        pipe.stdin.write(img.tobytes())
        fi += 1
    cap.release(); pipe.stdin.close(); pipe.wait()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', a.video,
        '-map', '0:v:0', '-map', '1:a:0?', '-c:v', 'copy', '-c:a', 'copy',
        a.out], check=False)
    if os.path.exists(tmp):
        os.remove(tmp)
    print(json.dumps({'video': os.path.basename(a.video), 'frames': fi,
                      'edited': edited, 'relocated': relocated,
                      'tracks': idx}))


if __name__ == '__main__':
    main()
