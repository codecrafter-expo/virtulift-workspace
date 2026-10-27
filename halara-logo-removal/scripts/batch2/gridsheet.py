"""One tile per candidate site, at the frame where it scored highest.

Ordering cannot screen these. Measured against the one confirmed garment mark
in the first batch (rank 14, hip glyph, 31 frames): it clustered to a site with
8 detections, size 44, peak score 0.52 - and 57 other sites in the same video
share that profile. By frame count it sorts 95th of 225, by peak score 63rd.
No summary statistic puts it on a first page, so no top-N review would find it.

So nothing is ranked away. Every site in the candidate band gets a tile, and
the band is wide: anything of roughly logo size that scored at all, plus every
site the shape-only disc detector touched regardless of its size or score,
since the disc badge scores nothing against a glyph template.

One tile per site rather than a strip, because the question each one has to
answer is only "is that the mark" - the peak-score frame is the best single
look, and the full history is one command away for any tile worth a second one.

Usage: gridsheet.py VID [video_path] [sites.json] [outtag]
"""
import os, sys, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
VID = os.path.join(HERE, "videos")
SITES = os.path.join(W, "sites_b2")
OUT = os.path.join(W, "grid_b2"); os.makedirs(OUT, exist_ok=True)

TILE = 96
COLS = 8
ROWS = 6
PER = COLS * ROWS


def in_band(s):
    return (20 <= s["size"] <= 70 and s["score_max"] >= 0.45) or "disc" in s["tags"]


def main(vid, path=None, sfile=None, tag=""):
    path = path or os.path.join(VID, vid + ".mp4")
    sites = json.load(open(sfile or os.path.join(SITES, vid + ".json")))
    cand = [s for s in sites if in_band(s)]
    # best frame per candidate
    best = {}
    for s in cand:
        p = max(s["pts"], key=lambda q: q[5])
        best[s["id"]] = p
    need = {p[0] for p in best.values()}

    pr = os.popen('ffprobe -v error -select_streams v:0 -show_entries stream=width,height '
                  '-of csv=p=0 "%s"' % path).read().strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    import subprocess
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    frames, i, last = {}, 0, (max(need) if need else -1)
    while i <= last:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i in need:
            frames[i] = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        i += 1
    dec.stdout.close(); dec.kill()

    made, index = [], {}
    for page in range(0, len(cand), PER):
        chunk = cand[page:page + PER]
        rows = -(-len(chunk) // COLS)
        img = np.full((rows * TILE, COLS * TILE, 3), 20, np.uint8)
        for k, s in enumerate(chunk):
            r, c = divmod(k, COLS)
            p = best[s["id"]]
            f, cx, cy, bw, bh, sc = p[0], p[1], p[2], p[3], p[4], p[5]
            fr = frames.get(f)
            if fr is None:
                continue
            R = int(max(bw, bh) * 1.1) + 8
            x0, x1 = int(max(0, cx - R)), int(min(w, cx + R))
            y0, y1 = int(max(0, cy - R)), int(min(h, cy + R))
            if x1 - x0 < 4 or y1 - y0 < 4:
                continue
            sub = cv2.resize(fr[y0:y1, x0:x1], (TILE - 2, TILE - 2),
                             interpolation=cv2.INTER_CUBIC)
            img[r * TILE + 1:r * TILE + TILE - 1, c * TILE + 1:c * TILE + TILE - 1] = sub
            cv2.putText(img, str(s["id"]), (c * TILE + 4, r * TILE + 13),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 3)
            cv2.putText(img, str(s["id"]), (c * TILE + 4, r * TILE + 13),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, (60, 255, 255), 1)
            index[s["id"]] = {"page": page // PER, "cell": k, "f": f,
                              "xy": [cx, cy], "size": round(max(bw, bh), 1),
                              "score": sc, "n": s["nframes"], "tags": s["tags"]}
        for r in range(rows + 1):
            cv2.line(img, (0, r * TILE), (COLS * TILE, r * TILE), (70, 70, 70), 1)
        for c in range(COLS + 1):
            cv2.line(img, (c * TILE, 0), (c * TILE, rows * TILE), (70, 70, 70), 1)
        dst = os.path.join(OUT, "%s%s_g%d.png" % (vid, tag, page // PER))
        cv2.imwrite(dst, img)
        made.append(dst)
    json.dump(index, open(os.path.join(OUT, "%s%s_index.json" % (vid, tag)), "w"), indent=0)
    print("%s: %d sites, %d candidates -> %d grid page(s)" % (vid, len(sites), len(cand), len(made)))
    return made


if __name__ == "__main__":
    main(sys.argv[1],
         sys.argv[2] if len(sys.argv) > 2 else None,
         sys.argv[3] if len(sys.argv) > 3 else None,
         sys.argv[4] if len(sys.argv) > 4 else "")
