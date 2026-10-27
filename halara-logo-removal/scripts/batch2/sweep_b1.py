"""Garment sweep over the FIRST batch's delivered renders.

Those twenty were signed off after a residual scan with the glyph-template and
disc detectors. Both are now measured as blind to the thin-stroke garment glyph
- zero detections across the 31 frames of the one confirmed example - so that
scan was evidence about the classes those detectors can see, and not about this
one. The marks that were found in the first batch came from looking, not from
the scan.

This re-looks at what was shipped, with the instrument that does see the class.

Usage: sweep_b1.py RENDER_DIR [stride]
"""
import os, sys, glob, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)          # -I drops the script dir from sys.path
import gsweep

SRC = sys.argv[1]
stride = int(sys.argv[2]) if len(sys.argv) > 2 else 4
for p in sorted(glob.glob(os.path.join(SRC, "*.mp4"))):
    name = os.path.basename(p).replace(".mp4", "")
    if os.path.exists(os.path.join(gsweep.OUT, "b1_%s_s0.png" % name)):
        continue
    t0 = time.time()
    try:
        pages = gsweep.main("b1_" + name, stride, p)
        print("  %s -> %d page(s) (%.0fs)" % (name, len(pages), time.time() - t0), flush=True)
    except Exception as e:
        print("  %s FAILED %s" % (name, str(e)[:90]), flush=True)
print("DONE b1 sweep")
