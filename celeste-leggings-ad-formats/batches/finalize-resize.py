"""Downscale the reflowed renders to exact ad delivery dimensions.

Higgsfield returns 1792x2240 for 4:5, which is exactly 0.800 and resamples
straight down. Its 9:16 is 1520x2688, which is 0.5655 and NOT 1080/1920 =
0.5625 - resizing that to the target directly stretches the image half a
percent vertically. Small, but it is a distortion on type, and it is free to
avoid: scale to cover the target and centre-crop the 6px of surplus width.

  feed   1080x1350   Instagram and Facebook feed
  story  1080x1920   Instagram Stories and Reels (one master serves both)

Delivering at exactly 1080 wide matters: Meta resamples anything else on
upload, and a second resample on top of a model render is where type starts to
furr. LANCZOS down from a larger original is the sharpest path to that width.

usage: finalize-resize.py <src_dir> <out_dir> <feed|story>
"""
import os
import sys

from PIL import Image

SRC, OUT, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = (1080, 1350) if MODE == "feed" else (1080, 1920)

NAMES = ["static-floating", "static-selfie", "static-stack", "static-callout",
         "static-review", "static-offer", "oct12-callout-pockets",
         "oct12-callout-three-days", "oct12-review-true-to-size",
         "oct12-stretch-opacity", "oct12-offer-b1g1f"]

os.makedirs(OUT, exist_ok=True)
print("%s -> %dx%d" % (MODE, W, H))
for n in NAMES:
    src = os.path.join(SRC, n + ".jpg")
    im = Image.open(src)
    im.load()
    got = "%dx%d" % im.size
    im = im.convert("RGB")

    # Scale to COVER the target, then centre-crop. Never scale the two axes by
    # different factors - that is what distorts type.
    k = max(W / float(im.size[0]), H / float(im.size[1]))
    sw, sh = int(round(im.size[0] * k)), int(round(im.size[1] * k))
    im = im.resize((sw, sh), Image.LANCZOS)
    left, top = (sw - W) // 2, (sh - H) // 2
    im = im.crop((left, top, left + W, top + H))

    out = os.path.join(OUT, n + ".jpg")
    im.save(out, quality=92, optimize=True)
    trim = "" if (sw - W) + (sh - H) == 0 else "  (trimmed %dx%dpx)" % (sw - W, sh - H)
    print("  %-30s %-12s -> %dx%d  %3.0f KB%s"
          % (n, got, W, H, os.path.getsize(out) / 1024.0, trim))
