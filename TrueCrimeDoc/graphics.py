#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
graphics.py - Original still graphics for the documentary pipeline.

Why this exists, beyond looking good: the single largest risk on a video built
from public-domain government footage is YouTube's REUSED CONTENT rule. Public
domain status does not exempt you - YouTube explicitly names widely-available
public-domain material as a reused-content category absent real transformation.
Original graphics, maps and annotated diagrams ARE the transformation. Every
card this module emits is authored here and exists nowhere else.

Everything is drawn with Pillow against local fonts. No network, no API, no cost.

    python graphics.py --demo        # render one of each into graphics_out/
"""

from __future__ import annotations

import argparse
import math
import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

W, H = 1920, 1080

BG = (10, 10, 11)
PANEL = (22, 23, 26)
INK = (238, 238, 240)
MUTED = (150, 152, 158)
ACCENT = (232, 179, 58)      # amber - headings, keys
ALERT = (208, 74, 62)        # red - the fact the card exists to deliver
ROAD = (58, 60, 66)
SNOW = (196, 202, 210)

F_BLACK = "C:/Windows/Fonts/ariblk.ttf"
F_BOLD = "C:/Windows/Fonts/arialbd.ttf"
F_REG = "C:/Windows/Fonts/arial.ttf"
F_SER = "C:/Windows/Fonts/georgia.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _tw(d: ImageDraw.ImageDraw, text: str, f) -> tuple[int, int]:
    box = d.textbbox((0, 0), text, font=f)
    return box[2] - box[0], box[3] - box[1]


def _canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)


def _footer(d: ImageDraw.ImageDraw, note: str = "") -> None:
    if note:
        d.text((72, H - 74), note, font=font(F_REG, 26), fill=MUTED)


# --------------------------------------------------------------------------

def chapter_card(number: str, title: str, subtitle: str = "",
                 out: Path = Path("chapter.png")) -> Path:
    """Big numbered chapter break."""
    img, d = _canvas()
    d.rectangle([0, H // 2 - 3, W, H // 2 - 1], fill=(38, 39, 44))

    f_num = font(F_BLACK, 190)
    f_tit = font(F_BLACK, 78)
    f_sub = font(F_REG, 38)

    nw, nh = _tw(d, number, f_num)
    d.text(((W - nw) / 2, H / 2 - nh - 96), number, font=f_num, fill=ACCENT)

    lines = textwrap.wrap(title.upper(), 26) or [""]
    y = H / 2 + 46
    for ln in lines:
        lw, lh = _tw(d, ln, f_tit)
        d.text(((W - lw) / 2, y), ln, font=f_tit, fill=INK)
        y += lh + 22

    if subtitle:
        sw, _ = _tw(d, subtitle, f_sub)
        d.text(((W - sw) / 2, y + 18), subtitle, font=f_sub, fill=MUTED)

    img.save(out)
    return out


def quote_card(text: str, attribution: str, out: Path = Path("quote.png"),
               kicker: str = "") -> Path:
    """
    A sourced quotation. Used for official findings - the thing that separates a
    documentary from a re-upload is that it cites.
    """
    img, d = _canvas()
    d.rectangle([120, 150, W - 120, H - 150], fill=PANEL)
    d.rectangle([120, 150, 128, H - 150], fill=ACCENT)

    y = 214
    if kicker:
        d.text((180, y), kicker.upper(), font=font(F_BOLD, 28), fill=ACCENT)
        y += 62

    f_q = font(F_SER, 46)
    for ln in textwrap.wrap(text, 52):
        d.text((180, y), ln, font=f_q, fill=INK)
        y += 68

    d.text((180, y + 34), attribution, font=font(F_REG, 30), fill=MUTED)
    img.save(out)
    return out


def fact_card(heading: str, rows: list[tuple[str, str]],
              out: Path = Path("fact.png"), note: str = "") -> Path:
    """Key/value block - times, counts, charges."""
    img, d = _canvas()
    d.text((120, 118), heading.upper(), font=font(F_BLACK, 60), fill=INK)
    d.rectangle([120, 202, 120 + 150, 208], fill=ACCENT)

    y = 274
    f_k = font(F_BOLD, 34)
    f_v = font(F_REG, 40)
    for k, v in rows[:9]:
        d.text((120, y), k.upper(), font=f_k, fill=MUTED)
        vy = y + 46
        for ln in textwrap.wrap(v, 58):
            d.text((120, vy), ln, font=f_v, fill=INK)
            vy += 52
        y = vy + 34
    _footer(d, note)
    img.save(out)
    return out


def timeline_card(events: list[tuple[str, str]], title: str = "TIMELINE",
                  highlight: int = -1, out: Path = Path("timeline.png")) -> Path:
    """Vertical timeline. highlight indexes the beat to mark in red."""
    img, d = _canvas()
    d.text((120, 96), title.upper(), font=font(F_BLACK, 56), fill=INK)

    x = 200
    top, bottom = 224, H - 120
    d.line([(x, top), (x, bottom)], fill=(52, 54, 60), width=4)

    n = max(len(events), 1)
    step = (bottom - top) / n
    f_t = font(F_BOLD, 36)
    f_e = font(F_REG, 34)

    for i, (t, ev) in enumerate(events[:9]):
        cy = top + step * i + step / 2
        hot = (i == highlight)
        col = ALERT if hot else ACCENT
        r = 15 if hot else 10
        d.ellipse([x - r, cy - r, x + r, cy + r], fill=col)
        d.text((x + 46, cy - 34), t, font=f_t, fill=col)
        wrapped = textwrap.wrap(ev, 46)[:2]
        yy = cy + 10
        for ln in wrapped:
            d.text((x + 46, yy), ln, font=f_e, fill=INK if hot else MUTED)
            yy += 42
    img.save(out)
    return out


def roadblock_diagram(out: Path = Path("roadblock.png"),
                      caption: str = "") -> Path:
    """
    Schematic of the roadblock geometry. Deliberately drawn as a STYLIZED
    DIAGRAM, not a to-scale map - it is an explanatory aid, and it is labelled
    as such on the card so no viewer mistakes it for survey evidence.
    """
    img, d = _canvas()
    d.text((120, 84), "THE ROADBLOCK - SCHEMATIC", font=font(F_BLACK, 54), fill=INK)
    d.text((120, 156), "Not to scale. Illustrative diagram.",
           font=font(F_REG, 28), fill=MUTED)
    if caption:
        d.text((120, 194), caption, font=font(F_REG, 26), fill=MUTED)

    # Highway running lower-left to upper-right. Kept in the upper 60% of the
    # frame so the legend panel below never overlaps the artwork.
    p0, p1 = (250, 640), (1660, 300)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    half = 74

    poly = [
        (p0[0] + nx * half, p0[1] + ny * half),
        (p1[0] + nx * half, p1[1] + ny * half),
        (p1[0] - nx * half, p1[1] - ny * half),
        (p0[0] - nx * half, p0[1] - ny * half),
    ]
    d.polygon(poly, fill=ROAD)

    # Centre line
    steps = 26
    for i in range(steps):
        if i % 2:
            continue
        a = i / steps
        b = min((i + 1) / steps, 1.0)
        d.line([(p0[0] + dx * a, p0[1] + dy * a),
                (p0[0] + dx * b, p0[1] + dy * b)],
               fill=(196, 164, 62), width=5)

    # Snow bank on the north side
    d.polygon([
        (p1[0] + nx * half, p1[1] + ny * half),
        (p1[0] + nx * (half + 150), p1[1] + ny * (half + 150)),
        (p0[0] + nx * (half + 190), p0[1] + ny * (half + 190)),
        (p0[0] + nx * half, p0[1] + ny * half),
    ], fill=(228, 233, 240))

    # Markers go on the diagram; their names go in a legend. Inline labels
    # collide with the road and the snowbank and become unreadable.
    items = [
        ((86, 90, 100), 0.10, -20, "1", "Pursuing units", "following from the initial stop"),
        ((70, 120, 190), 0.62, 4, "2", "Roadblock", "units positioned across the highway"),
        ((216, 216, 222), 0.80, 120, "3", "The truck", "left the road into the snowbank"),
    ]

    f_key = font(F_BLACK, 32)
    for color, t, off, key, _, _ in items:
        cx = p0[0] + dx * t + nx * off
        cy = p0[1] + dy * t + ny * off
        d.rounded_rectangle([cx - 44, cy - 26, cx + 44, cy + 26], 8,
                            fill=color, outline=(12, 12, 14), width=3)
        kw, kh = _tw(d, key, f_key)
        d.text((cx - kw / 2, cy - kh / 2 - 4), key, font=f_key,
               fill=(12, 12, 14) if sum(color) > 380 else INK)

    # Legend on its own panel, below the artwork.
    d.rectangle([0, H - 320, W, H], fill=BG)
    d.rectangle([120, H - 300, W - 120, H - 296], fill=(38, 39, 44))
    ly = H - 244
    d.text((120, ly - 50), "KEY", font=font(F_BOLD, 28), fill=ACCENT)
    for color, _, _, key, label, sub in items:
        d.rounded_rectangle([120, ly, 172, ly + 40], 6, fill=color)
        kw, kh = _tw(d, key, font(F_BOLD, 26))
        d.text((146 - kw / 2, ly + 20 - kh / 2 - 2), key, font=font(F_BOLD, 26),
               fill=(12, 12, 14) if sum(color) > 380 else INK)
        d.text((196, ly - 2), label, font=font(F_BOLD, 30), fill=INK)
        d.text((196, ly + 34), sub, font=font(F_REG, 26), fill=MUTED)
        ly += 84

    img.save(out)
    return out


def title_card(title: str, kicker: str = "", sub: str = "",
               out: Path = Path("title.png")) -> Path:
    img, d = _canvas()
    y = 360
    if kicker:
        d.text((140, y), kicker.upper(), font=font(F_BOLD, 34), fill=ACCENT)
        y += 74
    f = font(F_BLACK, 108)
    for ln in textwrap.wrap(title.upper(), 22):
        d.text((140, y), ln, font=f, fill=INK)
        y += 126
    if sub:
        d.text((140, y + 26), sub, font=font(F_REG, 38), fill=MUTED)
    img.save(out)
    return out


def source_card(out: Path = Path("source.png")) -> Path:
    """
    The provenance card. Both reference channels carry an equivalent; it is the
    single cheapest credibility signal available and it belongs early.
    """
    img, d = _canvas()
    d.text((140, 260), "ABOUT THIS FOOTAGE", font=font(F_BLACK, 62), fill=INK)
    d.rectangle([140, 350, 290, 356], fill=ACCENT)
    body = (
        "The aerial video in this documentary was recorded by the FBI on "
        "January 26, 2016 and released publicly by the Bureau. As a work of "
        "the United States Government it carries no copyright under 17 U.S.C. "
        "Sec. 105.\n\n"
        "The FBI states the footage has been edited only to obscure aircraft "
        "information. Timestamps shown on the video are UTC.\n\n"
        "This channel is not affiliated with, endorsed by, or authorized by "
        "the FBI or any government agency."
    )
    y = 410
    f = font(F_REG, 36)
    for para in body.split("\n\n"):
        for ln in textwrap.wrap(para, 66):
            d.text((140, y), ln, font=f, fill=INK if y < 560 else MUTED)
            y += 50
        y += 26
    img.save(out)
    return out


SRC_VIDEO = Path(__file__).resolve().parent / "footage" / "finicum_fbi_aerial.mp4"


def annotate_frame(t: float, header: str, notes: list[dict],
                   out: Path = Path("annotated.png")) -> Path:
    """
    Midwest Safety's annotation move: hold a frame, point a thick red arrow at
    the thing that matters, name it in a callout box. Built here as a full-frame
    card so the arrow geometry is drawn once, precisely, in PIL rather than
    fought over in ffmpeg.

    notes: [{"tip": (x, y), "box": (x, y), "text": "FINICUM'S TRUCK"}, ...]
    Coordinates are in the 1920x1080 canvas; the 720x480 source frame is
    upscaled x2.25 and pasted at x=150.
    """
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "f.png"
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}",
             "-i", str(SRC_VIDEO), "-frames:v", "1", "-y", str(raw)], check=True)
        frame = Image.open(raw).convert("RGB").resize((1620, 1080), Image.LANCZOS)

    frame = ImageEnhance.Contrast(frame).enhance(1.12)
    frame = ImageEnhance.Color(frame).enhance(0.85)

    img = Image.new("RGB", (W, H), BG)
    img.paste(frame, (150, 0))
    d = ImageDraw.Draw(img)

    # Header strip - source + the frame's own converted timestamp.
    d.rectangle([0, 0, W, 84], fill=(9, 9, 11))
    d.rectangle([0, 82, W, 88], fill=ACCENT)
    d.text((52, 22), header.upper(), font=font(F_BOLD, 34), fill=ACCENT)

    RED = (214, 48, 42)
    f_call = font(F_BLACK, 34)

    for n in notes:
        tx, ty = n["tip"]
        bx, by = n["box"]
        # Shaft from callout toward the tip, stopped short of the arrowhead.
        vx, vy = tx - bx, ty - by
        L = math.hypot(vx, vy) or 1.0
        ux, uy = vx / L, vy / L
        sx, sy = tx - ux * 34, ty - uy * 34
        d.line([(bx, by), (sx, sy)], fill=RED, width=10)
        # Arrowhead.
        px, py = -uy, ux
        d.polygon([(tx, ty),
                   (tx - ux * 40 + px * 20, ty - uy * 40 + py * 20),
                   (tx - ux * 40 - px * 20, ty - uy * 40 - py * 20)], fill=RED)
        # Callout box, centred on its anchor.
        w_t, h_t = _tw(d, n["text"], f_call)
        pad = 22
        d.rounded_rectangle([bx - w_t / 2 - pad, by - h_t / 2 - pad,
                             bx + w_t / 2 + pad, by + h_t / 2 + pad],
                            12, fill=(10, 10, 12), outline=RED, width=4)
        d.text((bx - w_t / 2, by - h_t / 2 - 6), n["text"], font=f_call, fill=INK)

    d.text((52, H - 46), "Frame held for annotation. Positions as shown at this timestamp.",
           font=font(F_REG, 24), fill=MUTED)
    img.save(out)
    return out


def route_card(out: Path = Path("route.png")) -> Path:
    """The road north - schematic of the convoy's route. Not to scale."""
    img, d = _canvas()
    d.text((120, 84), "THE ROAD NORTH - U.S. 395", font=font(F_BLACK, 54), fill=INK)
    d.text((120, 158), "Burns to John Day, about 70 miles. Schematic, not to scale.",
           font=font(F_REG, 28), fill=MUTED)

    x = 1210
    top, bot = 240, 960
    # Road with centre dashes.
    d.rectangle([x - 34, top, x + 34, bot], fill=ROAD)
    for y in range(top + 16, bot - 16, 56):
        d.rectangle([x - 4, y, x + 4, y + 28], fill=(196, 164, 62))

    f_n = font(F_BLACK, 40)
    f_s = font(F_REG, 30)

    def node(y, color, name, sub, r=18):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color,
                  outline=(12, 12, 14), width=4)
        w_n, _ = _tw(d, name, f_n)
        d.text((x - 90 - w_n, y - 30), name, font=f_n, fill=INK)
        w_s, _ = _tw(d, sub, f_s)
        d.text((x - 90 - w_s, y + 18), sub, font=f_s, fill=MUTED)

    node(bot - 40, (216, 216, 222), "BURNS", "the convoy departs, afternoon")
    node((top + bot) // 2 + 60, (208, 74, 62), "MILEPOST 50", "the stop - 4:25 PM", r=24)

    # County line the convoy never crossed.
    yline = top + 150
    for xx in range(560, x + 140, 46):
        d.rectangle([xx, yline - 3, xx + 24, yline + 3], fill=ACCENT)
    d.text((560, yline - 52), "GRANT COUNTY LINE - NEVER CROSSED",
           font=font(F_BOLD, 30), fill=ACCENT)

    node(top + 40, (86, 90, 100), "JOHN DAY", "the meeting they never reached")

    img.save(out)
    return out


def titan_hull_card(out: Path = Path("hull.png")) -> Path:
    """
    Schematic of the Titan hull, drawn to explain one testified fact: the
    design moved from a planned 7-10 inch carbon wall to 5 inches. Original
    illustrative diagram, labelled as such - not an engineering drawing.
    """
    img, d = _canvas()
    d.text((120, 84), "THE HULL - SCHEMATIC", font=font(F_BLACK, 54), fill=INK)
    d.text((120, 156), "Illustrative diagram, not an engineering drawing. "
                       "Figures as stated in sworn testimony.",
           font=font(F_REG, 28), fill=MUTED)

    cx, cy = 960, 560
    # Cylinder body (side view): two hemispheric ends, carbon barrel between.
    body_l, body_r, ry = cx - 430, cx + 430, 180
    d.rounded_rectangle([body_l, cy - ry, body_r, cy + ry], 40,
                        outline=(120, 124, 132), width=6, fill=(30, 31, 35))
    # Titanium end domes
    for ex, flip in ((body_l, 1), (body_r, -1)):
        d.pieslice([ex - 130, cy - ry, ex + 130, cy + ry],
                   90 if flip == 1 else -90, 270 if flip == 1 else 90,
                   fill=(52, 54, 62), outline=(150, 154, 162), width=6)
    d.text((body_l - 118, cy + ry + 26), "TITANIUM DOME", font=font(F_BOLD, 26),
           fill=MUTED)
    d.text((body_r - 40, cy + ry + 26), "TITANIUM DOME", font=font(F_BOLD, 26),
           fill=MUTED)
    d.text((cx - 170, cy - 24), "CARBON FIBER BARREL", font=font(F_BLACK, 34),
           fill=INK)

    # The wall-thickness callout - the entire point of the card.
    wx = cx + 120
    d.rectangle([wx, cy - ry, wx + 26, cy - ry + 64], fill=(208, 74, 62))
    d.line([(wx + 13, cy - ry - 90), (wx + 13, cy - ry - 8)], fill=ACCENT, width=4)
    d.text((wx - 320, cy - ry - 148), "PLANNED: 7 TO 10 INCHES",
           font=font(F_BLACK, 36), fill=MUTED)
    d.text((wx - 320, cy - ry - 100), "BUILT: 5 INCHES",
           font=font(F_BLACK, 44), fill=(208, 74, 62))

    d.text((120, H - 92), "Per testimony of the former Director of Marine "
                          "Operations, USCG Marine Board hearing, Sept. 17, 2024.",
           font=font(F_REG, 26), fill=MUTED)
    img.save(out)
    return out


def depth_card(out: Path = Path("depth.png")) -> Path:
    """Vertical depth scale: surface -> Titanic. Original diagram."""
    img, d = _canvas()
    d.text((120, 84), "THE DIVE", font=font(F_BLACK, 54), fill=INK)
    d.text((120, 156), "Depth to the Titanic wreck site. Schematic scale.",
           font=font(F_REG, 28), fill=MUTED)

    x = 1300
    top, bot = 250, 980
    # Water gradient
    for i in range(bot - top):
        f = i / (bot - top)
        col = (int(16 + 8 * (1 - f)), int(38 + 60 * (1 - f)), int(66 + 110 * (1 - f)))
        d.rectangle([x - 220, top + i, x + 220, top + i + 1], fill=col)
    d.rectangle([x - 220, top, x + 220, bot], outline=(70, 74, 84), width=4)

    marks = [
        (0.00, "SURFACE", "0 m"),
        (0.08, "SUNLIGHT ENDS", "~200 m"),
        (0.88, "TITANIC WRECK", "~3,800 m"),
        (0.96, "TITAN'S CLAIMED RATING", "4,000 m"),
    ]
    for f, label, val in marks:
        y = top + int((bot - top) * f)
        hot = "TITANIC" in label
        d.line([(x - 220, y), (x + 220, y)],
               fill=(208, 74, 62) if hot else (170, 174, 182), width=5 if hot else 3)
        d.text((x - 760, y - 26), label, font=font(F_BLACK, 34),
               fill=(208, 74, 62) if hot else INK)
        d.text((x - 760, y + 16), val, font=font(F_REG, 28), fill=MUTED)
    img.save(out)
    return out


# --------------------------------------------------------------------------
# Video-essay grammar (measured from @SunnyV2, see ep002 recon):
# stat pops on a two-tone red radial-ray background, white document cards
# with filled red highlight boxes, distressed condensed title type.
# --------------------------------------------------------------------------

SB_LIGHT = (127, 18, 30)      # ray light band
SB_DARK = (56, 0, 1)          # ray dark band / vignette
SB_RED = (200, 16, 46)        # highlight box red
SB_ORANGE = (245, 158, 44)


def _starburst() -> Image.Image:
    """Two-tone radial rays with a heavy corner vignette."""
    img = Image.new("RGB", (W, H), SB_DARK)
    d = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2
    rays = 28
    R = 1500
    for i in range(rays):
        a0 = (i / rays) * 2 * math.pi
        a1 = ((i + 0.5) / rays) * 2 * math.pi
        d.polygon([(cx, cy),
                   (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                   (cx + R * math.cos(a1), cy + R * math.sin(a1))],
                  fill=SB_LIGHT)
    # vignette
    vig = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vig)
    for r in range(20):
        k = int(120 * (r / 20) ** 2)
        dv.ellipse([-300 + r * 40, -300 + r * 26, W + 300 - r * 40, H + 300 - r * 26],
                   outline=k, width=44)
    dark = Image.new("RGB", (W, H), SB_DARK)
    img = Image.composite(dark, img, vig.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(60)))
    return img


def stat_card(label: str, value: str, out: Path = Path("stat.png"),
              value_color=INK) -> Path:
    """Giant stat on the ray background: small letterspaced label, huge value."""
    img = _starburst()
    d = ImageDraw.Draw(img)
    f_lab = font(F_BOLD, 52)
    lab = " ".join(label.upper())
    w_l, _ = _tw(d, lab, f_lab)
    d.text(((W - w_l) / 2 + 3, 293), lab, font=f_lab, fill=(0, 0, 0))
    d.text(((W - w_l) / 2, 290), lab, font=f_lab, fill=(238, 210, 214))

    size = 300
    f_val = font(F_BLACK, size)
    w_v, _ = _tw(d, value, f_val)
    while w_v > W - 240 and size > 90:
        size -= 20
        f_val = font(F_BLACK, size)
        w_v, _ = _tw(d, value, f_val)
    y = (H - size) / 2 + 30
    d.text(((W - w_v) / 2 + 10, y + 10), value, font=f_val, fill=(20, 0, 0))
    d.text(((W - w_v) / 2, y), value, font=f_val, fill=value_color)
    img.save(out)
    return out


def doc_quote(text: str, highlight: str, attribution: str,
              out: Path = Path("docq.png"), box_color=SB_RED) -> Path:
    """
    White document card, dark serif text, the key phrase in a filled red box
    with white text - the signature highlight treatment.
    """
    img = Image.new("RGB", (W, H), (24, 24, 27))
    doc = Image.new("RGB", (W - 240, H - 200), (245, 243, 238))
    dd = ImageDraw.Draw(doc)

    f_q = font(F_SER, 52)
    f_a = font(F_REG, 30)
    pad_x, y = 90, 90
    hl_norm = highlight.lower()

    for line in textwrap.wrap(text, 52):
        # Split the line into (pre, hit, post) if the highlight crosses it.
        low = line.lower()
        idx = low.find(hl_norm) if hl_norm else -1
        if idx < 0:
            # partial overlap: highlight any word of the phrase present
            dd.text((pad_x, y), line, font=f_q, fill=(28, 28, 32))
        else:
            pre, hit, post = line[:idx], line[idx:idx + len(highlight)], line[idx + len(highlight):]
            x = pad_x
            if pre:
                dd.text((x, y), pre, font=f_q, fill=(28, 28, 32))
                x += _tw(dd, pre, f_q)[0]
            w_h, h_h = _tw(dd, hit, f_q)
            dd.rectangle([x - 8, y - 4, x + w_h + 8, y + h_h + 18], fill=box_color)
            dd.text((x, y), hit, font=f_q, fill=(255, 255, 255))
            x += w_h
            if post:
                dd.text((x, y), post, font=f_q, fill=(28, 28, 32))
        y += 78

    if attribution:
        dd.text((pad_x, y + 26), attribution, font=f_a, fill=(120, 118, 112))

    # subtle shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.rectangle([132, 116, W - 108, H - 64], fill=(0, 0, 0, 140))
    from PIL import ImageFilter as _IF
    sh = sh.filter(_IF.GaussianBlur(18))
    img.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh)
    img.paste(doc, (120, 100))
    img.save(out)
    return out


def title_sunny(small: str, big: str, boxed_word: str,
                out: Path = Path("title2.png")) -> Path:
    """Condensed all-caps title, one word in a red rounded box, on black."""
    img = Image.new("RGB", (W, H), (8, 8, 9))
    d = ImageDraw.Draw(img)
    f_s = font("C:/Windows/Fonts/impact.ttf", 74)
    f_b = font("C:/Windows/Fonts/impact.ttf", 210)

    w_s, _ = _tw(d, small.upper(), f_s)
    d.text(((W - w_s) / 2 + 4, 264), small.upper(), font=f_s, fill=(0, 0, 0))
    d.text(((W - w_s) / 2, 258), small.upper(), font=f_s, fill=(212, 213, 218))

    words = big.upper().split()
    widths = []
    for wd in words:
        ww, _ = _tw(d, wd, f_b)
        widths.append(ww + (76 if wd == boxed_word.upper() else 0))
    total = sum(widths) + 40 * (len(words) - 1)
    x = (W - total) / 2
    for wd, ww in zip(words, widths):
        if wd == boxed_word.upper():
            d.rounded_rectangle([x, 400, x + ww, 400 + 250], 26, fill=SB_RED)
            d.text((x + 38, 412), wd, font=f_b, fill=(255, 255, 255))
        else:
            d.text((x + 8, 420), wd, font=f_b, fill=(0, 0, 0))
            d.text((x, 412), wd, font=f_b, fill=(244, 244, 246))
        x += ww + 40
    img.save(out)
    return out


def demo(outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    title_card("Forty One Days", kicker="Malheur, Oregon - January 2016",
               sub="A documentary built from released federal footage",
               out=outdir / "01_title.png")
    source_card(outdir / "02_source.png")
    chapter_card("01", "The Occupation", "January 2 - January 26, 2016",
                 outdir / "03_chapter.png")
    timeline_card([
        ("4:00 PM", "Convoy departs the refuge for a meeting in John Day"),
        ("4:25 PM", "Traffic stop on U.S. 395"),
        ("4:30 PM", "The truck leaves the stop"),
        ("4:31 PM", "The truck reaches the roadblock"),
    ], "JANUARY 26, 2016", highlight=3, out=outdir / "04_timeline.png")
    roadblock_diagram(outdir / "05_roadblock.png",
                      caption="Positions approximate, based on published findings.")
    quote_card("Placeholder for a sourced finding, rendered verbatim and "
               "attributed on screen.",
               "- Source, date", outdir / "06_quote.png", kicker="official finding")
    fact_card("The Investigation", [
        ("Investigating agency", "Placeholder"),
        ("Shots fired", "Placeholder"),
        ("Outcome", "Placeholder"),
    ], outdir / "07_fact.png", note="Sources listed in the description.")
    print(f"  wrote {len(list(outdir.glob('*.png')))} cards -> {outdir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out", default="graphics_out")
    a = ap.parse_args()
    if a.demo:
        demo(Path(a.out))
    else:
        ap.print_help()
