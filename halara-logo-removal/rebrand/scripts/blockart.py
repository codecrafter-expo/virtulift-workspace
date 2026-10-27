"""Replacement printing, drawn for the PRINTED BLOCK rather than the whole card.

The block is the wordmark plus the figure glyph below it - the only part of the
tag that carries the brand. Working in block coordinates means the geometry
comes from locating the wordmark, which can actually be found per frame, rather
than from segmenting the card, which cannot.

Block coordinates are expressed in units of the wordmark's own box, measured off
the card in canon.json:
    wordmark   card u 0.145-0.920, v 0.364-0.510
    glyph      card u 0.355-0.649, v 0.538-0.652
which in wordmark-box units puts the glyph at x 0.271-0.650, y 1.192-1.973.
The block is padded to x -0.06..1.06, y -0.15..2.07 so the repair has a margin
around the printing.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/palab.ttf"

# the block, in units of the wordmark box
BX0, BX1 = -0.06, 1.06
BY0, BY1 = -0.15, 2.07
BW, BH = BX1 - BX0, BY1 - BY0


def _n(x, y):
    """wordmark-box units -> block-normalised 0..1"""
    return (x - BX0) / BW, (y - BY0) / BH


WORD_N = (*_n(0.0, 0.0), *_n(1.0, 1.0))          # u0, v0, u1, v1
GLYPH_N = (*_n(0.271, 1.192), *_n(0.650, 1.973))


def _fit(d, text, path, target_w, start):
    size = start
    while size > 6:
        f = ImageFont.truetype(path, size)
        if d.textlength(text, font=f) <= target_w:
            return f
        size -= 1
    return ImageFont.truetype(path, 6)


def build(CW, CH, monogram_path, mirror=True, ink=(255, 255, 255),
          lines=("Celeste", "L'Amour")):
    """RGBA artwork on a transparent block canvas of CW x CH."""
    art = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)

    wu0, wv0, wu1, wv1 = WORD_N
    bx0, bx1 = wu0 * CW, wu1 * CW
    by0, by1 = wv0 * CH, wv1 * CH
    bw, bh = bx1 - bx0, by1 - by0
    fonts = [_fit(d, t, FONT, bw * 0.98, int(bh * 0.72)) for t in lines]
    f = min(fonts, key=lambda x: x.size)
    asc, desc = f.getmetrics()
    lh = (asc + desc) * 0.90
    cy = (by0 + by1) / 2 - lh * len(lines) / 2
    for t in lines:
        d.text(((bx0 + bx1) / 2, cy + lh / 2), t, font=f, fill=ink + (255,), anchor="mm")
        cy += lh

    gu0, gv0, gu1, gv1 = GLYPH_N
    mono = Image.open(monogram_path).convert("RGBA")
    ma = np.array(mono)
    flat = np.zeros_like(ma)
    flat[..., 0], flat[..., 1], flat[..., 2] = ink
    flat[..., 3] = ma[..., 3]
    mono = Image.fromarray(flat, "RGBA")
    gw, gh = (gu1 - gu0) * CW, (gv1 - gv0) * CH
    s = min(gw / mono.width, gh / mono.height) * 0.92
    mono = mono.resize((max(1, int(mono.width * s)), max(1, int(mono.height * s))),
                       Image.LANCZOS)
    art.alpha_composite(mono, (int((gu0 + gu1) / 2 * CW - mono.width / 2),
                               int((gv0 + gv1) / 2 * CH - mono.height / 2)))

    # Give the artwork a little weight here, in canvas space, rather than after
    # the warp: the monogram survives a 2px grow at this resolution and would be
    # torn apart by the equivalent in frame space.
    a = np.array(art)
    import cv2 as _cv
    a[..., 3] = _cv.dilate(a[..., 3], np.ones((2, 2), np.uint8), 1)
    return a[:, ::-1].copy() if mirror else a


def block_quad(cx, cy, scale, angle, tpl_w, tpl_h):
    """Four corners of the block in frame coords, from a wordmark match.

    findmark rotates the TEMPLATE by `angle` to match, so the frame's copy of the
    printing is the canonical layout rotated by that same angle.
    """
    W, H = tpl_w * scale, tpl_h * scale
    # block corners relative to the wordmark box centre, in wordmark-box units
    rel = np.float32([[BX0 - 0.5, BY0 - 0.5], [BX1 - 0.5, BY0 - 0.5],
                      [BX1 - 0.5, BY1 - 0.5], [BX0 - 0.5, BY1 - 0.5]])
    pts = rel * np.float32([W, H])
    th = np.radians(angle)
    R = np.float32([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    return (pts @ R.T) + np.float32([cx, cy])
