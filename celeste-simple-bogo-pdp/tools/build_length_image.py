"""Rebuild assets/sb-length-compare.jpg from the packs page's picture, hems levelled.

    python tools/build_length_image.py            # report the hems, write nothing
    python tools/build_length_image.py --apply    # rebuild the asset

The picture is the packs page's own - clx-pack-us-compare-lengths.jpg, served
from that theme - copied into this theme so it cannot vanish when that one is
edited. It is NOT copied verbatim: the 7/8 pair's hems do not line up.

Measured on the original:

    dashed rule, 7/8    y 889-892        dashed rule, full   y 919-922
    7/8  left  leg hem  y 875 / 876      <-- 13px short of its rule
    7/8  right leg hem  y 886 / 892      <-- on the rule
    full left  leg hem  y 917 / 922      <-- level
    full right leg hem  y 916 / 922      <-- level

So the right leg is right and the left one is short - the pair reads as one leg
longer than the other, which is exactly what a picture captioned "Find Your
Length" must not do. The fix lengthens the left leg to its rule rather than
cropping the right one back, which would leave both floating above a line drawn
to mark the hem.

It is done by resampling the left leg's own window 13px taller, so the taper,
the shading and the hem's shape all survive - a paste would leave a seam where
the leg narrows. Only that window is touched, and the dashed rule is restored
wherever the lengthened leg does not stand on it.
"""
import pathlib
import sys
import urllib.request

try:
    from PIL import Image
except ImportError:
    raise SystemExit("needs Pillow:  python -m pip install Pillow")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "theme" / "assets" / "sb-length-compare.jpg"
SRC_URL = ("https://celestelamour.com/cdn/shop/t/65/assets/"
           "clx-pack-us-compare-lengths.jpg")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36 (compatible; CelesteQAbot/1.0; "
      "+https://celestelamour.com/robots.txt)")

DELTA = 13            # 876 -> 889, the rule
X0, X1 = 286, 399     # the left leg plus its background; the right leg starts at 401
Y0, Y1 = 600, 886     # mid-calf down to just above the rule
RULE = (888, 893)


def fetch(cache):
    if cache.exists():
        return cache
    req = urllib.request.Request(SRC_URL, headers={"User-Agent": UA})
    cache.write_bytes(urllib.request.urlopen(req, timeout=90).read())
    return cache


def main():
    apply = "--apply" in sys.argv[1:]
    cache = HERE / ".length-compare-source.jpg"
    im = Image.open(fetch(cache)).convert("RGB")
    W, H = im.size
    px = im.load()

    def dark(c):
        return sum(c) < 330

    def hem(x, start=700):
        if not dark(px[x, start]):
            return None
        y, gap = start, 0
        while y < H - 1:
            y += 1
            if dark(px[x, y]):
                gap = 0
            else:
                gap += 1
                if gap > 4:
                    return y - gap
        return y

    def profile(a, b):
        v = sorted(h for h in (hem(x) for x in range(a, b)) if h)
        return (v[len(v) // 2], v[-1]) if v else (None, None)

    legs = (("7/8 left", 300, 395), ("7/8 right", 400, 495),
            ("full left", 710, 805), ("full right", 805, 900))
    print("source %dx%d" % (W, H))
    print("  hems before (median / lowest):")
    for lab, a, b in legs:
        print("    %-11s %s / %s" % ((lab,) + profile(a, b)))

    if not apply:
        print("\n  DRY RUN - nothing written. Re-run with --apply.")
        return

    before = im.copy()
    band = im.crop((X0, Y0, X1, Y1)).resize((X1 - X0, (Y1 - Y0) + DELTA), Image.LANCZOS)
    im.paste(band, (X0, Y0))

    new, old = im.load(), before.load()
    for y in range(RULE[0], RULE[1] + 1):
        for x in range(X0, X1):
            if not dark(new[x, y]):
                new[x, y] = old[x, y]

    im.save(OUT, quality=92, subsampling=0, optimize=True)
    px = Image.open(OUT).convert("RGB").load()
    print("\n  hems after:")
    for lab, a, b in legs:
        print("    %-11s %s / %s" % ((lab,) + profile(a, b)))
    print("\n  wrote %s (%d bytes)" % (OUT.relative_to(ROOT), OUT.stat().st_size))


if __name__ == "__main__":
    main()
