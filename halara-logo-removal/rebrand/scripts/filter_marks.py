"""Keep the garment marks, drop the look-alikes, by what surrounds each one.

Hand-picking tracklets was the first attempt and it under-covered badly: I
reviewed 40 of 98 tracks, kept 15, and shipped 275 spots over 244 frames - about
one per frame. The creator is holding five or six pairs of leggings and each
pair carries its own mark, so the true count is two to four per frame, and the
marks were still plainly on screen in the render.

So filter on context rather than on identity. A mark sits on legging fabric:
desaturated, mid-to-dark, and smooth. The look-alikes in this clip each fail
that in a specific way -

    the reply sticker      sits on a large flat white panel
    the black device       its blob is a specular glint, surround near-black
                           but with a hard bright edge
    teeth, nails, skin     surround is skin-hued (H 0-25 at moderate S)
    the hang tag           surround is green, and the tag stamp covers it anyway
    hair                   surround is warm and highly textured

which is what the tests below measure. Every surviving spot is then written with
its surround statistics so a QC sheet can show why it was kept.

The thresholds lean towards recall. Tightening them to lift>=26, skin<=0.30 and
ring_sd<=46 cut 648 spots to 329 and left real marks on screen; the cost of a
false positive here is a few pixels of smoothed fabric, while the cost of a miss
is a competitor mark in a paid ad. So the skin test stays strict - a smudged
fingertip is the one visible failure - and the rest are loose.
"""
import sys, os, json, subprocess
import numpy as np, cv2


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_frames") or 0)


def judge(f, d):
    """Return surround stats, or None if this spot is not a mark on fabric."""
    h, w = f.shape[:2]
    x, y = int(d["x"]), int(d["y"])
    r = int(max(d.get("bw", 20), d.get("bh", 20)))
    p = int(r * 1.9) + 6
    x0, y0 = max(0, x - p), max(0, y - p)
    x1, y1 = min(w, x + p), min(h, y + p)
    if x1 - x0 < 10 or y1 - y0 < 10:
        return None
    sub = f[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0].astype(np.int16), hsv[:, :, 1].astype(np.int16), hsv[:, :, 2].astype(np.int16)
    # The ring is a close annulus, not everything outside the mark. Testing the
    # whole neighbourhood rejected genuine marks simply because her hand was
    # nearby - she is holding the garments, so a hand is adjacent to most of
    # them. What matters is the surface the mark SITS on, which is the first
    # few pixels around it.
    ri = max(3, r // 2)
    im = np.zeros(sub.shape[:2], np.uint8)
    cv2.circle(im, (x - x0, y - y0), ri, 1, -1)
    rm = np.zeros(sub.shape[:2], np.uint8)
    cv2.circle(rm, (x - x0, y - y0), int(ri * 1.75) + 3, 1, -1)
    cv2.circle(rm, (x - x0, y - y0), int(ri * 1.15) + 1, 0, -1)
    inner = im.astype(bool)
    ring = rm.astype(bool)
    if ring.sum() < 60 or inner.sum() < 12:
        return None

    rV, rS, rH = V[ring], S[ring], H[ring]
    iV = V[inner]
    lift = float(iV.mean() - rV.mean())
    if lift < 22:                                  # the mark is brighter than the cloth
        return None
    if float(iV.mean()) < 120:                     # and it is actually light
        return None

    skin = ((rH <= 25) | (rH >= 170)) & (rS >= 28) & (rV >= 70)
    if skin.mean() > 0.30:                         # teeth, nails, fingers, face
        return None
    green = (rH >= 42) & (rH <= 88) & (rS >= 40)
    if green.mean() > 0.40:                        # the hang tag; its stamp covers this
        return None
    if float(rV.mean()) > 205 and float(rS.mean()) < 40:
        return None                                # the flat white reply sticker
    if float(rV.std()) > 58:                       # hair and busy backgrounds
        return None
    return {"lift": round(lift, 1), "ring_v": round(float(rV.mean()), 1),
            "ring_s": round(float(rS.mean()), 1), "ring_sd": round(float(rV.std()), 1),
            "skin": round(float(skin.mean()), 2), "green": round(float(green.mean()), 2)}


def main():
    vid, det_p, place_p, outp = sys.argv[1:5]
    det = json.load(open(det_p))
    place = json.load(open(place_p)) if os.path.exists(place_p) else {}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import blockart
    W, H, N = probe(vid)
    want = {int(k) for k in det}

    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                          bufsize=W * H * 3 * 8)
    n3 = W * H * 3
    i = 0
    out = {}
    stats = dict(total=0, kept=0, on_tag=0, rejected=0)
    mx = max(want)
    while i <= mx:
        b = pr.stdout.read(n3)
        if len(b) < n3:
            break
        if i in want:
            f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
            q = None
            p = place.get(str(i))
            if p:
                q = blockart.block_quad(p["cx"], p["cy"], 1.0, p["angle"],
                                        p["w"], p["h"]).astype(np.float32)
            for d in det[str(i)]:
                stats["total"] += 1
                if q is not None and cv2.pointPolygonTest(
                        q, (float(d["x"]), float(d["y"])), False) >= 0:
                    stats["on_tag"] += 1
                    continue
                j = judge(f, d)
                if j is None:
                    stats["rejected"] += 1
                    continue
                e = {"x": int(d["x"]), "y": int(d["y"]),
                     "r": float(max(d.get("bw", 20), d.get("bh", 20)) / 2.0)}
                e.update(j)
                out.setdefault(str(i), []).append(e)
                stats["kept"] += 1
        i += 1
    pr.stdout.close()
    pr.wait()
    json.dump(out, open(outp, "w"))
    per = [len(v) for v in out.values()]
    print(f"spots: {stats['total']} in -> {stats['kept']} kept "
          f"({stats['on_tag']} on the tag, {stats['rejected']} not on fabric)")
    print(f"frames with a mark: {len(out)}; per frame max {max(per) if per else 0}, "
          f"mean {np.mean(per):.2f}" if per else "no marks kept")
    print("-> " + outp)


if __name__ == "__main__":
    main()
