"""Persistent offer block for the elevator film, after the source's jersey ad.

Typography measured off the source at 1080x1920:
  left margin  x 0.069
  tiny label   cap 22px, tracked
  hero lines   cap ~45px each, set very tight (one 101px ink band for both)
  lead-in      cap 20px, tracked
  offer        cap ~56px, #D3ED66
  reveal       hero line 1 alone first, the rest joining about a second later

FACE: the source uses a compressed grotesque - heavy strokes, narrow slit
counters. Impact is the closest thing installed here; Arial Narrow Bold is both
lighter and wider and reads as a different family. Set FACE below to compare.

LEADING: the source's two hero lines form a single unbroken ink band, so it is
genuinely tight - but its compressed face carries that, and a wider face set
equally tight just looks collided. HERO_GAP keeps a deliberate small gap.

PLACEMENT DIFFERS FROM THE SOURCE, deliberately. The source puts this block
bottom-left over the lower third, which buries its model's legs - free for a
jersey ad, fatal here, because on a legging ad the lower two-thirds IS the
product. A safe-zone map over all 120 sampled frames puts the heroine at
x 0.31-0.67, y 0.21-0.92 in every scene, so the block moves to the top band
above y 0.19, which is clear in every look.

LEGIBILITY: 62 of those 120 frames run brighter than luminance 110 under the
block, so white type cannot stand on its own. Two defences: a scrim that holds
full strength through the whole block before fading (the first version decayed
to almost nothing by the offer line, which is the line that matters most), and
a blurred dark backing on the glyphs themselves, which hugs the letterforms
instead of darkening the picture.

usage: make-elevator-plate.py <out_dir> [impact|narrow] [band|orig]
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import placement as placement_table

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

FACES = {"impact": "C:/Windows/Fonts/impact.ttf",
         "narrow": "C:/Windows/Fonts/ARIALNB.TTF"}
W, H = 1080, 1920
LEFT = int(0.069 * W)
LIME = (211, 237, 102, 255)
WHITE = (255, 255, 255, 255)

HERO_GAP = 11          # px between hero cap bottom and the next cap top
SCRIM_START = 0.152    # scrim fades in at the band top
SCRIM_FULL = 0.200     # scrim holds full strength from here
SCRIM_END = 0.645      # and is gone before the band ends
SCRIM_A = 150


def font_for_cap(path, cap_px):
    """Pick the size whose cap height is closest to cap_px."""
    best, bd = None, 1e9
    for size in range(10, 200):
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
    """Baseline that puts this font's cap top at cap_top.

    getbbox() measures from the ASCENDER, not the baseline, so subtracting
    bbox[1] alone drops each line by its own ascent - a different error per
    font size, which is what buried the lead-in under the offer. Cap top plus
    cap height is the baseline, and it is the same rule for every face.
    """
    return cap_top + cap_h(f)


def scrim():
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    # The scrim is confined to the safe band as well. It is background
    # treatment, but a full-width dark bar across the top 15% sits under Meta's
    # profile chrome and reads as a mistake.
    start, full, end = _SC[0], _SC[1] * H, _SC[2] * H
    if start is None:
        # orig: the block sits at the very top, so the scrim starts there too
        d.rectangle([0, 0, W, full], fill=(0, 0, 0, SCRIM_A))
        for y in range(int(full), int(end)):
            a = int(SCRIM_A * (1 - (y - full) / (end - full)) ** 1.4)
            d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
        return s
    start = start * H
    for y in range(int(start), int(full)):
        # clamp: int(start) floors below start, and a negative base to a
        # fractional power is complex, not a number
        t = max(0.0, (y - start) / (full - start))
        a = int(SCRIM_A * t ** 0.8)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    d.rectangle([0, full, W, end * 0.72], fill=(0, 0, 0, SCRIM_A))
    tail0, tail1 = end * 0.72, end
    for y in range(int(tail0), int(tail1)):
        a = int(SCRIM_A * (1 - (y - tail0) / (tail1 - tail0)) ** 1.4)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    return s


def build(face):
    path = FACES[face]
    f_label = font_for_cap(path, 22)
    f_hero = font_for_cap(path, 45)
    f_lead = font_for_cap(path, 20)
    f_offer = font_for_cap(path, 56)

    y_label = int(_YL * H)
    y_hero1 = int(_YH * H)
    y_hero2 = y_hero1 + cap_h(f_hero) + HERO_GAP
    y_lead = y_hero2 + cap_h(f_hero) + 42
    y_offer = y_lead + cap_h(f_lead) + 30

    rows = [("THE TREND TO WEAR IN 2026", f_label, y_label, WHITE, 2.4),
            ("1 LEGGING.", f_hero, y_hero1, WHITE, 0),
            ("100 OUTFITS.", f_hero, y_hero2, WHITE, 0),
            ("SHOP NOW", f_lead, y_lead, WHITE, 2.2),
            ("BUY 1, GET 1 FREE", f_offer, y_offer, LIME, 0)]

    def draw(layer, rows, arrow):
        d = ImageDraw.Draw(layer)
        for text, f, top, fill, sp in rows:
            base = cap_baseline(f, top)
            if sp:
                x = LEFT
                for c in text:
                    d.text((x, base), c, font=f, fill=fill, anchor="ls")
                    x += d.textlength(c, font=f) + sp
            else:
                d.text((LEFT, base), text, font=f, fill=fill, anchor="ls")
        if arrow:
            base = cap_baseline(f_offer, y_offer)
            x = LEFT + d.textlength("BUY 1, GET 1 FREE", font=f_offer) + 26
            mid = base - cap_h(f_offer) * 0.42
            aw, ah = 50, 16
            for a, b in (((x, mid), (x + aw, mid)),
                         ((x + aw - ah, mid - ah), (x + aw, mid)),
                         ((x + aw - ah, mid + ah), (x + aw, mid))):
                d.line([a, b], fill=LIME, width=11)

    out = {}
    for name, sel in (("plate_s1", rows[1:2]), ("plate_full", rows)):
        ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw(ink, sel, arrow=(name == "plate_full"))
        # blurred dark backing, hugging the letterforms
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 205), (0, 0, W, H), ink.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(9))
        plate = Image.alpha_composite(scrim(), sh)
        out[name] = (Image.alpha_composite(plate, ink), ink.getbbox())
    return out, rows


face = sys.argv[2] if len(sys.argv) > 2 else "impact"
_PL = placement_table.ELEVATOR[placement_table.mode(sys.argv, 3)]
_YL, _YH, _SC = _PL["y_label"], _PL["y_hero1"], _PL["scrim"]
outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)
plates, rows = build(face)

print("face: %s" % face)
print("line                 cap top   cap bottom   gap to next")
for i, (txt, f, top, _, _) in enumerate(rows):
    bot = top + cap_h(f)
    gap = (rows[i + 1][2] - bot) if i + 1 < len(rows) else None
    lbl = txt if len(txt) < 18 else txt[:17]
    print("%-18s   %4d      %4d        %s"
          % (lbl, top, bot, ("%d px" % gap) if gap is not None else "-"))
    if gap is not None and gap < 6:
        print("   *** TOO TIGHT ***")

for name, (im, bb) in plates.items():
    im.save(os.path.join(outdir, name + ".png"))
    print("%-11s ink y %.3f-%.3f H   %s" % (name, bb[1] / H, bb[3] / H,
          "clear of heroine" if bb[3] / H < 0.21 else "COLLIDES"))
