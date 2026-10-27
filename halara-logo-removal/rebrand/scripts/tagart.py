"""Replacement printing for the hang tag: the Celeste L'Amour name and monogram.

Drawn once into canonical card space (a unit square mapped to the card's own
four corners), so the per-frame quad carries it wherever the card goes and the
placement never has to be re-derived.

Two decisions worth stating:

  The name goes on two lines. "Celeste L'Amour" is fifteen characters against
  "Halara"'s six; set on one line in the same width it comes out small enough to
  read as a caption rather than a brand. Two lines keeps the type at roughly the
  original's weight on the card.

  The artwork is mirrored, because the source is. This is a front-camera video:
  the sweatshirt reads "It's giving chaos" backwards too. Type that read
  forwards here would be the only unmirrored thing in the frame.
"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/pala.ttf"          # Palatino: a warm old-style serif
FONT_I = "C:/Windows/Fonts/palai.ttf"


def _fit(draw, text, font_path, target_w, start):
    """Largest size at which `text` fits `target_w`."""
    size = start
    while size > 6:
        f = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=f) <= target_w:
            return f
        size -= 1
    return ImageFont.truetype(font_path, 6)


def build(CW, CH, canon, monogram_path, mirror=True, ink=(255, 255, 255)):
    """RGBA artwork on a transparent canonical canvas of CW x CH."""
    wu0, wv0, wu1, wv1 = canon["wordmark"]
    gu0, gv0, gu1, gv1 = canon["glyph"]
    art = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)

    # --- the name, two lines, inside the band the wordmark occupied ---
    bx0, bx1 = wu0 * CW, wu1 * CW
    by0, by1 = wv0 * CH, wv1 * CH
    bw, bh = bx1 - bx0, by1 - by0
    lines = ["Celeste", "L'Amour"]
    fonts = [_fit(d, t, FONT, bw * 0.98, int(bh * 0.74)) for t in lines]
    f = min(fonts, key=lambda x: x.size)        # one size for both lines
    asc, desc = f.getmetrics()
    lh = (asc + desc) * 0.92
    total = lh * len(lines)
    cy = (by0 + by1) / 2 - total / 2
    for t in lines:
        d.text(((bx0 + bx1) / 2, cy + lh / 2), t, font=f, fill=ink + (255,), anchor="mm")
        cy += lh

    # --- the monogram, where the figure glyph was ---
    mono = Image.open(monogram_path).convert("RGBA")
    # recolour to the ink: the mark is printed, not applied as the brand's taupe
    ma = np.array(mono)
    flat = np.zeros_like(ma)
    flat[..., 0], flat[..., 1], flat[..., 2] = ink[0], ink[1], ink[2]
    flat[..., 3] = ma[..., 3]
    mono = Image.fromarray(flat, "RGBA")
    gw, gh = (gu1 - gu0) * CW, (gv1 - gv0) * CH
    # the monogram is taller than wide; fit it by height and keep its aspect
    s = min(gw / mono.width, gh / mono.height) * 1.5
    mono = mono.resize((max(1, int(mono.width * s)), max(1, int(mono.height * s))),
                       Image.LANCZOS)
    mx = int((gu0 + gu1) / 2 * CW - mono.width / 2)
    my = int((gv0 + gv1) / 2 * CH - mono.height / 2)
    art.alpha_composite(mono, (mx, my))

    a = np.array(art)
    if mirror:
        a = a[:, ::-1].copy()
    return a
