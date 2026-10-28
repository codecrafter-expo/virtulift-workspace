"""Single-pass de-brand render: logo inpaint + text masks + frame cuts, one encode.

Three mask modes, because the three kinds of Halara mention need different repair:
  fill    - text on a solid caption background. Sample the border colour and flat-fill;
            reads as a deliberate line break rather than damage.
  blur    - text composited over live video. Nothing behind it is recoverable, so
            downscale-and-blur the region; reads as intentional censoring.
  inpaint - a logo on fabric. Telea inpaint plus grain matched to the surrounding
            texture, same as the garment-badge path.

Usage: render3.py VID SRC TRACKJSON PLANJSON OUT
"""
import sys, os, json, subprocess
import numpy as np, cv2

SD = os.path.dirname(os.path.abspath(__file__))


def probe(p):
    s = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), f"{num}/{den}", float(num) / float(den)


_F = {}
def feather(R):
    if R not in _F:
        n = 2 * R + 1
        yy, xx = np.mgrid[0:n, 0:n]
        d = np.sqrt((yy - R) ** 2 + (xx - R) ** 2)
        _F[R] = np.clip((R - 0.5 - d) / 2.0, 0, 1).astype(np.float32)
    return _F[R]


def paint_badge(frame, cx, cy, R, rng):
    """Paint out one badge. Returns True if it painted.

    Earlier this bailed out whenever the disc crossed a frame edge, which is
    silent and wrong: a logo half out of frame is still a logo on screen, and
    the bail left every edge mark in the video untouched while the run still
    reported its full spot count. Clip the window to the frame instead and
    build the mask and feather for whatever part of the disc is visible.
    """
    h, w = frame.shape[:2]
    y0, y1, x0, x1 = cy - R, cy + R + 1, cx - R, cx + R + 1
    cy0, cy1 = max(0, y0), min(h, y1)
    cx0, cx1 = max(0, x0), min(w, x1)
    if cy1 - cy0 < 4 or cx1 - cx0 < 4:
        return False
    sub = frame[cy0:cy1, cx0:cx1]
    sh, sw = sub.shape[:2]
    # the disc centre in the clipped window's own coordinates
    ox, oy = cx - cx0, cy - cy0
    n = 2 * R + 1
    m = np.zeros((sh, sw), np.uint8)
    cv2.circle(m, (ox, oy), R - 1, 255, -1)
    if m.sum() == 0:
        return False
    filled = cv2.inpaint(sub, m, 7, cv2.INPAINT_TELEA)
    # Telea propagates inward from whatever borders the disc, so a mark sitting
    # just under a bright garment hem gets filled with the hem. On #45 that put
    # a white streak down the navy legging at f85-f90 - the glyph was gone and
    # the repair was as obvious as the logo had been.
    #
    # The ring's MEDIAN is the colour the patch should be: a ring that is mostly
    # fabric with a minority of hem still reads as fabric, which is exactly the
    # property a mean would lose. So when the inpainted disc drifts far from
    # that median, it has imported something alien and is replaced by a flat
    # fill of the median instead. Grain is added further down either way, so the
    # flat fill does not read as a plastic blob.
    # Use the ring's FABRIC colour, with the bright minority thrown away first.
    #
    # A plain median was not enough. The ring around this mark clips the white
    # hem a few pixels above it, and Telea propagates that white inward: the
    # glyph vanished and a bright teardrop appeared hanging off the hem,
    # visibly worse than the logo had been. Raising a drift threshold did not
    # help because the imported white was what the threshold was measured
    # against.
    #
    # So the ring is filtered to the pixels that are actually fabric - anything
    # much brighter than the ring's own median is hem, skin or specular and is
    # dropped - and the disc is filled flat with what remains. Grain is added
    # below, so a flat fill does not read as a plastic patch. On smooth fabric
    # this is invisible; it is also simply more honest than asking an inpainter
    # to invent texture it cannot see.
    _ann = np.zeros((sh, sw), np.uint8)
    cv2.circle(_ann, (ox, oy), R + 7, 255, -1)
    cv2.circle(_ann, (ox, oy), R, 0, -1)
    _e = _ann.astype(bool)
    if _e.any():
        _px = sub[_e].reshape(-1, 3).astype(np.float32)
        _lum = _px.mean(axis=1)
        _keep = _px[_lum <= np.median(_lum) + 18.0]
        if len(_keep) >= 8:
            _disc = m.astype(bool)
            if _disc.any():
                filled = filled.copy()
                filled[_disc] = np.median(_keep, axis=0)
    # Measure the grain on a thin annulus just outside the disc, not on the whole
    # square: the square's corners reach into the waistband edge and other
    # content, and a seam in there inflates sigma enough that the patch reads
    # grainier than the fabric it is meant to disappear into. Use a median-based
    # spread for the same reason - one bright edge pixel should not set the level.
    ann = np.zeros((sh, sw), np.uint8)
    cv2.circle(ann, (ox, oy), R + 5, 255, -1)
    cv2.circle(ann, (ox, oy), R - 1, 0, -1)
    ext = ann.astype(bool)
    hp = sub.astype(np.float32) - cv2.GaussianBlur(sub.astype(np.float32), (0, 0), 1.2)
    if ext.any():
        v = hp[ext]
        sigma = float(np.clip(1.4826 * np.median(np.abs(v - np.median(v))), 0.4, 6.0))
    else:
        sigma = 2.0
    out = np.clip(filled.astype(np.float32) + rng.normal(0, sigma, (sh, sw, 3)), 0, 255)
    a = feather(R)
    # take the part of the feather that corresponds to the clipped window
    fy0, fx0 = cy0 - y0, cx0 - x0
    a = a[fy0:fy0 + sh, fx0:fx0 + sw][..., None]
    frame[cy0:cy1, cx0:cx1] = (out * a + sub.astype(np.float32) * (1 - a)).astype(np.uint8)
    return True


def apply_mask(frame, box, mode, rng):
    h, w = frame.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(w, x1), min(h, y1)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    sub = frame[y0:y1, x0:x1]

    if mode == "fill":
        # sample a ring just outside the box; caption backgrounds are flat
        p = 6
        ry0, ry1 = max(0, y0 - p), min(h, y1 + p)
        rx0, rx1 = max(0, x0 - p), min(w, x1 + p)
        ring = frame[ry0:ry1, rx0:rx1].reshape(-1, 3)
        col = np.median(ring, axis=0)
        frame[y0:y1, x0:x1] = col.astype(np.uint8)

    elif mode == "blur":
        k = max(9, (min(x1 - x0, y1 - y0) // 2) | 1)
        small = cv2.resize(sub, (max(2, (x1 - x0) // 14), max(2, (y1 - y0) // 14)),
                           interpolation=cv2.INTER_AREA)
        back = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
        frame[y0:y1, x0:x1] = cv2.GaussianBlur(back, (k, k), 0)

    elif mode in ("untext", "untext_dark"):
        # The lettering is type on a flat coloured tag. Masking the whole tag
        # drags surrounding fabric in and leaves a smear; masking only the glyphs
        # keeps the tag intact and repairs from its own colour.
        #
        # Polarity matters and is not guessable from the mode alone: the Halara
        # packaging is white print on green, while the garment's size label is
        # dark print on cream. Selecting the bright tail on the second one
        # would mask the label and leave the word.
        dark = (mode == "untext_dark")
        pad = 10
        ey0, ey1 = max(0, y0 - pad), min(h, y1 + pad)
        ex0, ex1 = max(0, x0 - pad), min(w, x1 + pad)
        ext = frame[ey0:ey1, ex0:ex1]
        g = cv2.cvtColor(ext, cv2.COLOR_BGR2GRAY)
        inner = g[y0 - ey0:y1 - ey0, x0 - ex0:x1 - ex0]
        if inner.size == 0:
            return
        med = float(np.median(inner))
        sd = float(np.std(inner)) or 1.0
        glyph = np.zeros(g.shape, np.uint8)
        sel = (g < med - max(16.0, 0.9 * sd)) if dark else (g > med + max(16.0, 0.9 * sd))
        # Brightness alone also selects whatever else is light inside the box. On
        # #41 that is the creator's fingernail where it overlaps the card, and
        # filling it from the card turned her thumb into a brown smear. Printing
        # is neutral - white on the packaging, near-black on the size label -
        # while skin and painted nails are not, so drop the saturated pixels.
        sat = cv2.cvtColor(ext, cv2.COLOR_BGR2HSV)[:, :, 1]
        sel &= (sat < 70)
        glyph[sel] = 255
        out = np.zeros(g.shape, np.uint8)
        out[y0 - ey0:y1 - ey0, x0 - ex0:x1 - ex0] = 255
        glyph = cv2.bitwise_and(glyph, out)
        if glyph.sum() == 0:
            return
        glyph = cv2.dilate(glyph, np.ones((5, 5), np.uint8), iterations=2)
        frame[ey0:ey1, ex0:ex1] = cv2.inpaint(ext, glyph, 6, cv2.INPAINT_TELEA)

    else:  # inpaint
        # Work on a padded region: cv2.inpaint propagates from pixels OUTSIDE the
        # mask, so the mask must not cover the whole array or it is a no-op.
        pad = max(18, (x1 - x0) // 3, (y1 - y0) // 3)
        ey0, ey1 = max(0, y0 - pad), min(h, y1 + pad)
        ex0, ex1 = max(0, x0 - pad), min(w, x1 + pad)
        ext = frame[ey0:ey1, ex0:ex1]
        m = np.zeros(ext.shape[:2], np.uint8)
        m[y0 - ey0:y1 - ey0, x0 - ex0:x1 - ex0] = 255
        # A caption bar is usually a flat colour, and inpainting a big rectangle
        # of flat colour just smears it. Where the ring around the box is nearly
        # uniform, fill with its median instead - for a solid green or brown
        # caption that erases the word completely and invisibly.
        ringpx = ext[m == 0]
        flat = ringpx.reshape(-1, 3).std(axis=0).mean() < 18.0
        if flat:
            filled = ext.copy()
            filled[m == 255] = np.median(ringpx.reshape(-1, 3), axis=0)
        else:
            filled = cv2.inpaint(ext, m, 9, cv2.INPAINT_TELEA)

        hp = ext.astype(np.float32) - cv2.GaussianBlur(ext.astype(np.float32), (0, 0), 1.2)
        sigma = float(np.clip(np.std(hp[m == 0]) if (m == 0).any() else 2.0, 0.6, 6.0))
        noisy = np.clip(filled.astype(np.float32) + rng.normal(0, sigma, filled.shape), 0, 255)

        # Feather OUTSIDE the box, never across it.
        #
        # This blurred an alpha that was 1.0 on the box and 0 elsewhere, which
        # pulls the alpha down inside the box as well as up outside it. With
        # pad=69 on #22 the sigma was 13.8, so alpha fell to about 0.5 at the
        # box edges - half the original caption was blended straight back over
        # the fill. "ON HALARA TUMMY" came out with HALARA ghosted but entirely
        # readable, and #54's "RUNN!!! HALARA" likewise. A mask that leaves the
        # word legible is not a mask.
        #
        # Growing the solid region by twice the feather before blurring keeps
        # the alpha at 1.0 across the whole box, and the falloff lands in the
        # padding where there is nothing to preserve. The box is then forced to
        # 1.0 regardless, so no amount of tuning can bring the text back.
        fsig = float(np.clip(pad / 5.0, 2.0, 7.0))
        grow = int(np.ceil(2 * fsig))
        a = np.zeros(ext.shape[:2], np.float32)
        gy0, gy1 = max(0, y0 - ey0 - grow), min(ext.shape[0], y1 - ey0 + grow)
        gx0, gx1 = max(0, x0 - ex0 - grow), min(ext.shape[1], x1 - ex0 + grow)
        a[gy0:gy1, gx0:gx1] = 1.0
        a = cv2.GaussianBlur(a, (0, 0), fsig)
        a[y0 - ey0:y1 - ey0, x0 - ex0:x1 - ex0] = 1.0
        a = a[..., None]
        frame[ey0:ey1, ex0:ex1] = (noisy * a + ext.astype(np.float32) * (1 - a)).astype(np.uint8)


def radius_of(d):
    if "a" in d:
        return max(9, int(round(d["r"])) + 6)
    return max(8, int(round(d["r"] * 0.52)) + 4)


def main():
    vid, src, tj, pj, outp = sys.argv[1:6]
    w, h, fps_s, fps = probe(src)
    det = {}
    if tj and os.path.exists(tj):
        raw = json.load(open(tj))
        for k, v in raw.items():
            det[int(k)] = v if isinstance(v, list) else [v]
    plan = json.load(open(pj)).get(vid, {}) if os.path.exists(pj) else {}
    cuts = [tuple(c) for c in plan.get("cuts", [])]
    masks = plan.get("masks", [])
    rng = np.random.default_rng(12345)

    # Expand keyframed masks into a per-frame box. Text that rides on a moving
    # garment needs this: a single union box covers the drift but misses the tag
    # on almost every individual frame.
    def expand(m):
        ks = sorted(m["keyframes"], key=lambda k: k["f"])
        hold = int(m.get("hold", 10))
        out = {}
        for a, b in zip(ks, ks[1:]):
            fa, fb = a["f"], b["f"]
            span = fb - fa
            if span <= 0:
                continue
            if span > 4 * hold:                     # a real gap, not a sampling step
                for j in range(hold + 1):
                    out[fa + j] = a["box"]
                    out[max(0, fb - j)] = b["box"]
                continue
            for j in range(span + 1):
                t = j / span
                out[fa + j] = [a["box"][i] + (b["box"][i] - a["box"][i]) * t for i in range(4)]
        for e, k in ((ks[0], -1), (ks[-1], 1)):
            for j in range(1, hold + 1):
                f = e["f"] + k * j
                if f >= 0:
                    out.setdefault(f, e["box"])
        return out

    for m in masks:
        if "keyframes" in m:
            m["_byframe"] = expand(m)

    def dropped(i):
        return any(a <= i <= b for a, b in cuts)

    dec = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)

    enc = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", fps_s, "-i", "-",
           "-i", src]
    if cuts:
        parts, prev = [], 0.0
        for a, b in cuts:
            parts.append((prev, a / fps))
            prev = (b + 1) / fps
        parts.append((prev, None))
        fc, labels = [], []
        for i, (s, e) in enumerate(parts):
            rng_s = f"atrim={s:.5f}" + (f":{e:.5f}" if e else "")
            fc.append(f"[1:a]{rng_s},asetpts=PTS-STARTPTS[a{i}]")
            labels.append(f"[a{i}]")
        fc.append("".join(labels) + f"concat=n={len(parts)}:v=0:a=1[aout]")
        enc += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k"]
    else:
        enc += ["-map", "0:v", "-map", "1:a", "-c:a", "copy"]
    enc += ["-c:v", "libx264", "-crf", "15", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", outp]
    proc = subprocess.Popen(enc, stdin=subprocess.PIPE)

    n = w * h * 3
    idx = kept = painted = maskhits = 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if dropped(idx):
            idx += 1
            continue
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        for d in det.get(idx, []):
            paint_badge(f, d["x"], d["y"], radius_of(d), rng)
            painted += 1
        for m in masks:
            if "_byframe" in m:
                box = m["_byframe"].get(idx)
                if box is not None:
                    apply_mask(f, box, m.get("mode", "inpaint"), rng)
                    maskhits += 1
            elif m.get("f0", 0) <= idx <= m.get("f1", 10 ** 9):
                apply_mask(f, m["box"], m.get("mode", "inpaint"), rng)
                maskhits += 1
        proc.stdin.write(f.tobytes())
        idx += 1
        kept += 1
    dec.stdout.close(); dec.wait()
    proc.stdin.close(); proc.wait()
    print(f"{vid}: src={idx} kept={kept} dropped={idx-kept} badge_spots={painted} mask_ops={maskhits}")


if __name__ == "__main__":
    main()
