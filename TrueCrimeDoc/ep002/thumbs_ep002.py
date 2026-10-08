#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
thumbs_ep002.py - Three 1280x720 thumbnails for episode 002.

Constraints, from the legal review:
  * No text asserting causation a court never decided ("fired FOR the report").
  * No characterization of any living witness beyond what the record supports.
  * No victims' faces, no remains, no interior re-creations, no countdowns.
  * No official seal treatment implying USCG endorsement.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

HERE = Path(__file__).resolve().parent
SRC = HERE / "footage" / "day2_lochridge.mp4"
OUT = HERE / "thumbnails"

W, H = 1280, 720
RED = (214, 48, 42)
AMBER = (240, 190, 60)
INK = (255, 255, 255)

F_BLACK = "C:/Windows/Fonts/ariblk.ttf"
F_BOLD = "C:/Windows/Fonts/arialbd.ttf"


def font(p, s):
    try:
        return ImageFont.truetype(p, s)
    except OSError:
        return ImageFont.load_default()


def grab(t, dst, crop=None):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    if crop:
        vf = f"crop={crop}," + vf
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error",
                    "-ss", f"{t:.2f}", "-i", str(SRC), "-frames:v", "1",
                    "-vf", vf, "-y", str(dst)], check=True)


def base(t, *, darken=0.62, sat=0.45, blur=0.0, crop=None):
    tmp = OUT / "_f.png"
    grab(t, tmp, crop)
    im = Image.open(tmp).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(darken)
    im = ImageEnhance.Contrast(im).enhance(1.22)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im


def stroke(d, xy, text, f, fill, sw=7):
    d.text(xy, text, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text(xy, text, font=f, fill=fill)


def vignette(im, px=240):
    grad = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grad)
    for i in range(px):
        gd.rectangle([0, H - px + i, W, H - px + i + 1], fill=int(220 * (i / px)))
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), grad)
    return im


def header(d, left, k, v):
    d.rectangle([0, 0, W, 96], fill=(9, 9, 11))
    d.rectangle([0, 92, W, 100], fill=AMBER)
    d.text((44, 24), left, font=font(F_BLACK, 42), fill=INK)
    if k:
        d.text((640, 30), k, font=font(F_BOLD, 26), fill=(170, 173, 180))
        d.text((640, 56), v, font=font(F_BLACK, 30), fill=(255, 98, 87))


def thumb_a(path):
    """A - THE WITNESS. Punch-in on the man under oath. Claim: dates only."""
    im = base(12300, darken=0.66, sat=0.5, crop="iw*0.55:ih*0.55:iw*0.32:ih*0.08")
    d = ImageDraw.Draw(im)
    header(d, "UNDER OATH", "USCG HEARING", "SEPT 17, 2024")
    im = vignette(im)
    d = ImageDraw.Draw(im)
    stroke(d, (44, H - 240), "HE WARNED THEM", font(F_BLACK, 96), INK)
    stroke(d, (44, H - 132), "FIVE YEARS EARLY", font(F_BLACK, 96), RED)
    path.parent.mkdir(exist_ok=True)
    im.save(path)


def thumb_b(path):
    """B - THE EXHIBIT. The carbon hull sample against a tape measure."""
    im = base(7838, darken=0.72, sat=0.55)
    d = ImageDraw.Draw(im)
    header(d, "HEARING EXHIBIT", "THE HULL", "CARBON FIBER")
    im = vignette(im)
    d = ImageDraw.Draw(im)
    stroke(d, (44, H - 240), "5 INCHES", font(F_BLACK, 110), RED)
    stroke(d, (44, H - 126), "NEVER CERTIFIED", font(F_BLACK, 88), INK)
    im.save(path)


def thumb_c(path):
    """C - THE LEDGER. Type-led three-row card; every row a checked fact."""
    im = base(7838, darken=0.26, sat=0.2, blur=6)
    d = ImageDraw.Draw(im)
    rows = [
        ("WARNED", "2018", (205, 208, 214)),
        ("IMPLODED", "2023", INK),
        ("CHARGED", "NO ONE", RED),
    ]
    y = 118
    for k, v, col in rows:
        stroke(d, (78, y), k, font(F_BLACK, 84), (150, 153, 160), sw=6)
        stroke(d, (640, y), v, font(F_BLACK, 96), col, sw=7)
        y += 178
    d.rectangle([78, 100, 78 + 6, y - 84], fill=AMBER)
    im.save(path)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    a, b, c = OUT / "t_A_witness.jpg", OUT / "t_B_exhibit.jpg", OUT / "t_C_ledger.jpg"
    thumb_a(a); thumb_b(b); thumb_c(c)
    (OUT / "_f.png").unlink(missing_ok=True)
    s = Image.new("RGB", (W // 2 * 3 + 24, H // 2), (14, 14, 16))
    for i, p in enumerate((a, b, c)):
        s.paste(Image.open(p).resize((W // 2, H // 2)), (i * (W // 2 + 12), 0))
    s.save(OUT / "_sheet.jpg", quality=90)
    for p in (a, b, c):
        print(f"  {p.name}  {p.stat().st_size/1024:.0f} KB")
