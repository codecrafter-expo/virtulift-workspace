"""Re-track only the videos human review confirmed actually carry a Halara logo."""
import os, sys, json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); PY=sys.executable
OUT=os.path.join(HERE,"work","tracks2"); os.makedirs(OUT,exist_ok=True)
# rank -> video id, for the 7 confirmed by eye
TRUE={1:"7579050132944014605",3:"7572072268587715895",10:"7442724689773858078",
      11:"7577221092314451231",15:"7572726480719875341",16:"7601616411261275447",
      20:"7573443558061919502"}
def run(item):
    rank,vid=item
    dst=os.path.join(OUT,f"track9_{vid}.json")
    if os.path.exists(dst): return (rank,vid,0.0,"cached")
    t0=time.time()
    r=subprocess.run([PY,"-I",os.path.join(HERE,"track9.py"),vid,
        os.path.join(HERE,"videos",vid+".mp4"),"tpl_A.png,tpl_C.png,tpl_B2.png",
        "0.20","0.80","28","6","0.58","8"],cwd=HERE,capture_output=True,text=True,timeout=7200)
    src=os.path.join(HERE,f"track9_{vid}.json")
    if os.path.exists(src): os.replace(src,dst)
    note=(r.stdout or "").strip().split("\n")[0][:110] or (r.stderr or "")[-110:]
    return (rank,vid,time.time()-t0,note)
res=[]
with ThreadPoolExecutor(max_workers=3) as ex:
    for rank,vid,dt,note in ex.map(run, sorted(TRUE.items())):
        res.append({"rank":rank,"vid":vid,"secs":round(dt,1),"note":note})
        print(f"  #{rank:<3} {vid} {dt/60:5.1f} min  {note}",flush=True)
json.dump(res,open(os.path.join(HERE,"work","retrack_timing.json"),"w"),indent=1)
print(f"\nTOTAL {sum(r['secs'] for r in res)/60:.1f} min")
