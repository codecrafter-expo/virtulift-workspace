"""Verify text sits inside the placement-safe band, and prove it visually.

Band on 1080x1920: y 288 (15%) to y 1248 (65%). Above = Meta profile chrome,
below = Reels chrome; the band is also inside the 4:5 feed centre-crop.

Checking the PLATE PNGs rather than the finished video is the honest test: a
plate's alpha channel is exactly the pixels we add, so nothing in the underlying
footage can mask a violation or fake one. Scrim gradients are excluded by only
counting reasonably opaque pixels - a scrim is background treatment, not text.

usage: verify-safe-band.py <plate.png> [more.png ...]
"""
import io
import os
import sys

from PIL import Image

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

TOP, BOT = 288, 1248
ALPHA = 140          # below this it is scrim, not type
fails = 0

print("band: y %d-%d on 1080x1920   (alpha>%d counted as ink)\n" % (TOP, BOT, ALPHA))
for p in sys.argv[1:]:
    if not os.path.exists(p):
        print("  MISSING  %s" % p)
        fails += 1
        continue
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    a = im.split()[3]
    px = a.load()
    rows = [y for y in range(h)
            if any(px[x, y] > ALPHA for x in range(0, w, 3))]
    name = os.path.basename(p)
    if not rows:
        print("  %-26s no ink" % name)
        continue
    t, b = min(rows), max(rows)
    above = sum(1 for y in rows if y < TOP)
    below = sum(1 for y in rows if y > BOT)
    ok = not above and not below
    if not ok:
        fails += 1
    print("  %-26s ink y %4d-%4d   %s" % (
        name, t, b,
        "SAFE" if ok else "VIOLATION: %d rows above %d, %d rows below %d"
        % (above, TOP, below, BOT)))

print("\n%s" % ("all plates inside the band" if not fails
                else "%d plate(s) still break the rule" % fails))
sys.exit(1 if fails else 0)
