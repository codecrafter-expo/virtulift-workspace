"""Generate the white gauge-card prop used in the reference meme.

The reference composites a screenshotted "CORTISOL / LOW-MEDIUM-HIGH" meter card
into the low-left of the footage band, pointing HIGH on the bad side and LOW on
the good side. This reproduces that card as a transparent PNG at any value, so
the joke family is reusable instead of tied to one screenshot.

  python gauge.py "CORTISOL" 0.88 props/cortisol_high.png
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

CARD_W, CARD_H = 750, 510          # 2x the reference's ~375x255, for clean scaling
SEG_COLORS = ['#57b847', '#8cc63e', '#f2d425', '#f2942a', '#e8342a']
NAVY = '#1f3864'
SS = 4                              # supersample factor for smooth arcs


def font(sz, bold=True):
    p = 'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf'
    try:
        return ImageFont.truetype(p, sz)
    except Exception:
        return ImageFont.load_default()


def make(title, value, out, sub=None):
    """value in 0..1 -> needle angle across the 180deg arc (0=LOW, 1=HIGH)."""
    value = max(0.0, min(1.0, float(value)))
    W, H = CARD_W * SS, CARD_H * SS
    im = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)

    cx, cy = W // 2, int(H * 0.70)
    r_out = int(W * 0.36)
    r_in = int(r_out * 0.55)

    # Five arc segments spanning 180deg, with small gaps between them.
    gap = 2.0
    for i, col in enumerate(SEG_COLORS):
        a0 = 180 + i * 36 + gap / 2
        a1 = 180 + (i + 1) * 36 - gap / 2
        d.pieslice([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
                   a0, a1, fill=col)
    # Punch out the inner hole to leave a ring.
    d.pieslice([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
               180, 360, fill=(255, 255, 255, 255))
    d.rectangle([0, cy, W, H], fill=(255, 255, 255, 255))

    # Needle.
    ang = math.radians(180 + value * 180)
    nl = int(r_out * 0.95)
    tipx, tipy = cx + nl * math.cos(ang), cy + nl * math.sin(ang)
    d.line([cx, cy, tipx, tipy], fill=NAVY, width=int(9 * SS))
    hub = int(13 * SS)
    d.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=NAVY)

    im = im.resize((CARD_W, CARD_H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    cx2, cy2 = CARD_W // 2, int(CARD_H * 0.70)
    r2 = int(CARD_W * 0.36)

    # Tick labels: LOW bottom-left, MEDIUM top-centre, HIGH bottom-right.
    f_t = font(22)
    for txt, a in (('LOW', 188), ('MEDIUM', 270), ('HIGH', 352)):
        ar = math.radians(a)
        lx = cx2 + (r2 + 26) * math.cos(ar)
        ly = cy2 + (r2 + 26) * math.sin(ar)
        d.text((lx, ly), txt, font=f_t, fill='#222222', anchor='mm')

    if sub:
        d.text((cx2, int(CARD_H * 0.12)), sub, font=font(24), fill=NAVY,
               anchor='mm')
    d.text((cx2, int(CARD_H * 0.88)), title, font=font(46), fill=NAVY,
           anchor='mm')

    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    im.save(out)
    print('wrote', out)


if __name__ == '__main__':
    if len(sys.argv) >= 4:
        make(sys.argv[1], sys.argv[2], sys.argv[3],
             sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        make('CORTISOL', 0.90, 'props/cortisol_high.png')
        make('CORTISOL', 0.10, 'props/cortisol_low.png')
        make('DOPAMINE', 0.92, 'props/dopamine_high.png')
        make('BANK ACCOUNT', 0.08, 'props/bank_low.png')
