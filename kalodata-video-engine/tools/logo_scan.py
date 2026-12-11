"""Find the Halara garment glyph (wordless) in a video.

The brand mark on the leggings is NOT the word 'halara' -- it is a small wordless
glyph, either printed white on the fabric or set inside a white circular badge.
It is ~15-25px wide in a 720px frame, so the text detector is structurally blind
to it and template score alone is not enough: a bright 17px blob is also what a
specular highlight, a drawstring tip or lint looks like.

So a candidate is only kept when BOTH hold:
  appearance  -- normalised cross-correlation against real glyph crops, multi-scale
  persistence -- it keeps showing up in nearby positions over consecutive samples,
                 the way a mark sewn to a moving garment does and a highlight does not
"""
import argparse, json, os, sys
import cv2
import numpy as np

SCALES = [0.6, 0.8, 1.0, 1.25, 1.6, 2.0, 2.6]
# Biased toward recall on purpose. Captions and busy pattern are already excluded
# structurally, so a surviving false positive lands on smooth fabric -- where the repair
# patches cloth with cloth and is invisible. A miss ships the brand. The errors are not
# symmetric, so this floor is low and the gates above it do the discriminating.
MATCH_MIN = 0.58
TRACK_RADIUS = 34         # px a mark may travel between samples and still be the same mark
MIN_RUN = 3               # samples a candidate must survive to count as a real mark
SAMPLE_FPS = 6.0
# Laplacian variance of the ring around a blob. Measured, not guessed: on a frame with two
# confirmed badges they sat at 5134 and 7957 against a median of 15765 across all blobs, so
# marks really do sit on smoother cloth than leopard print -- but the first value here (900)
# was an order of magnitude low and rejected 30 of 30 candidates, true positives included.
# Set well above both known marks: losing a real logo is the costly error, not a stray candidate.
TEXTURE_MAX = 12000.0
# Both glyph forms are printed in white ink, so the blob contains near-pure-white pixels
# and is barely saturated. Measured on a frame with four confirmed badges and two pegboard
# false positives: badges val_p90 248-255 / sat 10-46, pegboard val_p90 221-226 / sat 64-67.
# Requiring BOTH leaves margin on each. This is what separates a printed mark from wood.
WHITE_VAL_P90 = 230.0
WHITE_SAT_MAX = 58.0


def _in_excluded(cx, cy, zones):
    for (x0, y0, x1, y1) in zones:
        if x0 <= cx <= x1 and y0 <= cy <= y1:
            return True
    return False


def caption_zones(det_json, pad=24):
    """Screen areas the OCR pass already proved are burned-in text.

    Emoji and caption glyphs are small bright compact shapes too, so they land in the
    same blob net as the logo. We already know exactly where they are.
    """
    import json as _j
    try:
        d = _j.load(open(det_json, encoding="utf-8"))
    except Exception:
        return []
    z = []
    for b in (d.get("boxes") or []):
        try:
            x, y = int(b["x"]), int(b["y"])
            w, h = int(b["w"]), int(b["h"])
        except Exception:
            continue
        z.append((x - pad, y - pad, x + w + pad, y + h + pad))
    return z


def load_templates(tdir):
    out = []
    for fn in sorted(os.listdir(tdir)):
        if not fn.endswith(".png") or "_x14" in fn:
            continue
        g = cv2.imread(os.path.join(tdir, fn), cv2.IMREAD_GRAYSCALE)
        if g is None or g.size == 0:
            continue
        out.append((fn, g))
    return out


def candidate_blobs(gray, exclude=None, hsv=None):
    """Cheap pass: where could a small bright compact mark be?

    Full-frame matchTemplate at 7 scales x 3 templates cost ~1.7s a frame, which is
    hopeless over 491 videos. Both glyph forms are small bright compact blobs, so a
    top-hat finds every plausible site in ~3ms and template matching then only has to
    run in a handful of tiny windows.
    """
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, k)
    thr = max(28, int(np.percentile(th, 99.3)))
    _, bw = cv2.threshold(th, thr, 255, cv2.THRESH_BINARY)
    bw = cv2.morphologyEx(bw, cv2.MORPH_CLOSE,
                          cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    n, _, stats, cent = cv2.connectedComponentsWithStats(bw, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if exclude and _in_excluded(cent[i][0], cent[i][1], exclude):
            continue
        if not (18 <= area <= 1400):
            continue
        if not (5 <= w <= 70 and 5 <= h <= 70):
            continue
        ar = w / float(h or 1)
        if ar < 0.35 or ar > 3.0:
            continue
        # a mark sits on fabric. Leopard print, lace and glitter are high-frequency
        # everywhere around the blob, and that is what produced the worst false hits.
        pad = int(max(w, h) * 2.2) + 8
        y0, y1 = max(0, y - pad), min(gray.shape[0], y + h + pad)
        x0, x1 = max(0, x - pad), min(gray.shape[1], x + w + pad)
        ring = gray[y0:y1, x0:x1]
        if ring.size:
            lap = cv2.Laplacian(ring, cv2.CV_32F, ksize=3)
            if float(lap.var()) > TEXTURE_MAX:
                continue
        if hsv is not None:
            cx_, cy_ = int(cent[i][0]), int(cent[i][1])
            r = max(4, int(max(w, h) * 0.5))
            py0, py1 = max(0, cy_ - r), min(hsv.shape[0], cy_ + r)
            px0, px1 = max(0, cx_ - r), min(hsv.shape[1], cx_ + r)
            patch = hsv[py0:py1, px0:px1].reshape(-1, 3)
            if patch.size:
                if float(np.percentile(patch[:, 2], 90)) < WHITE_VAL_P90:
                    continue
                if float(patch[:, 1].mean()) > WHITE_SAT_MAX:
                    continue
        out.append((int(cent[i][0]), int(cent[i][1]), int(w), int(h)))
    return out[:40]


def match_frame(gray, templates, exclude=None, hsv=None):
    """Score each candidate site against the real glyph crops."""
    H, W = gray.shape[:2]
    hits = []
    for (cx, cy, bw_, bh_) in candidate_blobs(gray, exclude, hsv):
        pad = int(max(bw_, bh_) * 1.6) + 10
        x0, y0 = max(0, cx - pad), max(0, cy - pad)
        x1, y1 = min(W, cx + pad), min(H, cy + pad)
        win = gray[y0:y1, x0:x1]
        if win.shape[0] < 8 or win.shape[1] < 8:
            continue
        for name, t in templates:
            th_, tw_ = t.shape[:2]
            # only scales that put the template near the blob's own size
            base = max(bw_ / float(tw_), bh_ / float(th_))
            for mult in (0.75, 1.0, 1.35):
                s = base * mult
                w, h = int(round(tw_ * s)), int(round(th_ * s))
                if w < 6 or h < 6 or w >= win.shape[1] or h >= win.shape[0]:
                    continue
                tt = cv2.resize(t, (w, h),
                                interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
                res = cv2.matchTemplate(win, tt, cv2.TM_CCOEFF_NORMED)
                _, mx, _, mloc = cv2.minMaxLoc(res)
                if mx >= MATCH_MIN:
                    hits.append({"x": int(x0 + mloc[0]), "y": int(y0 + mloc[1]),
                                 "w": w, "h": h, "score": float(mx), "tpl": name})
    hits.sort(key=lambda d: -d["score"])
    kept = []
    for h in hits:
        cx, cy = h["x"] + h["w"] / 2, h["y"] + h["h"] / 2
        if any((cx - (k["x"] + k["w"] / 2)) ** 2 + (cy - (k["y"] + k["h"] / 2)) ** 2 < 18 ** 2
               for k in kept):
            continue
        kept.append(h)
    return kept[:12]


def scan(path, templates, sample_fps=SAMPLE_FPS, max_seconds=None, exclude=None):
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / sample_fps)))
    tracks, idx = [], 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if idx % step == 0:
            ok, frame = cap.retrieve()
            if ok and frame is not None:
                t = idx / src_fps
                if max_seconds and t > max_seconds:
                    break
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                for h in match_frame(gray, templates, exclude, hsv):
                    cx, cy = h["x"] + h["w"] / 2, h["y"] + h["h"] / 2
                    placed = False
                    for tr in tracks:
                        if tr["open"]:
                            lx, ly = tr["pts"][-1]["cx"], tr["pts"][-1]["cy"]
                            if (cx - lx) ** 2 + (cy - ly) ** 2 <= TRACK_RADIUS ** 2:
                                tr["pts"].append({"t": round(t, 3), "cx": cx, "cy": cy, **h})
                                tr["last_t"] = t
                                placed = True
                                break
                    if not placed:
                        tracks.append({"open": True, "last_t": t,
                                       "pts": [{"t": round(t, 3), "cx": cx, "cy": cy, **h}]})
                for tr in tracks:
                    if tr["open"] and t - tr["last_t"] > (2.5 / sample_fps):
                        tr["open"] = False
        idx += 1
    cap.release()
    return tracks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--templates", required=True)
    ap.add_argument("--out")
    ap.add_argument("--max-seconds", type=float)
    ap.add_argument("--min-run", type=int, default=MIN_RUN)
    ap.add_argument("--det", help="this video's text-detection json; its boxes "
                                  "mask out burned-in captions and emoji")
    a = ap.parse_args()

    tpl = load_templates(a.templates)
    print("templates: %s" % ", ".join(n for n, _ in tpl))
    zones = caption_zones(a.det) if a.det else []
    print("caption zones masked: %d" % len(zones))
    tracks = scan(a.video, tpl, max_seconds=a.max_seconds, exclude=zones)

    real = [t for t in tracks if len(t["pts"]) >= a.min_run]
    print("raw candidate tracks : %d" % len(tracks))
    print("survived persistence : %d  (>=%d samples)" % (len(real), a.min_run))
    for tr in sorted(real, key=lambda t: -len(t["pts"]))[:10]:
        p = tr["pts"]
        print("   t=%6.2f-%6.2f  n=%3d  best=%.3f  avg_pos=%d,%d  tpl=%s"
              % (p[0]["t"], p[-1]["t"], len(p), max(q["score"] for q in p),
                 int(np.mean([q["cx"] for q in p])), int(np.mean([q["cy"] for q in p])),
                 max(set(q["tpl"] for q in p), key=[q["tpl"] for q in p].count)))
    if a.out:
        json.dump({"video": os.path.basename(a.video), "tracks": real},
                  open(a.out, "w", encoding="utf-8"), indent=1)
        print("wrote", a.out)


if __name__ == "__main__":
    main()
