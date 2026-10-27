import os, sys, json, shutil, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manifest import MANIFEST
HERE=os.path.dirname(os.path.abspath(__file__)); PY=sys.executable
OUT=os.environ["OUTDIR"]; os.makedirs(OUT,exist_ok=True)
plan=json.load(open(os.path.join(HERE,"plan.json")))
res=[]
for vid,m in sorted(MANIFEST.items(), key=lambda kv: kv[1]["rank"]):
    rank=m["rank"]; src=os.path.join(HERE,"videos",vid+".mp4")
    dst=os.path.join(OUT,f"{rank:02d}_{vid}_clean.mp4")
    tj=m["track"]
    if tj=="RETRACK": tj=os.path.join(HERE,"work","tracks2",f"track9_{vid}.json")
    has_plan = vid in plan and (plan[vid].get("cuts") or plan[vid].get("masks"))
    t0=time.time()
    if not tj and not has_plan:
        shutil.copy2(src,dst)                      # nothing to remove: keep the original bit-for-bit
        res.append({"rank":rank,"vid":vid,"action":"copied (no Halara content)","secs":round(time.time()-t0,1)})
        print(f"  #{rank:<3} {vid}  COPIED (nothing to remove)",flush=True); continue
    r=subprocess.run([PY,"-I",os.path.join(HERE,"render3.py"),vid,src,tj or "",
                      os.path.join(HERE,"plan.json"),dst],capture_output=True,text=True,timeout=7200)
    line=(r.stdout or "").strip().split("\n")[-1] if r.stdout else (r.stderr or "")[-140:]
    res.append({"rank":rank,"vid":vid,"action":line[:140],"secs":round(time.time()-t0,1)})
    print(f"  #{rank:<3} {vid}  {line[:120]}  ({(time.time()-t0)/60:.1f} min)",flush=True)
json.dump(res,open(os.path.join(HERE,"work","render_report.json"),"w"),indent=1)
print(f"\nTOTAL render {sum(x['secs'] for x in res)/60:.1f} min for {len(res)} videos")
