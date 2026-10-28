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
SKIP_EXISTING = "--skip-existing" in sys.argv
x_rank = lambda m: m["rank"]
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
# Order by grade, not by rank: the videos with nothing outstanding come out
# first so they can ship while the rest are still encoding, then the partials
# ordered by how few frames are still unresolved, then the ones with confirmed
# marks and no usable paint at all.
def _grade(m):
    v = str(m["vid"])
    e = plan.get(v) if isinstance(plan.get(v), dict) else {}
    pj = os.path.join(paints, v + ".json")
    hp = os.path.exists(pj)
    if v in blocked and not hp:
        return (2, 0)
    if v in blocked or v in short:
        miss = sum(g[2] for g in short.get(v, []))
        return (1, miss)
    return (0, 0)


for m in sorted(batch, key=lambda x: (_grade(x), x["rank"])):
    _dst = os.path.join(OUT, "%02d_%s_clean.mp4" % (x_rank(m), str(m["vid"])))
    if SKIP_EXISTING and os.path.exists(_dst) and os.path.getsize(_dst) > 10000:
        print("  #%-3d %s  already rendered, skipped" % (x_rank(m), m["vid"]), flush=True)
        continue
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
    # Grade, do not block.
    #
    # The first version refused to write anything for a video with a refused
    # track. That is the right instinct and the wrong lever: 18 of the 25
    # videos that HAVE good paint also have a refused track somewhere, so
    # blocking would have withheld them all and delivered nothing. A video with
    # three marks painted and one unlocated mark is better than no video, as
    # long as nobody is told it is finished.
    #
    # So everything renderable renders, and the grade travels with it:
    #
    #   complete  every confirmed mark on this video was located and painted
    #   partial   some were painted, some could not be located
    #   unpainted confirmed marks exist and NONE could be located
    #
    # render_manifest.json carries the grade, and the run prints the partial
    # and unpainted lists at the end so they cannot be mistaken for clean.
    grade = "complete"
    if vid in blocked:
        grade = "partial" if tj else "unpainted"
    if vid in short:
        grade = "partial" if grade == "complete" else grade
    if not tj and not has:
        shutil.copy2(src, dst)
        res.append({"rank": rank, "vid": vid, "grade": grade,
                    "action": "copied (nothing found by any band)",
                    "secs": round(time.time() - t0, 1)})
        print("  #%-3d %s  COPIED (nothing found by any band)" % (rank, vid), flush=True)
        continue
    r = subprocess.run([PY, "-I", os.path.join(HERE, "render3.py"), vid, src, tj, PLAN, dst],
                       capture_output=True, text=True, timeout=7200)
    line = (r.stdout or "").strip().split("\n")[-1] if r.stdout else (r.stderr or "")[-160:]
    ok = os.path.exists(dst) and os.path.getsize(dst) > 10000
    res.append({"rank": rank, "vid": vid, "grade": grade,
                "action": line[:160], "ok": ok,
                "unlocated": blocked.get(vid, []),
                "cuts": len(ent.get("cuts") or []), "masks": len(ent.get("masks") or []),
                "paint": bool(tj), "secs": round(time.time() - t0, 1)})
    print("  #%-3d %s  [%s] %s%s  (%.1f min)"
          % (rank, vid, grade, line[:92], "" if ok else "   <-- NO OUTPUT",
             (time.time() - t0) / 60), flush=True)

json.dump(res, open(os.path.join(HERE, "work", "render_b2_report.json"), "w"), indent=1)
man = {"complete": [], "partial": [], "unpainted": []}
for x in res:
    g = x.get("grade")
    if g in man:
        man[g].append({"rank": x["rank"], "vid": x["vid"],
                       "unlocated": len(x.get("unlocated") or [])})
json.dump(man, open(os.path.join(HERE, "work", "render_manifest.json"), "w"), indent=1)
print("")
print("GRADES: %d complete, %d partial, %d with confirmed marks and no paint"
      % (len(man["complete"]), len(man["partial"]), len(man["unpainted"])), flush=True)
for g in ("partial", "unpainted"):
    if man[g]:
        print("  %s: %s" % (g, ", ".join("#%s" % m["rank"] for m in man[g])), flush=True)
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
# This said those videos were "BLOCKED and not written at all" while all 44
# sat on disk. The line belonged to the earlier version that genuinely refused
# to render a video carrying an unlocated mark; when that was replaced with
# grading, the message survived and started contradicting the files. It would
# have sent someone hunting for 24 missing videos that were never missing.
if blocked:
    ranks = sorted({str(x["rank"]) for x in res if str(x.get("vid")) in blocked})
    print("\n%d video(s) WERE rendered but carry at least one confirmed mark "
          "that could not be located, so they are graded partial, not clean: %s"
          % (len(blocked), ", ".join("#" + r for r in ranks)), flush=True)
    print("   To finish them: locate those marks, re-run paintlist, re-render.",
          flush=True)
