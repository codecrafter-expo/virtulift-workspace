#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
thumbnails.py - Three 1280x720 thumbnail concepts for episode 001.

CONSTRAINTS, all non-negotiable:
  * NO FBI seal, badge or insignia anywhere. 18 U.S.C. Sec. 709 restricts use of
    the FBI name/seal in any manner implying approval or endorsement, and it
    survives the footage being public domain. Descriptive text is fine.
  * Nothing that asserts a cover-up, a lie, or a murder. The agent tried over the
    two unattributed shots was ACQUITTED.
  * No claim the video cannot support.

Design targets: legible at 168x94 (the mobile feed size), one idea per frame,
high contrast, no more than four words at display size.

    python thumbnails.py
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

HERE = Path(__file__).resolve().parent
SRC = HERE / "footage" / "finicum_fbi_aerial.mp4"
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


def tw(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[2] - b[0], b[3] - b[1]


def grab(t: float, dst: Path) -> Path:
    """Pull a frame and fill the 16:9 canvas (crop, not letterbox)."""
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}",
         "-i", str(SRC), "-frames:v", "1",
         "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={W}:{H}",
         "-y", str(dst)], check=True)
    return dst


def base(t: float, *, darken=0.55, sat=0.5, blur=0.0) -> Image.Image:
    tmp = OUT / "_f.png"
    grab(t, tmp)
    im = Image.open(tmp).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(darken)
    im = ImageEnhance.Contrast(im).enhance(1.25)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im


def stroke(d, xy, text, f, fill, sw=7):
    d.text(xy, text, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text(xy, text, font=f, fill=fill)


def ring(d, cx, cy, r, color=RED, w=9):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=w)


# --------------------------------------------------------------------------

def thumb_a(path: Path):
    """
    A - THE SCENE. Aerial of the roadblock, two rings, one word.
    Sells the concrete object the title names. Lowest-risk claim: none.
    """
    im = base(900, darken=0.62, sat=0.42)
    d = ImageDraw.Draw(im)

    # Vignette so the text reads.
    grad = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grad)
    for i in range(220):
        gd.rectangle([0, H - 220 + i, W, H - 220 + i + 1], fill=int(215 * (i / 220)))
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), grad)
    d = ImageDraw.Draw(im)

    ring(d, 405, 315, 78)
    ring(d, 795, 360, 78)
    d.line([(483, 315), (717, 355)], fill=RED, width=5)

    f1 = font(F_BLACK, 108)
    stroke(d, (52, H - 232), "TWO SHOTS", f1, INK)
    f2 = font(F_BLACK, 92)
    stroke(d, (52, H - 126), "UNACCOUNTED", f2, RED)
    im.save(path)


def thumb_b(path: Path):
    """
    B - THE COUNT. Type-led. Reads at feed size better than any photo, and the
    arithmetic is the hook: 8 minus 6 is the whole story.
    """
    im = base(795, darken=0.30, sat=0.20, blur=5)
    d = ImageDraw.Draw(im)

    f_big = font(F_BLACK, 300)
    w8, h8 = tw(d, "8", f_big)
    stroke(d, (78, 150), "8", f_big, INK, sw=9)
    f_lab = font(F_BLACK, 78)
    stroke(d, (78 + w8 + 34, 232), "SHOTS", f_lab, INK)

    d.rectangle([78, 500, 78 + 640, 507], fill=(90, 92, 98))

    f_row = font(F_BOLD, 62)
    stroke(d, (78, 528), "6  ACCOUNTED FOR", f_row, (205, 208, 214), sw=6)
    f_row2 = font(F_BLACK, 74)
    stroke(d, (78, 610), "2  NEVER WERE", f_row2, RED, sw=7)
    im.save(path)


def thumb_c(path: Path):
    """
    C - THE QUOTE. Anchored to Sheriff Shane Nelson's own public statement that
    investigators could not explain the roof shot or its trajectory. Highest
    curiosity, and it is an official's words rather than our accusation.
    """
    im = base(900, darken=0.50, sat=0.32)
    d = ImageDraw.Draw(im)

    d.rectangle([0, 0, W, 172], fill=(9, 9, 11))
    d.rectangle([0, 168, W, 175], fill=AMBER)
    f_k = font(F_BOLD, 40)
    d.text((50, 40), "INVESTIGATORS COULD NOT EXPLAIN IT", font=f_k, fill=AMBER)
    f_s = font(F_BOLD, 34)
    d.text((50, 100), "One bullet hole. Wrong trajectory.", font=f_s,
           fill=(196, 199, 206))

    ring(d, 795, 372, 96, RED, 10)
    d.line([(795, 372 - 128), (795, 372 - 106)], fill=RED, width=8)
    d.line([(795, 372 + 106), (795, 372 + 128)], fill=RED, width=8)
    d.line([(795 - 128, 372), (795 - 106, 372)], fill=RED, width=8)
    d.line([(795 + 106, 372), (795 + 128, 372)], fill=RED, width=8)

    f_b = font(F_BLACK, 96)
    t = "WHO FIRED IT?"
    wt, _ = tw(d, t, f_b)
    stroke(d, (52, H - 176), t, f_b, INK, sw=8)
    im.save(path)


def thumb_d(path: Path):
    """
    D - THE ANNOTATED SCENE. v2 house look: amber header strip carrying the
    source + converted clock (the badge grammar from the video itself), red
    ring on the truck, one claim that is pure arithmetic.
    """
    # First-stop frame (4:37 PM), deliberately: it precedes the shooting, so
    # nothing in it can be a person on the ground. The 4:40 PM aftermath frame
    # contains a dark shape on the snow this close to the shooting that cannot
    # be ruled out as Finicum - it does not go on a thumbnail.
    im = base(712, darken=0.60, sat=0.40)
    d = ImageDraw.Draw(im)

    # Header strip - same grammar as the in-video annotation cards.
    d.rectangle([0, 0, W, 96], fill=(9, 9, 11))
    d.rectangle([0, 92, W, 100], fill=AMBER)
    d.text((44, 24), "FBI AERIAL", font=font(F_BLACK, 44), fill=INK)
    d.text((330, 30), "ACTUAL TIME", font=font(F_BOLD, 26), fill=(170, 173, 180))
    d.text((330, 56), "4:37 PM PST", font=font(F_BLACK, 30), fill=(255, 98, 87))

    ring(d, 645, 320, 105, RED, 10)

    # Bottom vignette for the text.
    grad = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grad)
    for i in range(240):
        gd.rectangle([0, H - 240 + i, W, H - 240 + i + 1], fill=int(220 * (i / 240)))
    im.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), grad)
    d = ImageDraw.Draw(im)

    stroke(d, (44, H - 236), "TWO SHOTS", font(F_BLACK, 104), INK)
    stroke(d, (44, H - 128), "UNCLAIMED", font(F_BLACK, 104), RED)
    im.save(path)


def sheet(paths):
    s = Image.new("RGB", (W, H * len(paths) // 1), (14, 14, 16))
    s = Image.new("RGB", (W // 2 * len(paths) + 24, H // 2), (14, 14, 16))
    for i, p in enumerate(paths):
        s.paste(Image.open(p).resize((W // 2, H // 2)), (i * (W // 2 + 12), 0))
    s.save(OUT / "_sheet.jpg", quality=90)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    d_, b, c = OUT / "thumb_D_annotated.jpg", OUT / "thumb_B_count.jpg", OUT / "thumb_C_quote.jpg"
    thumb_d(d_); thumb_b(b); thumb_c(c)
    (OUT / "_f.png").unlink(missing_ok=True)
    sheet([d_, b, c])
    for p in (d_, b, c):
        print(f"  {p.name}  {p.stat().st_size/1024:.0f} KB")
    print(f"  contact sheet -> {OUT/'_sheet.jpg'}")
