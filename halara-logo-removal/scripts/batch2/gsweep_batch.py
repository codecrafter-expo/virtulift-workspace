"""Run the garment sweep over a batch, one video at a time.

Stride 4 at 30fps samples about every 0.13s. The confirmed garment mark in the
first batch was on screen for 31 frames, so it lands in seven or eight tiles;
anything briefer than four frames could fall between samples, which is the
stated limit of this pass.

Usage: gsweep_batch.py BATCH.json [stride]
"""
import os, sys, json, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)          # -I drops the script dir from sys.path
import gsweep

VID = os.path.join(HERE, "videos")

batch = json.load(open(sys.argv[1], encoding="utf-8"))
stride = int(sys.argv[2]) if len(sys.argv) > 2 else 4
done = 0
for r in sorted(batch, key=lambda x: x["rank"]):
    vid = str(r["vid"])
    if not os.path.exists(os.path.join(VID, vid + ".mp4")):
        continue
    if os.path.exists(os.path.join(gsweep.OUT, "%s_s0.png" % vid)):
        continue
    t0 = time.time()
    try:
        pages = gsweep.main(vid, stride)
        done += 1
        print("  #%-3s %s -> %d page(s) (%.0fs)" % (r["rank"], vid, len(pages), time.time() - t0),
              flush=True)
    except Exception as e:
        print("  #%-3s %s FAILED %s" % (r["rank"], vid, str(e)[:90]), flush=True)
print("DONE. swept %d video(s)" % done)
