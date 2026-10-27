"""Every Nth whole frame, tiled. For deciding where in a clip the garment is
even on screen, before asking where the mark is."""
import sys, json, subprocess
import numpy as np, cv2
vid, outp = sys.argv[1], sys.argv[2]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 10
COLS = int(sys.argv[4]) if len(sys.argv) > 4 else 10
TW = int(sys.argv[5]) if len(sys.argv) > 5 else 150
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w,h = int(s["width"]), int(s["height"])
th = int(TW*h/w)
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3; i=0; tiles=[]
while True:
    b=pr.stdout.read(n)
    if len(b)<n: break
    if i%STEP==0:
        f=np.frombuffer(b,np.uint8).reshape(h,w,3)
        t=cv2.resize(f,(TW,th),interpolation=cv2.INTER_AREA)
        cv2.putText(t,str(i),(3,13),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1)
        tiles.append(t)
    i+=1
pr.stdout.close(); pr.wait()
rows=[]
for k in range(0,len(tiles),COLS):
    row=tiles[k:k+COLS]
    while len(row)<COLS: row.append(np.zeros((th,TW,3),np.uint8))
    rows.append(np.hstack(row))
cv2.imwrite(outp,np.vstack(rows))
print("frames",i,"tiles",len(tiles),"->",outp)
