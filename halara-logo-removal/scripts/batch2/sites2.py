"""Collapse every detector's spots for one video into SITES, then sheet them.

A site is one physical thing the camera saw - a waistband mark, a fingernail, a
lamp - however many frames it appears in and however many of the three
detectors fired on it. Three passes over a 40-second clip emit several thousand
spots and the linker turns those into 300-450 tracks per detector, which is not
something an eye can get through for 44 videos. Clustering by position and size
gets it to a couple of dozen rows.

This is a change of VIEW, not a filter. Nothing is dropped on length or score:
the linker's own docstring records why - on #09 of the first batch the false
positive (a teal cushion) outlived the real roundel and scored about the same,
so any automatic strength rule that kills the cushion kills the logo too. Every
site reaches the sheet; the eye decides. Sorting by frame count only chooses
the order they are looked at.

Usage:  sites2.py sites VID            -> work/sites_b2/VID.json
        sites2.py sheet  VID [path]    -> work/sheet_b2/VID_*.png
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
VID = os.path.join(HERE, "videos")
DET = os.path.join(W, "det_b2")
SITES = os.path.join(W, "sites_b2"); os.makedirs(SITES, exist_ok=True)
SHEET = os.path.join(W, "sheet_b2"); os.makedirs(SHEET, exist_ok=True)
TAGS = ("g42", "g36", "disc", "stroke")


def build(vid, det=None, out=None):
    det = det or DET
    pool = []
    for tag in TAGS:
        p = os.path.join(det, "%s_%s.json" % (vid, tag))
        if not os.path.exists(p):
            continue
        for f, lst in json.load(open(p)).items():
            for s in lst:
                pool.append((int(f), float(s["x"]), float(s["y"]),
                             float(s["bw"]), float(s["bh"]),
                             float(s.get("score", 0.0)), tag))
    pool.sort(key=lambda r: r[0])
    sites = []
    for f, x, y, bw, bh, sc, tag in pool:
        sz = max(bw, bh)
        best, bd = None, 1e9
        for st in sites:
            cx, cy, cs = st["cx"], st["cy"], st["cs"]
            tol = max(20.0, 0.65 * max(sz, cs))
            d = ((cx - x) ** 2 + (cy - y) ** 2) ** 0.5
            r = max(sz, cs) / max(1.0, min(sz, cs))
            if d <= tol and r <= 1.8 and d < bd:
                best, bd = st, d
        if best is None:
            sites.append({"cx": x, "cy": y, "cs": sz, "k": 1,
                          "pts": [[f, x, y, bw, bh, sc, tag]]})
        else:
            k = best["k"] + 1
            best["cx"] += (x - best["cx"]) / k
            best["cy"] += (y - best["cy"]) / k
            best["cs"] += (sz - best["cs"]) / k
            best["k"] = k
            best["pts"].append([f, x, y, bw, bh, sc, tag])
    # Split each site where it goes quiet. Position alone merged the confirmed
    # rank-14 hip glyph (f205-235) with something else at the same spot near
    # f78, and the merged site's peak-score frame then showed the wrong object.
    # Same place at a different time is not the same thing.
    GAP = 25
    runs = []
    for st in sites:
        pts = sorted(st["pts"], key=lambda p: p[0])
        cur = [pts[0]]
        for p in pts[1:]:
            if p[0] - cur[-1][0] > GAP:
                runs.append(cur); cur = [p]
            else:
                cur.append(p)
        runs.append(cur)

    res = []
    for i, pts in enumerate(runs):
        fs = sorted({p[0] for p in pts})
        scs = [p[5] for p in pts]
        xs = [p[1] for p in pts]; ys = [p[2] for p in pts]
        szs = [max(p[3], p[4]) for p in pts]
        res.append({
            "id": i, "nframes": len(fs), "nspots": len(pts),
            "f0": fs[0], "f1": fs[-1], "span": fs[-1] - fs[0] + 1,
            "cx": round(sum(xs) / len(xs), 1), "cy": round(sum(ys) / len(ys), 1),
            "size": round(sum(szs) / len(szs), 1),
            "score_mean": round(sum(scs) / len(scs), 3), "score_max": round(max(scs), 3),
            "travel": round(((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2) ** 0.5, 1),
            "tags": sorted({p[6] for p in pts}),
            "frames": fs,
            "pts": pts,
        })
    res.sort(key=lambda s: -s["nframes"])
    for i, s in enumerate(res):
        s["id"] = i
    json.dump(res, open(out or os.path.join(SITES, vid + ".json"), "w"))
    print("%s  %d spots -> %d sites  (top: %s)" % (
        vid, len(pool), len(res),
        ", ".join("#%d n=%d %s" % (s["id"], s["nframes"], "/".join(s["tags"]))
                  for s in res[:6])))
    return res


CROPS = 5
TH = 104          # thumbnail edge
LAB = 188         # label column width
PER = 20          # sites per sheet page


def grab(path, wanted):
    """One sequential decode; return {frame_index: image} for the wanted set."""
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    need = set(wanted)
    last = max(need) if need else 0
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                          "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    got, i = {}, 0
    while i <= last:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        if i in need:
            got[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    p.stdout.close(); p.kill()
    return got, w, h


def sheet(vid, path=None, sfile=None, tag=""):
    path = path or os.path.join(VID, vid + ".mp4")
    sites = json.load(open(sfile or os.path.join(SITES, vid + ".json")))
    picks = {}
    for s in sites:
        fs = s["frames"]
        picks[s["id"]] = sorted({fs[int(round(k * (len(fs) - 1) / max(1, CROPS - 1)))]
                                 for k in range(min(CROPS, len(fs)))})
    frames, w, h = grab(path, {f for v in picks.values() for f in v})
    pos = {}
    for s in sites:
        for p in s["pts"]:
            pos.setdefault((s["id"], p[0]), p)

    made = []
    for page in range(0, len(sites), PER):
        chunk = sites[page:page + PER]
        img = np.full((TH * len(chunk), LAB + TH * CROPS, 3), 24, np.uint8)
        for r, s in enumerate(chunk):
            y0 = r * TH
            cv2.putText(img, "site %d  n=%d/%d" % (s["id"], s["nframes"], s["span"]),
                        (6, y0 + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.44, (255, 255, 255), 1)
            cv2.putText(img, "f%d-%d sz%.0f tr%.0f" % (s["f0"], s["f1"], s["size"], s["travel"]),
                        (6, y0 + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (170, 210, 255), 1)
            cv2.putText(img, "%s mx%.2f" % ("/".join(s["tags"]), s["score_max"]),
                        (6, y0 + 62), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (160, 255, 170), 1)
            cv2.putText(img, "xy %d,%d" % (s["cx"], s["cy"]),
                        (6, y0 + 82), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (200, 200, 200), 1)
            for c, f in enumerate(picks[s["id"]]):
                fr = frames.get(f)
                if fr is None:
                    continue
                p = pos.get((s["id"], f))
                cx, cy, bw, bh = (p[1], p[2], p[3], p[4]) if p else \
                                 (s["cx"], s["cy"], s["size"], s["size"])
                R = int(max(bw, bh) * 1.5) + 10
                x0, x1 = int(max(0, cx - R)), int(min(w, cx + R))
                yy0, yy1 = int(max(0, cy - R)), int(min(h, cy + R))
                if x1 - x0 < 4 or yy1 - yy0 < 4:
                    continue
                sub = cv2.resize(fr[yy0:yy1, x0:x1], (TH - 6, TH - 6),
                                 interpolation=cv2.INTER_NEAREST)
                img[y0 + 3:y0 + TH - 3, LAB + c * TH + 3:LAB + c * TH + TH - 3] = sub
                cv2.putText(img, str(f), (LAB + c * TH + 6, y0 + TH - 8),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.36, (90, 255, 255), 1)
            cv2.line(img, (0, y0), (img.shape[1], y0), (70, 70, 70), 1)
        dst = os.path.join(SHEET, "%s%s_p%d.png" % (vid, tag, page // PER))
        cv2.imwrite(dst, img)
        made.append(dst)
    print("%s -> %d sheet(s), %d sites" % (vid, len(made), len(sites)))
    return made


if __name__ == "__main__":
    cmd, vid = sys.argv[1], sys.argv[2]
    if cmd == "sites":
        build(vid)
    else:
        sheet(vid, sys.argv[3] if len(sys.argv) > 3 else None)
