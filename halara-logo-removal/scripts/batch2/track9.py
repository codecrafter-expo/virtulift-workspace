"""Final badge paint list.

Pass 1  detect every blob, score each by appearance against the badge template,
        link into tracklets, keep tracklets that are both long-lived AND
        badge-looking. This establishes WHEN the badge is on screen.
Pass 2  for every frame in (and just around) a kept tracklet's span, re-locate
        the badge by template search in a small window around the predicted
        position. This establishes WHERE it is, including on frames the blob
        detector missed - previously those frames got a linearly interpolated
        position that drifted off the badge and left it visible.
"""
import sys, os, json, subprocess
import numpy as np, cv2
SD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SD)
import blobdet

PATCH = 45


def probe(p):
    s = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "json", p],
        capture_output=True, text=True).stdout)["streams"][0]
    return int(s["width"]), int(s["height"])


def build_tpls(paths, smin, smax):
    out = []
    for tp in paths:
        g = cv2.cvtColor(cv2.imread(tp), cv2.COLOR_BGR2GRAY).astype(np.float32)
        for s in [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15, 1.3, 1.5]:
            if not (smin <= s <= smax):
                continue
            k = max(9, int(round(g.shape[0] * s))); k += (k % 2 == 0)
            out.append(cv2.resize(g, (k, k), interpolation=cv2.INTER_AREA))
    return out


def appearance(gray, cx, cy, tpls):
    h, w = gray.shape[:2]
    half = PATCH // 2
    y0, y1, x0, x1 = cy - half, cy + half + 1, cx - half, cx + half + 1
    if y0 < 0 or x0 < 0 or y1 > h or x1 > w:
        return 0.0
    sub = gray[y0:y1, x0:x1]
    best = 0.0
    for t in tpls:
        if sub.shape[0] <= t.shape[0] or sub.shape[1] <= t.shape[1]:
            continue
        m = float(cv2.matchTemplate(sub, t, cv2.TM_CCOEFF_NORMED).max())
        if m > best:
            best = m
    return best


def relocate(gray, px, py, tpls, R=52):
    """Best template response within R px of the predicted position."""
    h, w = gray.shape[:2]
    y0, y1 = max(0, py - R), min(h, py + R)
    x0, x1 = max(0, px - R), min(w, px + R)
    sub = gray[y0:y1, x0:x1]
    best = None
    for t in tpls:
        k = t.shape[0]
        if sub.shape[0] <= k or sub.shape[1] <= k:
            continue
        r = cv2.matchTemplate(sub, t, cv2.TM_CCOEFF_NORMED)
        _, mx, _, ml = cv2.minMaxLoc(r)
        if best is None or mx > best[0]:
            best = (float(mx), x0 + ml[0] + k // 2, y0 + ml[1] + k // 2, k)
    return best


def main():
    name, src = sys.argv[1], sys.argv[2]
    tpl_paths = sys.argv[3].split(",")
    ylo_f, yhi_f = float(sys.argv[4]), float(sys.argv[5])
    MINCON = float(sys.argv[6]) if len(sys.argv) > 6 else 28
    MINLEN = int(sys.argv[7]) if len(sys.argv) > 7 else 6
    MINAPP = float(sys.argv[8]) if len(sys.argv) > 8 else 0.58
    PAD = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    smin, smax = 0.5, 1.5
    MAXJUMP, MAXGAP = 30, 4

    w, h = probe(src)
    YLO, YHI = int(ylo_f * h), int(yhi_f * h)
    tpls = build_tpls([os.path.join(SD, p) for p in tpl_paths], smin, smax)

    # ---------- pass 1 ----------
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                         bufsize=w * h * 3 * 8)
    n = w * h * 3
    i = 0
    per = {}
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        c = blobdet.find(f, YLO, YHI, min_contrast=MINCON)
        if c:
            gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
            per[i] = [(x, y, r, con, a, appearance(gray, x, y, tpls))
                      for x, y, r, con, a in c]
        i += 1
    p.stdout.close(); p.wait()
    nframes = i

    tracks, active = [], []
    for fi in range(nframes):
        dets = list(per.get(fi, []))
        active = [t for t in active if fi - t["last"] <= MAXGAP]
        pairs = []
        for ti, t in enumerate(active):
            tx, ty = t["pos"]
            for di, d in enumerate(dets):
                dist = np.hypot(d[0] - tx, d[1] - ty)
                if dist <= MAXJUMP * max(1, fi - t["last"]):
                    pairs.append((dist, ti, di))
        pairs.sort()
        tt, ud = set(), set()
        for dist, ti, di in pairs:
            if ti in tt or di in ud:
                continue
            t, d = active[ti], dets[di]
            t["pts"][fi] = d; t["last"] = fi; t["pos"] = (d[0], d[1])
            tt.add(ti); ud.add(di)
        for di, d in enumerate(dets):
            if di in ud:
                continue
            t = {"pts": {fi: d}, "last": fi, "pos": (d[0], d[1])}
            tracks.append(t); active.append(t)

    keep = []
    for t in tracks:
        fs = sorted(t["pts"])
        if len(fs) < MINLEN:
            continue
        apps = np.array([t["pts"][f][5] for f in fs])
        areas = np.array([t["pts"][f][4] for f in fs])
        if float(np.median(apps)) < MINAPP:
            continue
        if not (16 <= np.median(areas) <= 420):
            continue
        keep.append(t)

    # predicted position per frame, padded a little past each track's ends
    pred = {}
    for t in keep:
        fs = sorted(t["pts"])
        lo, hi = fs[0] - PAD, fs[-1] + PAD
        for f in range(max(0, lo), min(nframes, hi + 1)):
            if f in t["pts"]:
                d = t["pts"][f]
                pos = (d[0], d[1], d[2])
            else:
                nearest = min(fs, key=lambda q: abs(q - f))
                d = t["pts"][nearest]
                pos = (d[0], d[1], d[2])
            pred.setdefault(f, []).append(pos)

    # ---------- pass 2: re-locate ----------
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                         bufsize=w * h * 3 * 8)
    i = 0
    out = {}
    relocated = 0
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        if i in pred:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
            spots = []
            for (px, py, pr) in pred[i]:
                px, py = int(round(px)), int(round(py))
                best = relocate(gray, px, py, tpls)
                if best and best[0] >= 0.40:
                    spots.append({"x": int(best[1]), "y": int(best[2]),
                                  "r": float(max(pr, best[3] * 0.26)), "a": 1})
                    relocated += 1
                else:
                    # no confident fix: paint the prediction with a wider disc
                    spots.append({"x": px, "y": py, "r": float(pr) + 3.0, "a": 1})
            out[str(i)] = spots
        i += 1
    p.stdout.close(); p.wait()

    json.dump(out, open(os.path.join(SD, f"track9_{name}.json"), "w"))
    fs = sorted(int(k) for k in out)
    runs = []
    if fs:
        cur = [fs[0]]
        for a, b in zip(fs, fs[1:]):
            if b - a <= 2:
                cur.append(b)
            else:
                runs.append((cur[0], cur[-1], len(cur))); cur = [b]
        runs.append((cur[0], cur[-1], len(cur)))
    spots = sum(len(v) for v in out.values())
    print(f"{name}: frames={nframes} kept_tracks={len(keep)} painted_frames={len(out)} "
          f"spots={spots} relocated={relocated} band=[{YLO},{YHI}]")
    print(f"  runs ({len(runs)}): {runs[:30]}")


main()
