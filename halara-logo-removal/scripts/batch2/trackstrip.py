"""Show what a track actually followed, at the box it followed it to.

A seeded tracker will report a confident run whether it held the mark or slid
onto the fabric beside it, and the run length alone cannot tell the two apart -
rank 65's track claimed every one of 161 frames when the reader had seen the
mark in three. So look: crop each keyframe at its own tracked box, enlarge, and
lay them out in order. A good track shows the same mark in every tile; a slide
shows it leave.

Usage: trackstrip.py TRACK.json VIDEO OUT.png
"""
import os, sys, json, subprocess
import numpy as np, cv2

CELL = 150
COLS = 10


def main(tj, vid, outp):
    rec = json.load(open(tj))
    kf = rec["keyframes"]
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", vid],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    want = {k["f"]: k["box"] for k in kf}
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 8)
    n = w * h * 3
    tiles, i, last = [], 0, max(want)
    while i <= last:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i in want:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            x0, y0, x1, y1 = [int(v) for v in want[i]]
            pad = 14
            crop = f[max(0, y0 - pad):min(h, y1 + pad), max(0, x0 - pad):min(w, x1 + pad)]
            if crop.size:
                k = min((CELL - 18) / float(crop.shape[1]), (CELL - 18) / float(crop.shape[0]))
                rs = cv2.resize(crop, (max(1, int(crop.shape[1] * k)),
                                       max(1, int(crop.shape[0] * k))),
                                interpolation=cv2.INTER_CUBIC)
                cell = np.full((CELL, CELL, 3), 22, np.uint8)
                oy = (CELL - rs.shape[0]) // 2 + 6
                ox = (CELL - rs.shape[1]) // 2
                cell[oy:oy + rs.shape[0], ox:ox + rs.shape[1]] = rs
                cv2.putText(cell, str(i), (4, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42,
                            (60, 255, 255), 1)
                tiles.append(cell)
        i += 1
    dec.stdout.close(); dec.kill()
    if not tiles:
        print("no tiles"); return
    rows = []
    for s in range(0, len(tiles), COLS):
        grp = tiles[s:s + COLS]
        while len(grp) < COLS:
            grp.append(np.full((CELL, CELL, 3), 18, np.uint8))
        rows.append(np.hstack(grp))
    body = np.vstack(rows)
    head = np.full((28, body.shape[1], 3), 18, np.uint8)
    cv2.putText(head, "%s  f%d-%d  %d keyframes" % (rec.get("label", ""), rec["f0"],
                rec["f1"], len(kf)), (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 1)
    cv2.imwrite(outp, np.vstack([head, body]))
    print(outp)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
