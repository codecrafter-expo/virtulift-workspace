"""Follow a wordmark that moves, and emit the keyframes the renderer expects.

Three marks in this batch are printed on something that moves through the shot -
a waistband turning, a leaflet being held up, a garment lifted to camera. A
single box drawn around everywhere the mark goes would cover a quarter of the
frame for most of its length while sitting off the mark on almost every
individual frame: too much damage and still a miss.

seedtrack.py already follows a mark from one sighting, but it paints a disc, and
a disc big enough to bury 'Halara' buries a lot of fabric with it. This keeps
the mark's own shape: the seed box is the template, each next frame is searched
in a window around the last position, and the template is allowed to drift
slowly so it survives the mark rotating and going soft.

Two things the search alone will not give:
  - it will happily lock onto whatever is nearest once the mark leaves frame,
    so the run stops after several frames below a match floor rather than
    following a seam to the edge of the video;
  - a template that drifts every frame eventually becomes a picture of the
    background, so drift is slow and only applied on a good match.

Output is keyframes, which render3.py interpolates between, so the stored plan
stays small and readable instead of carrying a box per frame.

Usage: movemask.py VIDEO OUT.json F_SEED X0 Y0 X1 Y1 F_LO F_HI [label]
"""
import os, sys, json, subprocess
import numpy as np, cv2

SEARCH = 34           # how far the mark may move between frames
FLOOR = 0.34          # below this the match against the drifting template fails
ANCHOR = 0.42         # ...and it must still resemble the ORIGINAL sighting
FLAT = 11.0           # a region this smooth cannot contain a wordmark
PATIENCE = 6          # consecutive bad frames before the run stops
DRIFT = 0.12          # how fast the template is allowed to follow the mark
KEYEVERY = 3          # keyframe spacing; render3 interpolates the rest
GROW = 4              # pad the emitted box, the mark softens at the edges


def probe(p):
    s = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def read_range(path, lo, hi, w, h):
    """Frames lo..hi inclusive, in order."""
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 8)
    n = w * h * 3
    out, i = {}, 0
    while i <= hi:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i >= lo:
            out[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    dec.stdout.close(); dec.kill()
    return out


def gray(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)


def ncc(a, b):
    """Correlation of two equal-sized patches, 0 when either is flat."""
    if a.shape != b.shape or a.size == 0:
        return 0.0
    a = a - a.mean(); b = b - b.mean()
    d = float(np.sqrt((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 1e-6 else 0.0


def walk(frames, order, seed_box, tmpl, w, h):
    """Follow the template through `order`. Returns {frame: box}.

    Three tests, not one. The drifting template says "this looks like what I saw
    last frame", which on its own will walk off a mark and onto the fabric beside
    it one frame at a time - rank 65's first run claimed all 161 frames when the
    mark is on screen for about forty, having locked onto a flat red sleeve. So
    the patch must also still resemble the ORIGINAL sighting, and must not be
    flat: a smooth region cannot hold a wordmark however well it correlates.
    """
    anchor = tmpl.copy()
    bw = seed_box[2] - seed_box[0]
    bh = seed_box[3] - seed_box[1]
    pos = [seed_box[0], seed_box[1]]
    got, bad = {}, 0
    for fi in order:
        f = frames.get(fi)
        if f is None:
            break
        sx0 = int(max(0, pos[0] - SEARCH))
        sy0 = int(max(0, pos[1] - SEARCH))
        sx1 = int(min(w, pos[0] + bw + SEARCH))
        sy1 = int(min(h, pos[1] + bh + SEARCH))
        win = gray(f[sy0:sy1, sx0:sx1])
        if win.shape[0] < bh + 2 or win.shape[1] < bw + 2:
            break
        res = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        cand = [sx0 + loc[0], sy0 + loc[1]]
        patch = gray(f[int(cand[1]):int(cand[1]) + bh, int(cand[0]):int(cand[0]) + bw])
        if mx < FLOOR or patch.std() < FLAT or ncc(patch, anchor) < ANCHOR:
            bad += 1
            if bad >= PATIENCE:
                break
            continue
        bad = 0
        pos = cand
        got[fi] = [int(pos[0]), int(pos[1]), int(pos[0] + bw), int(pos[1] + bh)]
        if patch.shape == tmpl.shape:
            tmpl = (1 - DRIFT) * tmpl + DRIFT * patch
    return got


def main(path, outp, fseed, box, lo, hi, label=""):
    w, h, N = probe(path)
    hi = min(hi, (N - 1) if N else hi)
    frames = read_range(path, max(0, lo), hi, w, h)
    if fseed not in frames:
        print("seed frame %d not decoded" % fseed)
        return None
    x0, y0, x1, y1 = [int(v) for v in box]
    tmpl = gray(frames[fseed][y0:y1, x0:x1])
    if tmpl.size == 0:
        print("empty seed box")
        return None

    fwd = walk(frames, [f for f in range(fseed, hi + 1)], [x0, y0, x1, y1], tmpl.copy(), w, h)
    back = walk(frames, [f for f in range(fseed, max(0, lo) - 1, -1)], [x0, y0, x1, y1],
                tmpl.copy(), w, h)
    allf = dict(back); allf.update(fwd)
    if not allf:
        print("tracked nothing")
        return None

    fs = sorted(allf)
    keys = [f for f in fs if (f - fs[0]) % KEYEVERY == 0]
    if fs[-1] not in keys:
        keys.append(fs[-1])
    kf = [{"f": f,
           "box": [max(0, allf[f][0] - GROW), max(0, allf[f][1] - GROW),
                   min(w, allf[f][2] + GROW), min(h, allf[f][3] + GROW)]}
          for f in keys]
    rec = {"mode": "inpaint", "keyframes": kf, "hold": 2,
           "f0": fs[0], "f1": fs[-1], "seed_frame": fseed, "seed_box": [x0, y0, x1, y1],
           "label": label,
           "why": "wordmark printed on something that moves; tracked frame to frame "
                  "because one box over the whole path would cover the shot and still "
                  "miss the mark on most frames"}
    json.dump(rec, open(outp, "w"), indent=1)
    span = fs[-1] - fs[0] + 1
    print("%s: tracked f%d-%d (%d of %d frames held the mark), %d keyframes -> %s"
          % (label or os.path.basename(path), fs[0], fs[-1], len(fs), span, len(kf), outp))
    return rec


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]),
         [int(v) for v in sys.argv[4:8]], int(sys.argv[8]), int(sys.argv[9]),
         sys.argv[10] if len(sys.argv) > 10 else "")
