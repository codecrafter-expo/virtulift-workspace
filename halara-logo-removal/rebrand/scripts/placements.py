"""Where to stamp the new printing, per frame, from the wordmark's own ink.

Four ways of finding the tag were tried before this one and each failed:

  colour-segmenting the card      stops at the blown-out highlight, or runs on
                                  into the creator's sage sweatshirt
  growing the mask into pale      merges card and sweatshirt; printed the new
                                  name on her chest
  ECC-tracking the card           locked onto the dark legging strip beside the
                                  tag and reported cc 0.94-0.96 while wrong
  template-matching the wordmark  scores 0.68-0.85 on every frame in the video,
                                  because the template is mostly flat green and
                                  correlates with any smooth region

The signal that does work is the OCR pass: RapidOCR read "Halara" on 209 frames
at 0.97-0.99 confidence with tight boxes. That is semantic rather than
correlative - it is not reporting "something here resembles the template", it is
reporting "these glyphs spell the brand" - which is why it does not produce the
confident-but-wrong answers the other four did.

So take the OCR box as the region of interest and measure the oriented rect of
the white ink inside it. That gives centre, size AND rotation per frame, with no
template and no tracking. Gaps of a few frames, where motion blur defeated the
reader, are filled by interpolating between neighbours: the tag moves
continuously, so a short gap is a safe interpolation and a long one is the tag
genuinely leaving the shot.
"""
import sys, os, json, subprocess
import numpy as np, cv2

MAX_GAP = 14            # frames; longer than this and the tag has left the shot


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


ASPECT = 0.40      # wordmark height / width on the physical tag


def ink_rect(f, box):
    """Oriented rect of the white printing inside `box`: (cx, cy, w, h, angle).

    Hue, not saturation, decides what counts as card: under the ring light the
    card keeps its green hue (around 60-66) while its saturation collapses to
    about 13, so a saturation test loses exactly the frames that need help.

    The angle comes from PCA on the ink pixels rather than from minAreaRect. A
    line of text has an unambiguous principal axis, whereas minAreaRect on a
    roughly square blob returns whichever side it likes and then needs a
    long-axis swap that flips between 0 and 90 from one frame to the next.

    The height is NOT measured. It is a fixed property of the printed tag
    (h/w = 0.40, the p25 of the OCR boxes, i.e. the value where the text is
    unrotated), so deriving it removes a noisy measurement that was picking up
    the figure glyph below the word and inflating h by half as much again.
    """
    h, w = f.shape[:2]
    x0, y0, x1, y1 = box
    pad = 4
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(w, x1 + pad), min(h, y1 + pad)
    if x1 - x0 < 10 or y1 - y0 < 8:
        return None
    sub = f[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    card = (H >= 42) & (H <= 88)
    if card.mean() < 0.25:
        return None
    base = float(np.median(V[card])) if card.any() else float(np.median(V))
    ink = (V > base + 18) & (S < 90)
    ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    keep = np.zeros_like(ink)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 25:
            keep[lab == i] = 1
    pts = cv2.findNonZero(keep)
    if pts is None or len(pts) < 40:
        return None
    p = pts.reshape(-1, 2).astype(np.float64)
    mean = p.mean(axis=0)
    u, s, vt = np.linalg.svd(p - mean, full_matrices=False)
    axis = vt[0]
    ang = float(np.degrees(np.arctan2(axis[1], axis[0])))
    ang = ((ang + 90) % 180) - 90            # text direction, folded to -90..90
    along = (p - mean) @ axis
    rw = float(along.max() - along.min())
    if rw < 12:
        return None
    return (mean[0] + x0, mean[1] + y0, rw, rw * ASPECT, ang)


def main():
    vid, ocr_p, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    ocr = json.load(open(ocr_p))["hits"]
    W, H, N = probe(vid)
    want = {int(k) for k in ocr}

    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                          bufsize=W * H * 3 * 8)
    n3 = W * H * 3
    i = 0
    meas = {}
    mx = max(want)
    while i <= mx:
        b = pr.stdout.read(n3)
        if len(b) < n3:
            break
        if i in want:
            f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
            r = ink_rect(f, ocr[str(i)][0]["box"])
            if r is not None:
                meas[i] = r
        i += 1
    pr.stdout.close()
    pr.wait()
    print(f"OCR frames {len(want)}, ink rect measured on {len(meas)}")

    ks = sorted(meas)
    # smooth size and angle over time; centres are left alone so the stamp tracks
    # the tag exactly rather than lagging it
    def smooth(idx, j, k=5):
        lo = max(0, idx - k // 2)
        vals = [meas[x][j] for x in ks[lo:lo + k]]
        return float(np.median(vals))

    sm = {}
    for idx, n in enumerate(ks):
        cx, cy, rw, rh, ang = meas[n]
        # Unwrap against the running median so a word at +89 and the same word at
        # -89 are not averaged into 0. Only the width is smoothed; the height
        # follows from it, and the centre is left alone so the stamp tracks the
        # tag exactly instead of lagging it.
        neigh = [meas[x][4] for x in ks[max(0, idx - 2):idx + 3]]
        ref = float(np.median(neigh))
        a = ang
        while a - ref > 90:
            a -= 180
        while ref - a > 90:
            a += 180
        wv = smooth(idx, 2)
        sm[n] = dict(cx=round(cx, 1), cy=round(cy, 1), w=round(wv, 1),
                     h=round(wv * ASPECT, 1), angle=round(a, 2), src="ocr")

    # Frames where OCR read the brand but the ink measurement failed would
    # otherwise get no stamp at all, and those are exactly the four frames that
    # survived into the first render. Fall back to the OCR box itself: its
    # centre is reliable, its width over-reads when the text is rotated (the box
    # is axis-aligned), so correct it by the neighbouring angle and take the
    # angle from the neighbours too.
    rescued = 0
    for n in sorted(want - set(sm)):
        box = ocr[str(n)][0]["box"]
        near = [sm[x] for x in ks if abs(x - n) <= 25]
        if not near:
            continue
        ang = float(np.median([v["angle"] for v in near]))
        bw = box[2] - box[0]
        bh = box[3] - box[1]
        th = abs(np.radians(ang))
        # undo the axis-aligned box's inflation: W_box = w*cos + h*sin, h = w*ASPECT
        wv = bw / max(np.cos(th) + ASPECT * np.sin(th), 0.35)
        wv = float(np.clip(wv, 0.6 * np.median([v["w"] for v in near]),
                           1.6 * np.median([v["w"] for v in near])))
        sm[n] = dict(cx=round((box[0] + box[2]) / 2, 1), cy=round((box[1] + box[3]) / 2, 1),
                     w=round(wv, 1), h=round(wv * ASPECT, 1), angle=round(ang, 2),
                     src="ocrbox")
        rescued += 1
    if rescued:
        ks = sorted(sm)
        print(f"rescued {rescued} frames from the OCR box where the ink measurement failed")

    # fill short gaps: the tag moves continuously, so interpolation is safe there
    out = dict(sm)
    filled = 0
    for a, b in zip(ks, ks[1:]):
        g = b - a
        if 1 < g <= MAX_GAP:
            A, B = sm[a], sm[b]
            for j in range(1, g):
                t = j / g
                out[a + j] = {k: round(A[k] + (B[k] - A[k]) * t, 2)
                              for k in ("cx", "cy", "w", "h", "angle")}
                out[a + j]["src"] = "interp"
                filled += 1
    print(f"filled {filled} frames across gaps of {MAX_GAP} or fewer")

    res = {str(k): v for k, v in sorted(out.items())}
    json.dump(res, open(outp, "w"), indent=0)
    ang = np.array([v["angle"] for v in res.values()])
    wid = np.array([v["w"] for v in res.values()])
    print(f"placements {len(res)} of {N} frames; width {wid.min():.0f}-{wid.max():.0f}px, "
          f"angle {ang.min():.0f}..{ang.max():.0f} deg")
    print("-> " + outp)


if __name__ == "__main__":
    main()
