"""Re-sweep both batches at the scale that was measured to work.

Order matters: batch 2 first, because that is the delivery being built, then
the first batch's twenty finished renders, which were signed off against
detectors since measured blind to this class of mark.

Usage: gsweep2_batch.py BATCH.json RENDER_DIR
"""
import os, sys, json, glob, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gsweep2

VID = os.path.join(HERE, "videos")


def done(vid, tag=""):
    return os.path.exists(os.path.join(gsweep2.OUT, "%s%s_p00.png" % (vid, tag)))


batch = json.load(open(sys.argv[1], encoding="utf-8"))
for r in sorted(batch, key=lambda x: x["rank"]):
    vid = str(r["vid"])
    p = os.path.join(VID, vid + ".mp4")
    if not os.path.exists(p) or done(vid):
        continue
    t0 = time.time()
    try:
        pages = gsweep2.main(vid, 4)
        print("  #%-3s %s -> %d page(s) (%.0fs)" % (r["rank"], vid, len(pages), time.time() - t0), flush=True)
    except Exception as e:
        print("  #%-3s %s FAILED %s" % (r["rank"], vid, str(e)[:90]), flush=True)
print("DONE batch2", flush=True)

for p in sorted(glob.glob(os.path.join(sys.argv[2], "*.mp4"))):
    name = os.path.basename(p)[:-4]
    if done("b1_" + name):
        continue
    t0 = time.time()
    try:
        pages = gsweep2.main("b1_" + name, 4, p)
        print("  b1 %s -> %d page(s) (%.0fs)" % (name, len(pages), time.time() - t0), flush=True)
    except Exception as e:
        print("  b1 %s FAILED %s" % (name, str(e)[:90]), flush=True)
print("DONE all", flush=True)
