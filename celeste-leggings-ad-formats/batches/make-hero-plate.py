"""Offer block for the hero films, matched to the jersey ad's own text system.

Measured off the source at 1080x1920 (frame at 6.0s):
  left margin   x 0.069
  BUY 2         cap top 0.650 H, cap height 121px, cream white #FDF3DD,
                heavy CONDENSED face
  GET 1 FREE    cap top 0.732 H, cap height 115px, lime #DCF4A1, same face
  3 JERSEYS...  cap top 0.808 H, cap height 26px, cream white, NORMAL-WIDTH
                bold sans - a different face from the hero lines
  SHOP NOW      cap top 0.842 H, cap height 23px, same normal-width bold

Two faces, not one: the hero lines are condensed, the two small lines are not.
Impact and Arial Bold are the closest pair installed here.

Celeste copy, same four-line structure:
  BUY 1 / GET 1 FREE / 2 PAIRS FOR $49.95 / SHOP NOW

usage: make-hero-plate.py <out_dir> [low|high]
  low   the jersey's own placement, y 0.650-0.854
  high  the same block lifted clear of the legs, for films where the lower
        third is the product
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CONDENSED = "C:/Windows/Fonts/impact.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"
W, H = 1080, 1920
LEFT = int(0.069 * W)
CREAM = (253, 243, 221, 255)
LIME = (220, 244, 161, 255)


def font_for_cap(path, cap_px):
    best, bd = None, 1e9
    for size in range(10, 260):
        f = ImageFont.truetype(path, size)
        b = f.getbbox("H")
        d = abs((b[3] - b[1]) - cap_px)
        if d < bd:
            best, bd = f, d
    return best


def cap_h(f):
    b = f.getbbox("H")
    return b[3] - b[1]


def cap_baseline(f, cap_top):
    """Cap top plus cap height is the baseline. getbbox measures from the
    ascender, so subtracting bbox[1] alone drops each line by its own ascent."""
    return cap_top + cap_h(f)


def build(placement):
    f_hero = font_for_cap(CONDENSED, 118)
    f_sub = font_for_cap(BOLD, 26)
    f_cta = font_for_cap(BOLD, 23)

    # Both placements now sit inside the safe band y 288-1248. The source
    # jersey ad puts its block at 0.650-0.854, which is under Reels chrome.
    if placement == "low":            # the jersey's geometry, lifted into the band
        tops = [0.430, 0.512, 0.588, 0.622]
    else:                             # same block, lifted clear of the legs
        tops = [0.165, 0.247, 0.323, 0.357]

    rows = [("BUY 1", f_hero, tops[0], CREAM),
            ("GET 1 FREE", f_hero, tops[1], LIME),
            ("2 PAIRS FOR $49.95", f_sub, tops[2], CREAM),
            ("SHOP NOW", f_cta, tops[3], CREAM)]

    ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ink)
    for text, f, top, fill in rows:
        d.text((LEFT, cap_baseline(f, int(top * H))), text, font=f, fill=fill, anchor="ls")

    # The source carries a soft dark gradient under its block. Ours has to cope
    # with a sunrise, so the glyphs also get a blurred backing of their own.
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    if placement == "low":
        y0, y1 = int(0.34 * H), int(0.70 * H)
        for y in range(y0, y1):
            sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(140 * ((y - y0) / (y1 - y0)) ** 0.7)))
    else:
        full, end = 0.275 * H, 0.40 * H
        sd.rectangle([0, 0, W, full], fill=(0, 0, 0, 140))
        for y in range(int(full), int(end)):
            sd.line([(0, y), (W, y)],
                    fill=(0, 0, 0, int(140 * (1 - (y - full) / (end - full)) ** 1.4)))

    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 200), (0, 0, W, H), ink.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(9))

    plate = Image.alpha_composite(Image.alpha_composite(scrim, sh), ink)
    return plate, ink.getbbox(), rows


out = sys.argv[1]
placement = sys.argv[2] if len(sys.argv) > 2 else "low"
os.makedirs(out, exist_ok=True)
plate, bb, rows = build(placement)
plate.save(os.path.join(out, "hero_plate.png"))

print("placement: %s" % placement)
print("line                  cap top   cap bottom   gap")
for i, (t, f, top, _) in enumerate(rows):
    a, b = int(top * H), int(top * H) + cap_h(f)
    gap = (int(rows[i + 1][2] * H) - b) if i + 1 < len(rows) else None
    print("%-20s   %.3f     %.3f        %s"
          % (t, a / H, b / H, ("%d px" % gap) if gap is not None else "-"))
    if gap is not None and gap < 0:
        print("   *** OVERLAP ***")
print("ink bbox: x %.3f-%.3f W   y %.3f-%.3f H" % (bb[0] / W, bb[2] / W, bb[1] / H, bb[3] / H))
