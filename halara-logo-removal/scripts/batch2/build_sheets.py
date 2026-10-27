"""Contact sheet per delivered render, from the residual scan.

Every real defect on this job was found by looking at a sheet, never by a
detector reporting itself clean, so the scan's output is only a shortlist of
places to look.
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
RD = os.path.join(HERE, "work", "rmarks")
SH = os.path.join(HERE, "work", "rsheets"); os.makedirs(SH, exist_ok=True)
OUT = sys.argv[1]
NCOL, NROW, T = 14, 11, 104

files = {f.split("_")[1]: (f, os.path.join(OUT, f))
         for f in os.listdir(OUT) if f.endswith("_clean.mp4")}

for jf in sorted(os.listdir(RD)):
    vid = jf[:-5]
    if vid not in files:
        continue
    name, path = files[vid]
    dst = os.path.join(SH, name.replace("_clean.mp4", "_sheet.png"))
    if os.path.exists(dst):
        continue
    rec = json.load(open(os.path.join(RD, jf)))
    det = rec["det"]
    items = [(int(f), d) for f, v in det.items() for d in v]
    if not items:
        print(f"{name}: no detections at all"); continue
    items.sort(key=lambda t: (-t[1]["score"], t[0]))
    top = items[:NCOL*NROW//2]                      # the most logo-like
    rest = items[NCOL*NROW//2:]
    if rest:                                        # plus an even spread of the rest
        step = max(1, len(rest)//(NCOL*NROW - len(top)))
        top += rest[::step][:NCOL*NROW - len(top)]
    want = {}
    for f, d in top: want.setdefault(f, []).append(d)

    s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","json",path],
        capture_output=True,text=True).stdout)["streams"][0]
    w, h = int(s["width"]), int(s["height"])
    pr = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","bgr24","-"],
                          stdout=subprocess.PIPE, bufsize=w*h*3*8)
    n = w*h*3; i = 0; tiles = []
    mx = max(want)
    while i <= mx:
        b = pr.stdout.read(n)
        if len(b) < n: break
        if i in want:
            fr = np.frombuffer(b,np.uint8).reshape(h,w,3)
            for d in want[i]:
                r = int(max(d["bw"], d["bh"]) * 1.45) + 8
                c = fr[max(0,d["y"]-r):min(h,d["y"]+r), max(0,d["x"]-r):min(w,d["x"]+r)]
                if c.size == 0: continue
                c = cv2.resize(c,(T,T),interpolation=cv2.INTER_AREA)
                cv2.putText(c,str(i),(2,11),cv2.FONT_HERSHEY_SIMPLEX,0.33,(0,255,255),1)
                cv2.putText(c,"%.2f"%d["score"],(2,T-3),cv2.FONT_HERSHEY_SIMPLEX,0.33,(255,140,0),1)
                tiles.append(c)
        i += 1
    pr.stdout.close(); pr.wait()
    rows = []
    for k in range(0,len(tiles),NCOL):
        row = tiles[k:k+NCOL]
        while len(row) < NCOL: row.append(np.zeros((T,T,3),np.uint8))
        rows.append(np.hstack(row))
    cv2.imwrite(dst, np.vstack(rows))
    print(f"{name}: {len(items)} detections, sheet shows {len(tiles)} -> {os.path.basename(dst)}")
