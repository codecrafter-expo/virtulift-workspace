"""Very tight, heavily magnified crops - the last word on whether a blob is the mark."""
import sys, json, subprocess
import numpy as np, cv2
vid, outp = sys.argv[1], sys.argv[2]
pts = json.loads(sys.argv[3])
HALF = int(sys.argv[4]) if len(sys.argv) > 4 else 26
Z = 10
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w, h = int(s["width"]), int(s["height"])
want = {p[0]: p for p in pts}
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE, bufsize=w*h*3*8)
n = w*h*3; i = 0; tiles = []
mx = max(want)
while i <= mx:
    b = pr.stdout.read(n)
    if len(b) < n: break
    if i in want:
        f, x, y = want[i][0], want[i][1], want[i][2]
        fr = np.frombuffer(b,np.uint8).reshape(h,w,3)
        c = fr[max(0,y-HALF):min(h,y+HALF), max(0,x-HALF):min(w,x+HALF)]
        c = cv2.resize(c,(HALF*2*Z,HALF*2*Z),interpolation=cv2.INTER_NEAREST)
        cv2.putText(c,"f%d (%d,%d)"%(f,x,y),(6,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
        tiles.append(c)
    i += 1
pr.stdout.close(); pr.wait()
cv2.imwrite(outp, np.hstack(tiles) if tiles else np.zeros((10,10,3),np.uint8))
print("tiles",len(tiles),"->",outp)
