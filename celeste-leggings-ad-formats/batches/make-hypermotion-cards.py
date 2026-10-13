"""Build the hyper-motion text plates as timed transparent PNGs.

Typography system read off the source article's published bag film:
  top label   small sans caps, wide letterspacing, top centre, persistent
  kicker      small sans caps, wide letterspacing, directly above the hero word
  hero word   large serif, hairline rule beneath, in the quadrant the product isn't
  pills       outlined (offer) / solid white (CTA)

Copy is taken verbatim from the BOGO landing page so the ad and its destination
say the same thing.

usage: make-hypermotion-cards.py <out_dir>
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SERIF = "C:/Windows/Fonts/constan.ttf"
SANS = "C:/Windows/Fonts/arial.ttf"
W, H, M = 1080, 1920, 72

out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def track(d, xy, text, font, fill, sp, right=False):
    total = sum(d.textlength(c, font=font) + sp for c in text) - sp
    x, y = xy
    if right:
        x -= total
    for c in text:
        d.text((x, y), c, font=font, fill=fill)
        x += d.textlength(c, font=font) + sp
    return total


def card(kicker, lines, corner, size=100):
    """kicker + one or two serif lines + hairline rule."""
    im = new()
    d = ImageDraw.Draw(im)
    f_k, f_h = ImageFont.truetype(SANS, 26), ImageFont.truetype(SERIF, size)
    right = corner.endswith("right")
    n = len(lines)
    y = 250 if corner.startswith("top") else H - 400 - (n - 1) * (size + 14)
    track(d, (W - M if right else M, y), kicker, f_k, (255, 255, 255, 235), 4.5, right)
    yy = y + 44
    widest = 0
    for line in lines:
        b = d.textbbox((0, 0), line, font=f_h)
        lw = b[2] - b[0]
        widest = max(widest, lw)
        x = (W - M - lw) if right else M
        d.text((x - b[0], yy), line, font=f_h, fill=(255, 255, 255, 255))
        yy += size + 14
    rx = (W - M - widest) if right else M
    d.line([(rx, yy + 10), (rx + widest, yy + 10)], fill=(255, 255, 255, 215), width=2)
    return im


def toplabel(text="ULTRASCULPT\u2122 KNIT"):
    im = new()
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS, 25)
    tot = sum(d.textlength(c, font=f) + 5 for c in text) - 5
    track(d, ((W - tot) / 2, 82), text, f, (255, 255, 255, 240), 5)
    return im


def pill(im, text, cy, solid=False, fs=27):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS, fs)
    tot = sum(d.textlength(c, font=f) + 3 for c in text) - 3
    pw, ph = tot + 96, 72
    x0, y0 = (W - pw) / 2, cy - ph / 2
    if solid:
        d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=36, fill=(255, 255, 255, 245))
        col = (14, 14, 14, 255)
    else:
        d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=36,
                            fill=(10, 10, 10, 150), outline=(255, 255, 255, 225), width=2)
        col = (255, 255, 255, 255)
    track(d, ((W - tot) / 2, cy - 15), text, f, col, 3)
    return im


def title():
    im = new()
    d = ImageDraw.Draw(im)
    f_k, f_t = ImageFont.truetype(SANS, 27), ImageFont.truetype(SERIF, 118)
    k = "WE TRIED TO"
    tot = sum(d.textlength(c, font=f_k) + 5 for c in k) - 5
    track(d, ((W - tot) / 2, 300), k, f_k, (255, 255, 255, 235), 5)
    y = 352
    for line in ("BREAK", "THEM."):
        b = d.textbbox((0, 0), line, font=f_t)
        d.text(((W - (b[2] - b[0])) / 2 - b[0], y), line, font=f_t, fill=(255, 255, 255, 255))
        y += 126
    pill(im, "BUY 1, GET 1 FREE", 980)
    return im


plates = {
    "label": toplabel(),
    "c0_title": title(),
    "c1_shape": card("PULLED TO ITS LIMIT", ["KEEPS ITS SHAPE."], "bottom-left", 88),
    "c2_pocket": card("A POCKET ON EACH SIDE", ["HOLDS YOUR", "PHONE."], "top-right", 92),
    "c3_stays": card("NO PULLING THEM UP", ["STAYS UP."], "bottom-left", 100),
    "c4_free": pill(card("SAME COLOUR, OR PICK ANOTHER", ["THE 2ND IS FREE."],
                         "bottom-left", 84),
                    "58% OFF  \u00b7  2 PAIRS $49.95", 430, solid=True, fs=26),
}

for name, im in plates.items():
    im.save(os.path.join(out, name + ".png"))
    print("wrote", name)
