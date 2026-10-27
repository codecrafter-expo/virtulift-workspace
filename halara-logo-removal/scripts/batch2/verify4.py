"""Badge paint list: blob tracklets scored by appearance.

Neither signal works alone.
  * Template matching alone fails because on some frames a fabric fold is a
    stronger match than the badge, so the single-frame winner is wrong.
  * Persistence alone fails because fold highlights persist too.
Together they are decisive: only a long-lived object that also LOOKS like the
badge survives, and nothing is discarded on a single frame's score.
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
        r = cv2.matchTemplate(sub, t, cv2.TM_CCOEFF_NORMED)
        m = float(r.max())
        if m > best:
            best = m
    return best


def main():
    name, src = sys.argv[1], sys.argv[2]
    tpl_paths = sys.argv[3].split(",")
    ylo_f, yhi_f = float(sys.argv[4]), float(sys.argv[5])
    MINCON  = float(sys.argv[6]) if len(sys.argv) > 6 else 28
    MINLEN  = int(sys.argv[7])   if len(sys.argv) > 7 else 6
    MINAPP  = float(sys.argv[8]) if len(sys.argv) > 8 else 0.55
    smin, smax = 0.5, 1.5
    MAXJUMP, MAXGAP = 30, 4

    w, h = probe(src)
    YLO, YHI = int(ylo_f * h), int(yhi_f * h)
    tpls = build_tpls([os.path.join(SD, p) for p in tpl_paths], smin, smax)

    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    n = w * h * 3
    i = 0
    per = {}
    total = 0
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        c = blobdet.find(f, YLO, YHI, min_contrast=MINCON)
        if c:
            gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
            scored = []
            for x, y, r, con, a in c:
                scored.append((x, y, r, con, a, appearance(gray, x, y, tpls)))
            per[i] = scored
            total += len(scored)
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

    paint, kept, info = {}, 0, []
    for t in tracks:
        fs = sorted(t["pts"])
        if len(fs) < MINLEN:
            continue
        apps = np.array([t["pts"][f][5] for f in fs])
        areas = np.array([t["pts"][f][4] for f in fs])
        mapp = float(np.median(apps))
        if mapp < MINAPP:
            continue
        if not (16 <= np.median(areas) <= 420):
            continue
        kept += 1
        info.append((fs[0], fs[-1], len(fs), round(mapp, 3)))
        for a, b in zip(fs, fs[1:]):
            A, B = t["pts"][a], t["pts"][b]
            paint.setdefault(a, []).append(A)
            if 1 < b - a <= MAXGAP + 1:
                for j in range(1, b - a):
                    u = j / (b - a)
                    paint.setdefault(a + j, []).append(
                        (A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u,
                         A[2], 0.0, int(A[4]), 0.0))
        paint.setdefault(fs[-1], []).append(t["pts"][fs[-1]])

    out, spots = {}, 0
    for f, lst in paint.items():
        out[str(f)] = [{"x": int(round(e[0])), "y": int(round(e[1])), "r": float(e[2]),
                        "con": round(float(e[3]), 1), "a": int(e[4])} for e in lst]
        spots += len(lst)
    json.dump(out, open(os.path.join(SD, f"resid4_{name}.json"), "w"))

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
    info.sort(key=lambda z: -z[2])
    print(f"RESIDUAL {name}: frames={nframes} blobs={total} tracks={len(tracks)} badge_like_tracks={kept} "
          f"painted_frames={len(out)} spots={spots} band=[{YLO},{YHI}]")
    print(f"  kept tracks (start,end,len,appearance): {info[:20]}")
    print(f"  runs ({len(runs)}): {runs[:30]}")


main()
