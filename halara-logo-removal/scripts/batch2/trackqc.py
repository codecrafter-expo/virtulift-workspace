"""One row per tracklet, six crops along it. Ruling a track in or out is one
decision; ruling 700 spots in or out is not a decision anyone makes well."""
import sys, json, subprocess
import numpy as np, cv2

vid, tj, outp = sys.argv[1], sys.argv[2], sys.argv[3]
NTRK = int(sys.argv[4]) if len(sys.argv) > 4 else 20
START = int(sys.argv[5]) if len(sys.argv) > 5 else 0
PER, T = 6, 112
tracks = json.load(open(tj))[START:START+NTRK]

want = {}
for t in tracks:
    pts = t["pts"]
    step = max(1, len(pts)//PER)
    for p in pts[::step][:PER]:
        want.setdefault(p[0], []).append((t["id"], p))

s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w, h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=w*h*3*8)
n = w*h*3; i = 0; got = {}
mx = max(want)
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i in want:
        fr = np.frombuffer(b,np.uint8).reshape(h,w,3)
        for tid, p in want[i]:
            _, x, y, bw, bh, sc = p
            r = int(max(bw,bh)*1.5)+8
            c = fr[max(0,y-r):min(h,y+r), max(0,x-r):min(w,x+r)]
            if c.size == 0: continue
            c = cv2.resize(c,(T,T),interpolation=cv2.INTER_AREA)
            cv2.putText(c,"f%d"%i,(2,11),cv2.FONT_HERSHEY_SIMPLEX,0.33,(0,255,255),1)
            got.setdefault(tid,[]).append(c)
    i += 1
pr.stdout.close(); pr.wait()

rows = []
for t in tracks:
    tiles = got.get(t["id"], [])
    while len(tiles) < PER: tiles.append(np.zeros((T,T,3),np.uint8))
    hdr = np.zeros((T,210,3),np.uint8)
    for j, txt in enumerate([
            "track %d" % t["id"],
            "f%d-%d  n=%d" % (t["f0"], t["f1"], t["n"]),
            "score %.2f" % t["score_mean"],
            "size %.0f  travel %.0f" % (t["size_mean"], t["travel"])]):
        cv2.putText(hdr, txt, (6, 24+j*24), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (0,255,255), 1)
    rows.append(np.hstack([hdr] + tiles[:PER]))
cv2.imwrite(outp, np.vstack(rows))
print("tracks shown", len(rows), "->", outp)
