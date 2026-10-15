"""Offer block for the desk-unboxing film, matched to the source's own system.

Measured off the source at 1080x1920 (frame at 7.0s):
  left margin   x 0.069
  LOOKING FOR A       cap top 0.600, cap 43px, cream, heavy CONDENSED
  SPORT SHIRT?        cap top 0.633, cap 43px, cream, same face
  BUY A CHAMPION...   cap top 0.700, cap 21px, cream, NORMAL-WIDTH bold caps
  20% OFF             cap top 0.727, cap ~112px, lime #D7EA72, CONDENSED
  Oversized fit.      cap top 0.810, cap 23px, cream, normal-width, SENTENCE CASE
  SHOP NOW            cap top 0.844, cap 21px, cream, normal-width bold caps

Three faces in play, not one: condensed for the hook and the offer, a
normal-width bold for the small caps lines, and the same normal-width at
regular weight for the sentence-case attribute line.

Note the lime differs per film: elevator #D3ED66, hero jersey #DCF4A1, this one
#D7EA72. Each is sampled from its own source rather than assumed.

CELESTE COPY — every line taken from this product's own data:
  hook       pockets are the single most mentioned feature in its reviews,
             at 1,263 mentions, and the one claim a static cannot fake
  attribute  80.9% of reviews say it runs true to size
  offer      the live Buy 1 Get 1 Free

usage: make-unboxing-plate.py <out_dir>
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import placement as placement_table

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CONDENSED = "C:/Windows/Fonts/impact.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"
REG = "C:/Windows/Fonts/arial.ttf"
W, H = 1080, 1920
LEFT = int(0.069 * W)
CREAM = (253, 243, 221, 255)
LIME = (215, 234, 114, 255)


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


f_hook = font_for_cap(CONDENSED, 43)
f_lead = font_for_cap(BOLD, 21)
f_offer = font_for_cap(CONDENSED, 112)
f_attr = font_for_cap(REG, 23)
f_cta = font_for_cap(BOLD, 21)

_P = placement_table.UNBOXING[placement_table.mode(sys.argv, 2)]
_R = _P["rows"]

ROWS = [
    ("LOOKING FOR LEGGINGS", f_hook, _R[0], CREAM),
    ("WITH REAL POCKETS?", f_hook, _R[1], CREAM),
    ("BUY ONE PAIR AND GET", f_lead, _R[2], CREAM),
    ("ONE FREE", f_offer, _R[3], LIME),
    ("True to size.", f_attr, _R[4], CREAM),
    ("SHOP NOW", f_cta, _R[5], CREAM),
]

ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ink)
for text, f, top, fill in ROWS:
    d.text((LEFT, cap_baseline(f, int(top * H))), text, font=f, fill=fill, anchor="ls")

# The source carries a soft dark gradient under its block; the desk is bright
# oak here, so the glyphs also get a blurred backing of their own.
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(scrim)
_s0, _s1 = _P["scrim"]
y0, y1 = int(_s0 * H), int(_s1 * H)
for y in range(y0, y1):
    sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * ((y - y0) / (y1 - y0)) ** 0.7)))

sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh.paste((0, 0, 0, 200), (0, 0, W, H), ink.split()[3])
sh = sh.filter(ImageFilter.GaussianBlur(9))

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
Image.alpha_composite(Image.alpha_composite(scrim, sh), ink).save(
    os.path.join(out, "unboxing_plate.png"))

print("line                      cap top   cap bottom   gap to next")
for i, (t, f, top, _) in enumerate(ROWS):
    a, b = int(top * H), int(top * H) + cap_h(f)
    gap = (int(ROWS[i + 1][2] * H) - b) if i + 1 < len(ROWS) else None
    print("%-24s  %.3f     %.3f        %s"
          % (t[:24], a / H, b / H, ("%d px" % gap) if gap is not None else "-"))
    if gap is not None and gap < 0:
        print("   *** OVERLAP ***")
bb = ink.getbbox()
print("ink bbox: x %.3f-%.3f W   y %.3f-%.3f H" % (bb[0] / W, bb[2] / W, bb[1] / H, bb[3] / H))
