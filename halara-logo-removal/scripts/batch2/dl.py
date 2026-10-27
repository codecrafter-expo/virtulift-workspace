"""Download primed Kalodata videos; ffprobe-verify each has a real video stream."""
import json, os, subprocess, sys, time
import requests
HERE=os.path.dirname(os.path.abspath(__file__))
DEST=os.path.join(HERE,"videos")
rows=json.load(open(os.path.join(HERE,"top20.json"),encoding="utf-8"))

def has_video(p):
    try:
        r=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries",
            "stream=codec_type,width,height","-of","csv=p=0",p],capture_output=True,text=True,timeout=60)
        return "video" in (r.stdout or ""), (r.stdout or "").strip()
    except Exception as e:
        return False, str(e)[:60]

ok=fail=skip=0
for r in rows:
    vid=r["video_id"]; dst=os.path.join(DEST, vid+".mp4")
    if os.path.exists(dst) and has_video(dst)[0]:
        print(f"  skip  {vid} (have)"); skip+=1; continue
    url=f"https://live.kalocdn.com/video/{vid}.mp4"
    try:
        resp=requests.get(url,stream=True,timeout=180)
        if resp.status_code!=200:
            print(f"  FAIL  {vid} http {resp.status_code}"); fail+=1; continue
        n=0
        with open(dst,"wb") as f:
            for ch in resp.iter_content(1<<20):
                if ch: f.write(ch); n+=len(ch)
        good,info=has_video(dst)
        if good:
            print(f"  ok    {vid}  {n/1048576:6.1f} MB  {info}"); ok+=1
        else:
            print(f"  BAD   {vid} no video stream ({info})"); fail+=1
    except Exception as e:
        print(f"  ERR   {vid} {str(e)[:70]}"); fail+=1
    time.sleep(0.4)
print(f"\ndownloaded={ok} skipped={skip} failed={fail}")
