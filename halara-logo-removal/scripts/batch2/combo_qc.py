"""One sheet covering several videos: top disc tracks from each, four crops per
track, so a batch can be ruled in or out in a single look."""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
OUT = sys.argv[1]
DST = sys.argv[2]
NTRK = int(sys.argv[3]) if len(sys.argv) > 3 else 5
PER, T = 4, 104

files = {f.split("_")[1]: (f, os.path.join(OUT, f))
         for f in os.listdir(OUT) if f.endswith("_clean.mp4")}
rows = []
for jf in sorted(os.listdir(os.path.join(W, "discs"))):
    vid = jf[:-5]
    if vid not in files:
        continue
    name, path = files[vid]
    rec = json.load(open(os.path.join(W, "discs", jf)))
    det = rec["det"]
    if not det:
        hdr = np.zeros((T, 320, 3), np.uint8)
        cv2.putText(hdr, name.split("_")[0] + " " + vid, (8, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        cv2.putText(hdr, "no disc-shaped mark at all", (8, 58),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (170, 255, 170), 1)
        rows.append(np.hstack([hdr, np.zeros((T, PER * T, 3), np.uint8)]))
        continue
    tmp = os.path.join(W, "tmp_%s.json" % vid)
    json.dump(det, open(tmp, "w"))
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "link.py"), tmp,
                    os.path.join(W, "tmptrk_%s.json" % vid), "34", "8"],
                   capture_output=True)
    trk = json.load(open(os.path.join(W, "tmptrk_%s.json" % vid)))[:NTRK]
    want = {}
    for t in trk:
        pts = t["pts"]
        step = max(1, len(pts) // PER)
        for p in pts[::step][:PER]:
            want.setdefault(p[0], []).append((t["id"], p))
    if not want:
        continue
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "json", path],
        capture_output=True, text=True).stdout)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                           "-pix_fmt", "bgr24", "-"],
                          stdout=subprocess.PIPE, bufsize=w * h * 3 * 8)
    n = w * h * 3
    i = 0
    got = {}
    mx = max(want)
    while i <= mx:
        b = pr.stdout.read(n)
        if len(b) < n:
            break
        if i in want:
            fr = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            for tid, p in want[i]:
                _, x, y, bw, bh, sc = p
                r = int(max(bw, bh) * 1.4) + 8
                c = fr[max(0, y - r):min(h, y + r), max(0, x - r):min(w, x + r)]
                if c.size == 0:
                    continue
                c = cv2.resize(c, (T, T), interpolation=cv2.INTER_AREA)
                cv2.putText(c, "f%d" % i, (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.32,
                            (0, 255, 255), 1)
                got.setdefault(tid, []).append(c)
        i += 1
    pr.stdout.close()
    pr.wait()
    for k, t in enumerate(trk):
        tiles = got.get(t["id"], [])
        while len(tiles) < PER:
            tiles.append(np.zeros((T, T, 3), np.uint8))
        hdr = np.zeros((T, 320, 3), np.uint8)
        lab = [name.split("_")[0] + "  " + vid if k == 0 else "",
               "trk %d  f%d-%d  n=%d" % (t["id"], t["f0"], t["f1"], t["n"]),
               "size %.0f  travel %.0f" % (t["size_mean"], t["travel"])]
        for j, txt in enumerate(lab):
            cv2.putText(hdr, txt, (8, 26 + j * 26), cv2.FONT_HERSHEY_SIMPLEX, 0.48,
                        (0, 255, 255) if j == 0 else (190, 190, 190), 1, cv2.LINE_AA)
        rows.append(np.hstack([hdr] + tiles[:PER]))

Wm = max(r.shape[1] for r in rows)
rows = [np.pad(r, ((0, 0), (0, Wm - r.shape[1]), (0, 0))) for r in rows]
cv2.imwrite(DST, np.vstack(rows))
print("rows", len(rows), "->", DST)
