"""Render batch 2: cuts, caption masks and tracked marks, one encode per video.

A video with nothing to remove is copied rather than re-encoded. Ten of the
forty-four have no spoken mention and no mark found, and re-encoding them would
cost a generation of quality to change nothing.

Usage: render_b2.py OUTDIR [PLAN.json]
"""
import os, sys, json, shutil, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = "C:/Users/keita/.venvs/video-edit/Scripts/python.exe"
OUT = sys.argv[1]
PLAN = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "plan2_final.json")
os.makedirs(OUT, exist_ok=True)

plan = json.load(open(PLAN))
batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
paints = os.path.join(HERE, "work", "paint_b2")

res = []
for m in sorted(batch, key=lambda x: x["rank"]):
    vid, rank = str(m["vid"]), m["rank"]
    src = os.path.join(HERE, "videos", vid + ".mp4")
    if not os.path.exists(src):
        res.append({"rank": rank, "vid": vid, "action": "SOURCE MISSING"})
        print("  #%-3d %s  SOURCE MISSING" % (rank, vid), flush=True)
        continue
    dst = os.path.join(OUT, "%02d_%s_clean.mp4" % (rank, vid))
    tj = os.path.join(paints, vid + ".json")
    tj = tj if os.path.exists(tj) else ""
    ent = plan.get(vid) or {}
    has = isinstance(ent, dict) and (ent.get("cuts") or ent.get("masks"))
    t0 = time.time()
    if not tj and not has:
        shutil.copy2(src, dst)
        res.append({"rank": rank, "vid": vid, "action": "copied (nothing to remove)",
                    "secs": round(time.time() - t0, 1)})
        print("  #%-3d %s  COPIED (nothing to remove)" % (rank, vid), flush=True)
        continue
    r = subprocess.run([PY, "-I", os.path.join(HERE, "render3.py"), vid, src, tj, PLAN, dst],
                       capture_output=True, text=True, timeout=7200)
    line = (r.stdout or "").strip().split("\n")[-1] if r.stdout else (r.stderr or "")[-160:]
    ok = os.path.exists(dst) and os.path.getsize(dst) > 10000
    res.append({"rank": rank, "vid": vid, "action": line[:160], "ok": ok,
                "cuts": len(ent.get("cuts") or []), "masks": len(ent.get("masks") or []),
                "paint": bool(tj), "secs": round(time.time() - t0, 1)})
    print("  #%-3d %s  %s%s  (%.1f min)"
          % (rank, vid, line[:110], "" if ok else "   <-- NO OUTPUT",
             (time.time() - t0) / 60), flush=True)

json.dump(res, open(os.path.join(HERE, "work", "render_b2_report.json"), "w"), indent=1)
bad = [x for x in res if x.get("ok") is False or "MISSING" in str(x.get("action"))]
print("\n%d video(s), %.1f min total, %d problem(s)"
      % (len(res), sum(x.get("secs", 0) for x in res) / 60, len(bad)), flush=True)
for x in bad:
    print("  PROBLEM #%s %s: %s" % (x["rank"], x["vid"], x.get("action")), flush=True)
