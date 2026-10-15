"""Build the motion-graphics plate, matched to the article's own layout.

Measured off the published bag ad at 1080x1920:
  headline   centred, baseline y~272, ~62px bold white
  pill       x 255-825, y 1310-1420, r~20, white
  pill text  dark, ~50px bold
  offer      centred, y~1483, ~44px bold white
"""
import io
import sys

from PIL import Image, ImageDraw, ImageFont

import placement as placement_table

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

W, H = 1080, 1920
BOLD = "C:/Windows/Fonts/arialbd.ttf"

HEADLINE = "1 LEGGING, 4 OUTFITS"
PILL_TEXT = "Shop now"
OFFER = "BUY 1 GET 1 FREE"

out = sys.argv[1]
_P = placement_table.GRAPHICS[placement_table.mode(sys.argv, 2)]

im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(im)

f_head = ImageFont.truetype(BOLD, 62)
f_pill = ImageFont.truetype(BOLD, 50)
f_offer = ImageFont.truetype(BOLD, 44)


def centre(text, font, cy, fill, shadow=True):
    box = d.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    x, y = (W - w) // 2 - box[0], cy - h // 2 - box[1]
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x, y), text, font=font, fill=(0, 0, 0, 110))
        from PIL import ImageFilter
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d.text((x, y), text, font=font, fill=fill)
    return w


# headline
centre(HEADLINE, f_head, _P["headline"], (255, 255, 255, 255))

# pill — sized to its text, centred, matching the article's proportions
pb = d.textbbox((0, 0), PILL_TEXT, font=f_pill)
pw, ph = pb[2] - pb[0], pb[3] - pb[1]
pad_x, pad_y = 56, 32
rw, rh = pw + pad_x * 2, ph + pad_y * 2
rx0, ry0 = (W - rw) // 2, _P["pill_cy"] - rh // 2
d.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + rh], radius=22, fill=(255, 255, 255, 242))
d.text(((W - pw) // 2 - pb[0], ry0 + pad_y - pb[1]), PILL_TEXT, font=f_pill,
       fill=(17, 17, 17, 255))

# offer line
centre(OFFER, f_offer, _P["offer"], (255, 255, 255, 255))

im.save(out)
print("wrote", out, im.size)
