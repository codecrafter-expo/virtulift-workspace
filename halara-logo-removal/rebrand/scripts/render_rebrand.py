"""Render the rebrand: new printing on the hang tag, old garment marks removed.

One decode and one encode, so the output is a single generation from the source.

Per frame:
  - frames inside a cut are dropped (the spoken brand name);
  - where the wordmark was located, the printed block is blanked and the
    Celeste L'Amour artwork is warped into its place;
  - the small figure marks on the garments are inpainted away, since a Celeste
    garment would not carry another brand mark and they are far too small to
    carry legible replacement artwork.

Audio is rebuilt from the source with the cut windows removed.
"""
import sys, os, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blockart

CAN = np.float32([[0, 0], [1, 0], [1, 1], [0, 1]])


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return (int(s["width"]), int(s["height"]), f"{num}/{den}", float(num) / float(den),
            int(s.get("nb_frames") or 0))


def rebuild(sub, m, iters=90):
    """Card colour field under the mask, as a harmonic extension of its border.

    Telea would redraw each stroke in smeared form, because the mask boundary is
    the letter edge; a near-uniform card wants its colour field restored instead.

    Seeding with the border median and relaxing with a few large blurs was the
    first attempt and left a visibly lighter rectangle: big kernels flatten the
    card's lighting gradient, so the patch no longer matched the card it sat in.
    Repeated small-kernel averaging with the known pixels re-anchored every pass
    converges to the harmonic solution instead, which reproduces a gradient
    exactly and leaves no edge.
    """
    src = sub.astype(np.float32)
    keep = ~m
    if keep.sum() < 40:
        return src
    ring = cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8), 2).astype(bool) & keep
    out = src.copy()
    out[m] = np.median(src[ring], axis=0) if ring.sum() >= 30 else np.median(src[keep], axis=0)
    for _ in range(iters):
        out = cv2.blur(out, (5, 5))
        out[keep] = src[keep]
    return out


def stamp(frame, quad, art, rng, protect=None):
    """Blank the printed block inside `quad` and warp `art` over it."""
    H, W = frame.shape[:2]
    CH, CW = art.shape[:2]
    x0 = max(0, int(np.floor(quad[:, 0].min())) - 20)
    y0 = max(0, int(np.floor(quad[:, 1].min())) - 20)
    x1 = min(W, int(np.ceil(quad[:, 0].max())) + 20)
    y1 = min(H, int(np.ceil(quad[:, 1].max())) + 20)
    if x1 - x0 < 12 or y1 - y0 < 12:
        return 0
    mask = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(mask, quad.astype(np.int32), 255)
    if protect is not None:
        mask = cv2.bitwise_and(mask, cv2.bitwise_not(protect))
    m = mask[y0:y1, x0:x1].astype(bool)
    if m.sum() < 40:
        return 0

    sub = frame[y0:y1, x0:x1]
    src = sub.astype(np.float32)
    card = rebuild(sub, m)
    if (~m).any():
        hp = src - cv2.GaussianBlur(src, (0, 0), 1.2)
        v = hp[~m]
        sg = float(np.clip(1.4826 * np.median(np.abs(v - np.median(v))), 0.3, 5.0))
        card = card + rng.normal(0, sg, card.shape) * m[..., None]

    M = cv2.getPerspectiveTransform(CAN, quad.astype(np.float32))
    Ms = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], np.float64) @ M
    S = np.array([[1.0 / CW, 0, 0], [0, 1.0 / CH, 0], [0, 0, 1]], np.float64)
    # Pre-filter before the warp. warpPerspective does NOT implement INTER_AREA -
    # it silently falls back - so shrinking a 560px canvas onto a ~120px block
    # point-samples it and tears the monogram's thin strokes into a dotted
    # outline. Blurring by the downscale factor first is the standard fix (the
    # same pre-filter text_lib applies before its remap).
    side = float(np.linalg.norm(quad[1] - quad[0]))
    shrink = CW / max(side, 1.0)
    src_art = art
    if shrink > 1.2:
        sg = 0.45 * shrink
        src_art = art.copy()
        for c in range(4):
            src_art[..., c] = cv2.GaussianBlur(art[..., c], (0, 0), sg)
    warped = cv2.warpPerspective(src_art, (Ms @ S).astype(np.float32), (x1 - x0, y1 - y0),
                                 flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    # No dilation here. Thickening the alpha in FRAME space speckled the
    # monogram: its strokes are only a few pixels wide after the warp, so a 3x3
    # dilate breaks them into a cloud of dots. Any weight the artwork needs is
    # added in canvas space, where there is resolution to spare.
    aa = warped[..., 3].astype(np.float32) / 255.0 * m.astype(np.float32)
    aa = cv2.GaussianBlur(aa, (0, 0), 0.8)

    # shade the new ink by the card brightness so it sits in the same light
    luma = cv2.GaussianBlur(cv2.cvtColor(np.clip(card, 0, 255).astype(np.uint8),
                                         cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 9)
    ref = float(np.median(luma[m])) if m.any() else 160.0
    shade = np.clip(luma / max(ref, 1.0), 0.55, 1.22)[..., None]
    ink = cv2.cvtColor(warped[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32) * shade

    out = card * (1 - aa[..., None]) + ink * aa[..., None]
    be = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)
    be = np.clip((be - 0.15) * 2.2, 0, 1)[..., None]
    frame[y0:y1, x0:x1] = np.clip(out * be + src * (1 - be), 0, 255).astype(np.uint8)
    return int(m.sum())


_F = {}


def feather(R):
    if R not in _F:
        n = 2 * R + 1
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.sqrt((yy - R) ** 2 + (xx - R) ** 2)
        _F[R] = np.clip((R - 0.5 - d) / 2.0, 0, 1).astype(np.float32)
    return _F[R]


def erase_mark(frame, cx, cy, R, rng):
    """Inpaint a small garment mark, grain matched on a thin annulus outside it."""
    h, w = frame.shape[:2]
    y0, y1, x0, x1 = cy - R, cy + R + 1, cx - R, cx + R + 1
    if y0 < 0 or x0 < 0 or y1 > h or x1 > w:
        return
    sub = frame[y0:y1, x0:x1]
    n = 2 * R + 1
    m = np.zeros((n, n), np.uint8)
    cv2.circle(m, (R, R), R - 1, 255, -1)
    filled = cv2.inpaint(sub, m, 7, cv2.INPAINT_TELEA)
    ann = np.zeros((n, n), np.uint8)
    cv2.circle(ann, (R, R), min(R - 1 + 5, R + 5), 255, -1)
    cv2.circle(ann, (R, R), R - 1, 0, -1)
    ext = ann.astype(bool)
    hp = sub.astype(np.float32) - cv2.GaussianBlur(sub.astype(np.float32), (0, 0), 1.2)
    if ext.any():
        v = hp[ext]
        sg = float(np.clip(1.4826 * np.median(np.abs(v - np.median(v))), 0.4, 6.0))
    else:
        sg = 2.0
    out = np.clip(filled.astype(np.float32) + rng.normal(0, sg, (n, n, 3)), 0, 255)
    a = feather(R)[..., None]
    frame[y0:y1, x0:x1] = (out * a + sub.astype(np.float32) * (1 - a)).astype(np.uint8)


def main():
    src, marks_p, roundels_p, mono_p, outp = sys.argv[1:6]
    cuts = json.loads(sys.argv[6]) if len(sys.argv) > 6 else []
    min_green = float(sys.argv[7]) if len(sys.argv) > 7 else 0.45
    min_score = float(sys.argv[8]) if len(sys.argv) > 8 else 0.38
    tpl_w = int(sys.argv[9]) if len(sys.argv) > 9 else 149
    tpl_h = int(sys.argv[10]) if len(sys.argv) > 10 else 63

    W, H, fps_s, fps, N = probe(src)
    marks = json.load(open(marks_p)) if marks_p and os.path.exists(marks_p) else {}
    rounds = json.load(open(roundels_p)) if roundels_p and os.path.exists(roundels_p) else {}
    art = blockart.build(560, int(560 * blockart.BH / blockart.BW), mono_p)
    rng = np.random.default_rng(1234)
    cuts = [tuple(c) for c in cuts]

    def dropped(i):
        return any(a <= i <= b for a, b in cuts)

    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE, bufsize=W * H * 3 * 8)
    enc = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", fps_s, "-i", "-", "-i", src]
    if cuts:
        parts, prev = [], 0.0
        for a, b in cuts:
            parts.append((prev, a / fps))
            prev = (b + 1) / fps
        parts.append((prev, None))
        fc, labels = [], []
        for i, (s0, e0) in enumerate(parts):
            rng_s = f"atrim={s0:.5f}" + (f":{e0:.5f}" if e0 else "")
            fc.append(f"[1:a]{rng_s},asetpts=PTS-STARTPTS[a{i}]")
            labels.append(f"[a{i}]")
        fc.append("".join(labels) + f"concat=n={len(parts)}:v=0:a=1[aout]")
        enc += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k"]
    else:
        enc += ["-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    enc += ["-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", outp]
    proc = subprocess.Popen(enc, stdin=subprocess.PIPE)

    n3 = W * H * 3
    i = kept = stamped = erased = skipped = 0
    while True:
        b = dec.stdout.read(n3)
        if len(b) < n3:
            break
        if dropped(i):
            i += 1
            continue
        f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()

        for d in rounds.get(str(i), []):
            erase_mark(f, int(d["x"]), int(d["y"]), max(9, int(round(d["r"])) + 6), rng)
            erased += 1

        m = marks.get(str(i))
        if m:
            # No confidence gate: these placements come from the OCR pass, which
            # read the brand name rather than correlating against it, so each one
            # is already a frame where the wordmark was positively identified.
            q = blockart.block_quad(m["cx"], m["cy"], 1.0, m["angle"], m["w"], m["h"])
            if stamp(f, q, art, rng):
                stamped += 1
            else:
                skipped += 1

        proc.stdin.write(f.tobytes())
        i += 1
        kept += 1
    dec.stdout.close()
    dec.wait()
    proc.stdin.close()
    proc.wait()
    print(f"src={i} kept={kept} dropped={i-kept} tag_stamped={stamped} "
          f"tag_skipped_low_conf={skipped} marks_erased={erased}")


if __name__ == "__main__":
    main()
