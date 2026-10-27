"""Contact sheet of detector spots, evenly sampled, each crop labelled with its
frame and measurements so a bad rule can be traced back to a number."""
import sys, json, subprocess
import numpy as np, cv2

vid, dj, outp = sys.argv[1], sys.argv[2], sys.argv[3]
NCOL, NROW, T = 12, 10, 112
det = json.load(open(dj))
items = [(int(f), d) for f, v in det.items() for d in v]
items.sort(key=lambda t: t[0])
if len(items) > NCOL*NROW:
    step = len(items)/(NCOL*NROW)
    items = [items[int(i*step)] for i in range(NCOL*NROW)]
want = {}
for f, d in items: want.setdefault(f, []).append(d)

s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w, h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=w*h*3*8)
n = w*h*3; i = 0; tiles = []
mx = max(want) if want else -1
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i in want:
        fr = np.frombuffer(b,np.uint8).reshape(h,w,3)
        for d in want[i]:
            r = int(max(d.get("bw", d.get("r",10)*2), d.get("bh", d.get("r",10)*2)) * 1.5) + 10
            x0, y0 = max(0,d["x"]-r), max(0,d["y"]-r)
            x1, y1 = min(w,d["x"]+r), min(h,d["y"]+r)
            c = fr[y0:y1, x0:x1]
            if c.size == 0: continue
            c = cv2.resize(c, (T,T), interpolation=cv2.INTER_AREA)
            cv2.putText(c, str(i), (2,12), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0,255,255), 1)
            dim = f"{d['bw']}x{d['bh']}" if 'bw' in d else f"r{d.get('r',0):.0f}"
            cv2.putText(c, dim, (2,T-14), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (0,255,0), 1)
            tag = f"s{d['score']:.2f}" if 'score' in d else f"c{int(d.get('contrast',0))}"
            cv2.putText(c, tag, (2,T-3), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (255,128,0), 1)
            tiles.append(c)
    i += 1
pr.stdout.close(); pr.wait()
rows = []
for k in range(0, len(tiles), NCOL):
    row = tiles[k:k+NCOL]
    while len(row) < NCOL: row.append(np.zeros((T,T,3),np.uint8))
    rows.append(np.hstack(row))
cv2.imwrite(outp, np.vstack(rows) if rows else np.zeros((T,T,3),np.uint8))
print("tiles", len(tiles), "->", outp)
