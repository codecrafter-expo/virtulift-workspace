"""Re-render the videos that gained a cut, from SOURCE rather than from the
delivered file, so each stays one generation from the original instead of two.

Output goes to a staging folder: a review pass is reading the delivered files
and would see frame numbers shift under it.
"""
import os, sys, json, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manifest import MANIFEST

HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
STAGE = os.path.join(HERE, "work", "staged"); os.makedirs(STAGE, exist_ok=True)
plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
only = set(sys.argv[1:]) or None

rows = []
for vid, m in sorted(MANIFEST.items(), key=lambda kv: kv[1]["rank"]):
    if only and vid not in only:
        continue
    e = plan.get(vid) or {}
    if not e.get("cuts"):
        continue
    rank = m["rank"]
    src = os.path.join(HERE, "videos", vid + ".mp4")
    dst = os.path.join(STAGE, f"{rank:02d}_{vid}_clean.mp4")
    tj = m["track"]
    if tj == "RETRACK":
        tj = os.path.join(HERE, "work", "tracks2", f"track9_{vid}.json")
    t0 = time.time()
    r = subprocess.run([PY, "-I", os.path.join(HERE, "render3.py"), vid, src, tj or "",
                        os.path.join(HERE, "plan.json"), dst],
                       capture_output=True, text=True, timeout=7200)
    line = (r.stdout or "").strip().split("\n")[-1] if r.stdout else (r.stderr or "")[-160:]
    rows.append({"rank": rank, "vid": vid, "line": line[:160], "secs": round(time.time()-t0, 1)})
    print(f"  #{rank:02d} {vid}  {line[:120]}  ({(time.time()-t0)/60:.1f} min)", flush=True)
json.dump(rows, open(os.path.join(HERE, "work", "cut_render_report.json"), "w"), indent=1)
print(f"\n{len(rows)} re-rendered, {sum(x['secs'] for x in rows)/60:.1f} min")
