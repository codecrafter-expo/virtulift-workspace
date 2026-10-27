"""Run the badge tracker over every downloaded video, bounded parallelism.
Writes one track9_<vid>.json per video plus a timing report."""
import os, sys, glob, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor

HERE=os.path.dirname(os.path.abspath(__file__))
VID=os.path.join(HERE,"videos"); W=os.path.join(HERE,"work","tracks")
PY=sys.executable
os.makedirs(W,exist_ok=True)

def run(p):
    vid=os.path.splitext(os.path.basename(p))[0]
    dst=os.path.join(W,f"track9_{vid}.json")
    if os.path.exists(dst): return (vid,0.0,"cached")
    t0=time.time()
    r=subprocess.run([PY,"-I",os.path.join(HERE,"track9.py"),vid,p,
                      "tpl_A.png,tpl_C.png,tpl_B2.png","0.20","0.80","28","6","0.58","8"],
                     cwd=HERE,capture_output=True,text=True,timeout=7200)
    dt=time.time()-t0
    src=os.path.join(HERE,f"track9_{vid}.json")
    if os.path.exists(src): os.replace(src,dst)
    tail=(r.stdout or "").strip().split("\n")
    note=tail[0][:110] if tail and tail[0] else (r.stderr or "")[-110:]
    return (vid,dt,note)

files=sorted(glob.glob(os.path.join(VID,"*.mp4")))
print(f"tracking {len(files)} videos, 3 at a time",flush=True)
res=[]
with ThreadPoolExecutor(max_workers=3) as ex:
    for vid,dt,note in ex.map(run,files):
        res.append({"vid":vid,"secs":round(dt,1),"note":note})
        print(f"  {vid} {dt/60:6.1f} min  {note}",flush=True)
json.dump(res,open(os.path.join(HERE,"work","track_timing.json"),"w"),indent=1)
tot=sum(r["secs"] for r in res)
print(f"\nTOTAL tracking wall time: {tot/60:.1f} min (sum of per-video, 3x parallel)")
