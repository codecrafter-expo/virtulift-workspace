"""Draw detections on whole frames, so recall and precision can be judged against
the actual picture rather than against a crop sheet."""
import sys, os, json, subprocess
import numpy as np, cv2

vid, detp, out = sys.argv[1], sys.argv[2], sys.argv[3]
frames = sorted(json.loads(sys.argv[4]))
SC = float(sys.argv[5]) if len(sys.argv) > 5 else 0.52
det = json.load(open(detp))
s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
    "-show_entries", "stream=width,height", "-of", "json", vid],
    capture_output=True, text=True).stdout)["streams"][0]
w, h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", vid, "-f", "rawvideo",
                       "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                      bufsize=w * h * 3 * 8)
n = w * h * 3
i = 0
tiles = []
W = set(frames)
mx = max(frames)
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n:
        break
    if i in W:
        f = np.frombuffer(b, np.uint8).reshape(h, w, 3).copy()
        for d in det.get(str(i), []):
            r = int(max(d.get("bw", 20), d.get("bh", 20)) / 2) + 4
            cv2.circle(f, (int(d["x"]), int(d["y"])), r, (0, 255, 255), 2)
        cv2.putText(f, "f%d  n=%d" % (i, len(det.get(str(i), []))), (10, 34),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
        tiles.append(cv2.resize(f, (int(w * SC), int(h * SC)), interpolation=cv2.INTER_AREA))
    i += 1
pr.stdout.close()
pr.wait()
cv2.imwrite(out, np.hstack(tiles))
print("wrote", out)
