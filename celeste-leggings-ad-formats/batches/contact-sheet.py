"""Contact sheet with the placement guides drawn over every creative.

The guides are the point. A sheet of thumbnails proves nothing about placement;
a sheet with the forbidden zones tinted red shows immediately whether any copy
has landed in them.

  story  9:16   copy must sit in y 15%-65%. Above is the Meta profile bar,
                below is the Reels caption and button column.
  feed   4:5    copy must sit inside a 7% margin on all four sides.

usage: contact-sheet.py <story|feed> <dir> <out.jpg> [cols]
"""
import os
import sys

from PIL import Image, ImageDraw

MODE, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
COLS = int(sys.argv[4]) if len(sys.argv) > 4 else 6

NAMES = ["static-floating", "static-selfie", "static-stack", "static-callout",
         "static-review", "static-offer", "oct12-callout-pockets",
         "oct12-callout-three-days", "oct12-review-true-to-size",
         "oct12-stretch-opacity", "oct12-offer-b1g1f"]

TW = 340
TH = int(TW * 16 / 9) if MODE == "story" else int(TW * 5 / 4)
rows = (len(NAMES) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * TW, rows * TH), (18, 18, 18))

for i, n in enumerate(NAMES):
    p = os.path.join(SRC, n + ".jpg")
    im = Image.open(p).convert("RGB").resize((TW, TH))
    guide = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    g = ImageDraw.Draw(guide)
    if MODE == "story":
        g.rectangle([0, 0, TW, int(0.15 * TH)], fill=(255, 40, 40, 70))
        g.rectangle([0, int(0.65 * TH), TW, TH], fill=(255, 40, 40, 70))
        g.line([(0, int(0.15 * TH)), (TW, int(0.15 * TH))], fill=(255, 60, 60, 220), width=2)
        g.line([(0, int(0.65 * TH)), (TW, int(0.65 * TH))], fill=(255, 60, 60, 220), width=2)
    else:
        m = 0.07
        g.rectangle([0, 0, TW, int(m * TH)], fill=(255, 40, 40, 70))
        g.rectangle([0, int((1 - m) * TH), TW, TH], fill=(255, 40, 40, 70))
        g.rectangle([0, 0, int(m * TW), TH], fill=(255, 40, 40, 70))
        g.rectangle([int((1 - m) * TW), 0, TW, TH], fill=(255, 40, 40, 70))
    im = Image.alpha_composite(im.convert("RGBA"), guide).convert("RGB")
    sheet.paste(im, ((i % COLS) * TW, (i // COLS) * TH))

sheet.save(OUT, quality=88)
print("%s  %dx%d  (%s guides: red = forbidden)" % (OUT, sheet.size[0], sheet.size[1], MODE))
