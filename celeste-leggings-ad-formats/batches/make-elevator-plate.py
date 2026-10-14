"""Persistent offer block for the elevator film, after the source's jersey ad.

Typography measured off the source at 1080x1920:
  left margin  x 0.069
  tiny label   cap 22px, tracked
  hero lines   cap ~52px, tight leading (54px line pitch)
  lead-in      cap 20px, tracked
  offer        cap ~60px, #D3ED66
  reveal       hero line 1 alone first, the rest joining about a second later

PLACEMENT DIFFERS FROM THE SOURCE, deliberately. The source puts this block
bottom-left over the lower third, which buries its model's legs - free for a
jersey ad, fatal here, because on a legging ad the lower two-thirds IS the
product. A safe-zone map over all 120 sampled frames puts the heroine at
x 0.31-0.67, y 0.21-0.92 in every scene, so the block moves to the top band
above y 0.19: clear in every look, and it keeps the type at source scale.

usage: make-elevator-plate.py <out_dir>   ->  plate_s1.png, plate_full.png
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

NARROW_B = "C:/Windows/Fonts/ARIALNB.TTF"
W, H = 1080, 1920
LEFT = int(0.069 * W)
LIME = (211, 237, 102, 255)
WHITE = (255, 255, 255, 255)

F_LABEL = ImageFont.truetype(NARROW_B, 31)
F_HERO = ImageFont.truetype(NARROW_B, 68)
F_LEAD = ImageFont.truetype(NARROW_B, 28)
F_OFFER = ImageFont.truetype(NARROW_B, 78)


def cap_height(f):
    b = f.getbbox("H")
    return b[3] - b[1]


def cap_baseline(f, cap_top):
    """Baseline y that puts this font's cap top at cap_top.

    getbbox() is measured from the ASCENDER, not the baseline, so subtracting
    bbox[1] alone drops each line by its own ascent - a different error per
    font size, which is what buried the lead-in under the offer. Cap top plus
    cap height is the baseline, and it is the same rule for every face.
    """
    return cap_top + cap_height(f)


def track(d, x, baseline, text, font, fill, sp):
    for c in text:
        d.text((x, baseline), c, font=font, fill=fill, anchor="ls")
        x += d.textlength(c, font=font) + sp


def scrim():
    """Shallow top gradient. Several looks put bright ceiling strips up here,
    so white type needs a floor; kept low enough to read as grade, not a bar."""
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(s)
    span = 0.26 * H
    for y in range(int(span)):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(132 * (1 - y / span) ** 1.5)))
    return s


def plate(full):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.text((LEFT, cap_baseline(F_HERO, int(0.064 * H))),
           "1 LEGGING.", font=F_HERO, fill=WHITE, anchor="ls")
    if full:
        track(d, LEFT, cap_baseline(F_LABEL, int(0.034 * H)),
              "THE TREND TO WEAR IN 2026", F_LABEL, WHITE, 2.4)
        d.text((LEFT, cap_baseline(F_HERO, int(0.090 * H))),
               "100 OUTFITS.", font=F_HERO, fill=WHITE, anchor="ls")
        track(d, LEFT, cap_baseline(F_LEAD, int(0.130 * H)),
              "SHOP NOW", F_LEAD, WHITE, 2.2)
        base = cap_baseline(F_OFFER, int(0.158 * H))
        d.text((LEFT, base), "BUY 1, GET 1 FREE", font=F_OFFER, fill=LIME, anchor="ls")
        x = LEFT + d.textlength("BUY 1, GET 1 FREE", font=F_OFFER) + 26
        cap = F_OFFER.getbbox("H")
        mid = base - (cap[3] - cap[1]) * 0.42
        aw, ah = 52, 17
        d.line([(x, mid), (x + aw, mid)], fill=LIME, width=11)
        d.line([(x + aw - ah, mid - ah), (x + aw, mid)], fill=LIME, width=11)
        d.line([(x + aw - ah, mid + ah), (x + aw, mid)], fill=LIME, width=11)
    return layer


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
ROWS = [("label", F_LABEL, 0.034), ("1 LEGGING.", F_HERO, 0.064),
        ("100 OUTFITS.", F_HERO, 0.090), ("SHOP NOW", F_LEAD, 0.130),
        ("BUY 1, GET 1 FREE", F_OFFER, 0.158)]
print("line                 cap top   cap bottom   gap to next")
prev = None
for i, (nm, f, top) in enumerate(ROWS):
    bot = top + cap_height(f) / H
    gap = (ROWS[i + 1][2] - bot) * H if i + 1 < len(ROWS) else None
    print("%-18s   %.3f     %.3f        %s" % (nm, top, bot,
          ("%.0f px" % gap) if gap is not None else "-"))
    # The two hero lines sit ~1px apart on purpose; the source's are 2px
    # apart. Only a negative gap is a real overlap.
    if gap is not None and gap < 0:
        print("   *** OVERLAP ***")
print()

for name, full in (("plate_s1", False), ("plate_full", True)):
    ink = plate(full)
    bb = ink.getbbox()
    Image.alpha_composite(scrim(), ink).save(os.path.join(out, name + ".png"))
    print("%-11s ink x %.3f-%.3f W   y %.3f-%.3f H   %s"
          % (name, bb[0] / W, bb[2] / W, bb[1] / H, bb[3] / H,
             "clear of heroine" if bb[3] / H < 0.21 else "COLLIDES"))
