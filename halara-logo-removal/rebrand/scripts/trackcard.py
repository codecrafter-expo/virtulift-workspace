"""Track the hang tag's four corners across a span, anchored on a clean frame.

Colour segmentation alone cannot carry this card. Under the ring light half of
it blows out to the same pale value as the leggings hanging behind it, so a
colour mask either stops at the highlight (and the new printing lands on half
the card) or runs into the garment (and lands on her chest). No threshold
separates them, because at those pixels there is nothing to separate.

The card is rigid, though, so its geometry can be tracked instead of detected:
pick frames where the colour fit IS trustworthy, and ECC-track a template from
each one through the frames around it. Score every frame by its correlation and
keep, per frame, whichever anchor tracked it best.

Writes {frame: {quad, cc, anchor}}.
"""
import sys, os, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card import card_quad, card_blob, H_LO, H_HI, S_MIN, V_LO
from track_lib import ecc_track, apply_h


def load(vid, lo, hi):
    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","json",vid],
        capture_output=True,text=True).stdout)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                          stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; out = {}
    while i < hi:
        b = pr.stdout.read(n)
        if len(b) < n: break
        if i >= lo:
            out[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    pr.stdout.close(); pr.wait()
    return out, w, h


def card_quality(f):
    """How much to trust this frame's colour fit: green share of the fitted card."""
    q, how = card_quad(f)
    if q is None or how != "quad":
        return None, 0.0
    blob = card_blob(f)
    if blob is None:
        return None, 0.0
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    green = (H >= H_LO) & (H <= H_HI) & (S >= S_MIN) & (V >= V_LO)
    sel = blob.astype(bool)
    if sel.sum() < 800:
        return None, 0.0
    share = float(green[sel].sum()) / float(sel.sum())
    # a tall rectangle seen flat-on scores best; reject slivers
    (_, _), (rw, rh), _ = cv2.minAreaRect(q.astype(np.float32))
    ar = min(rw, rh) / max(rw, rh, 1)
    return q, share * (1.0 if 0.35 < ar < 0.85 else 0.5)


def main():
    vid, outp = sys.argv[1], sys.argv[2]
    lo, hi = int(sys.argv[3]), int(sys.argv[4])
    frames, W, H = load(vid, lo, hi)
    print(f"loaded {len(frames)} frames [{lo},{hi})", flush=True)

    quality = {}
    for n, f in frames.items():
        q, s = card_quality(f)
        if q is not None:
            quality[n] = (q, s)
    if not quality:
        print("no usable card fit in span"); return
    ranked = sorted(quality, key=lambda n: -quality[n][1])
    print("best colour fits:", [(n, round(quality[n][1], 3)) for n in ranked[:8]], flush=True)

    # anchors: the strongest fit, then the strongest at least 18 frames away, etc.
    anchors = []
    for n in ranked:
        if quality[n][1] < 0.45:
            break
        if all(abs(n - a) >= 18 for a in anchors):
            anchors.append(n)
        if len(anchors) >= 6:
            break
    print("anchors:", anchors, flush=True)

    best = {}
    for a in anchors:
        q = quality[a][0]
        x0, y0 = np.floor(q.min(axis=0)).astype(int)
        x1, y1 = np.ceil(q.max(axis=0)).astype(int)
        pad = 10
        roi = (max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad))
        tr = ecc_track(frames, a, roi, motion=cv2.MOTION_HOMOGRAPHY, blur=1.2, min_cc=0.55)
        for n, (Hm, cc) in tr.items():
            if cc <= 0:
                continue
            pq = apply_h(Hm, q)
            if pq.min() < -80 or pq[:, 0].max() > W + 80 or pq[:, 1].max() > H + 80:
                continue
            if n not in best or cc > best[n][1]:
                best[n] = (pq.tolist(), float(cc), int(a))
        print(f"  anchor {a}: tracked {sum(1 for v in tr.values() if v[1] > 0)} frames", flush=True)

    out = {str(n): {"quad": v[0], "cc": round(v[1], 4), "anchor": v[2]} for n, v in best.items()}
    json.dump(out, open(outp, "w"), indent=0)
    ccs = np.array([v[1] for v in best.values()])
    print(f"tracked {len(best)} of {len(frames)} frames; cc median {np.median(ccs):.3f} "
          f"min {ccs.min():.3f}; below 0.7: {int((ccs < 0.7).sum())}")


if __name__ == "__main__":
    main()
