"""Write specific whole frames side by side, for judging what is in a gap."""
import sys, json, subprocess
import numpy as np, cv2
vid, outp = sys.argv[1], sys.argv[2]
want = sorted(json.loads(sys.argv[3]))
SC = float(sys.argv[4]) if len(sys.argv) > 4 else 0.45
s = json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
    "-show_entries","stream=width,height","-of","json",vid],
    capture_output=True,text=True).stdout)["streams"][0]
w,h = int(s["width"]), int(s["height"])
pr = subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-f","rawvideo","-pix_fmt","bgr24","-"],
                      stdout=subprocess.PIPE,bufsize=w*h*3*8)
n=w*h*3; i=0; tiles=[]; W=set(want); mx=max(want)
while i<=mx:
    b=pr.stdout.read(n)
    if len(b)<n: break
    if i in W:
        f=np.frombuffer(b,np.uint8).reshape(h,w,3)
        t=cv2.resize(f,(int(w*SC),int(h*SC)),interpolation=cv2.INTER_AREA)
        cv2.putText(t,str(i),(5,20),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,255),2)
        tiles.append(t)
    i+=1
pr.stdout.close(); pr.wait()
cv2.imwrite(outp, np.hstack(tiles)); print("wrote",outp,len(tiles))
