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

# "No paint file" means one of two opposite things, and conflating them is how a
# logo ships under a clean label. Either nothing was ever found on that video,
# or something WAS confirmed and then could not be located well enough to paint
# - paintlist refuses those rather than guessing a box. The refusals are in its
# report, so read them and let a refused video stop the run instead of being
# copied through with "nothing to remove" beside its name.
report = {}
rp = os.path.join(paints, "_report.json")
if os.path.exists(rp):
    report = json.load(open(rp, encoding="utf-8"))
blocked = {}
for r in (report.get("_refused") or []):
    blocked.setdefault(str(r.get("vid")), []).append(
        "f%s: %s" % (r.get("frame"), str(r.get("why"))[:60]))
short = {v: d["uncovered"] for v, d in report.items()
         if v != "_refused" and isinstance(d, dict) and d.get("uncovered")}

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
    if vid in blocked:
        res.append({"rank": rank, "vid": vid, "ok": False,
                    "action": "BLOCKED: %d confirmed mark(s) could not be located"
                              % len(blocked[vid]), "blocked": blocked[vid]})
        print("  #%-3d %s  BLOCKED - %d confirmed mark(s) not located, nothing "
              "written" % (rank, vid, len(blocked[vid])), flush=True)
        for b in blocked[vid]:
            print("        " + b, flush=True)
        continue
    if not tj and not has:
        shutil.copy2(src, dst)
        res.append({"rank": rank, "vid": vid, "action": "copied (nothing to remove)",
                    "secs": round(time.time() - t0, 1)})
        print("  #%-3d %s  COPIED (nothing found by any band)" % (rank, vid), flush=True)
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
# A rendered video with uncovered frames is not a failure - the mark may really
# have left the shot - but it is not a clean bill of health either, and the one
# place it must not go unsaid is the run that produces the deliverable.
if short:
    print("\n%d video(s) rendered with frames a reviewer reported but no checked "
          "track covered. These are not painted there:" % len(short), flush=True)
    for v, u in sorted(short.items()):
        print("  %s: %s" % (v, ", ".join("f%d-%d (%d)" % tuple(g) for g in u)), flush=True)
if blocked:
    print("\n%d video(s) BLOCKED and not written at all. Locate their marks, "
          "re-run paintlist, then re-run this." % len(blocked), flush=True)
