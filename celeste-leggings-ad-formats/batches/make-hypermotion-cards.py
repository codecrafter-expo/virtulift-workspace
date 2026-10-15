"""Build the hyper-motion text plates as timed transparent PNGs.

Typography system, after the source article's bag film but with more weight:
  top label    small sans caps, wide letterspacing, top centre, persistent
  kicker       small sans caps, wide letterspacing, above the hero line
  hero line    serif; the PAYLOAD WORD is set BOLD and underlined, the lead-in
               stays regular, so the eye lands on the claim
  offer        large bold serif, centred in the reserved black space, underlined,
               with the numbers beneath in sans caps

usage: make-hypermotion-cards.py <out_dir>
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import placement as placement_table

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SERIF = "C:/Windows/Fonts/constan.ttf"
SERIF_B = "C:/Windows/Fonts/constanb.ttf"
SANS = "C:/Windows/Fonts/arial.ttf"
SANS_B = "C:/Windows/Fonts/arialbd.ttf"
W, H, M = 1080, 1920, 72

out = sys.argv[1]
_P = placement_table.HYPERMOTION[placement_table.mode(sys.argv, 2)]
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


def runs_width(d, runs, fr, fb):
    return sum(d.textlength(t, font=(fb if b else fr)) for t, b, _ in runs)


def draw_runs(d, x, y, runs, fr, fb, rule_w=5):
    """runs = [(text, bold, underline)] drawn on one baseline."""
    cx = x
    for text, bold, ul in runs:
        f = fb if bold else fr
        d.text((cx, y), text, font=f, fill=(255, 255, 255, 255))
        w = d.textlength(text, font=f)
        if ul:
            asc, desc = f.getmetrics()
            ry = y + asc + 14
            d.line([(cx, ry), (cx + w, ry)], fill=(255, 255, 255, 240), width=rule_w)
        cx += w
    return cx - x


def card(kicker, lines, corner, size=96):
    """kicker + serif lines where the payload word is bold + underlined."""
    im = new()
    d = ImageDraw.Draw(im)
    f_k = ImageFont.truetype(SANS_B, 27)
    fr, fb = ImageFont.truetype(SERIF, size), ImageFont.truetype(SERIF_B, size)
    right = corner.endswith("right")
    n = len(lines)
    # Anchors come from placement.py. The bottom anchor is an absolute y,
    # not a measurement up from the frame edge: measuring from the bottom put
    # every bottom card under Reels chrome.
    y = (_P["card_top"] if corner.startswith("top")
         else _P["card_bottom"] - (n - 1) * (size + 18))
    track(d, (W - M if right else M, y), kicker, f_k, (255, 255, 255, 245), 4.5, right)
    yy = y + 46
    for runs in lines:
        lw = runs_width(d, runs, fr, fb)
        x = (W - M - lw) if right else M
        draw_runs(d, x, yy, runs, fr, fb)
        yy += size + 18
    return im


def toplabel(text="ULTRASCULPT\u2122 KNIT"):
    im = new()
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS_B, 25)
    tot = sum(d.textlength(c, font=f) + 5 for c in text) - 5
    track(d, ((W - tot) / 2, _P["label"]), text, f, (255, 255, 255, 245), 5)
    return im


def pill(im, text, cy, fs=34, pad=58):
    """Solid white pill, dark bold text."""
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS_B, fs)
    tot = sum(d.textlength(c, font=f) + 3 for c in text) - 3
    pw, ph = tot + pad * 2, fs + 54
    x0, y0 = (W - pw) / 2, cy - ph / 2
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=ph / 2, fill=(255, 255, 255, 248))
    track(d, ((W - tot) / 2, cy - fs / 2 - 6), text, f, (12, 12, 12, 255), 3)
    return im


def title():
    im = new()
    d = ImageDraw.Draw(im)
    f_k = ImageFont.truetype(SANS_B, 28)
    fr = ImageFont.truetype(SERIF, 122)
    fb = ImageFont.truetype(SERIF_B, 122)
    k = "WE TRIED TO"
    tot = sum(d.textlength(c, font=f_k) + 5 for c in k) - 5
    track(d, ((W - tot) / 2, _P["kicker_title"]), k, f_k, (255, 255, 255, 245), 5)
    y = _P["hero_title"]
    for runs in ([("BREAK", True, False)], [("THEM.", True, True)]):
        lw = runs_width(d, runs, fr, fb)
        draw_runs(d, (W - lw) / 2, y, runs, fr, fb, rule_w=6)
        y += 140
    pill(im, "BUY 1, GET 1 FREE", _P["title_pill"], fs=36)
    return im


def offer():
    """Closing offer, large, in the black space the film reserves up top."""
    im = new()
    d = ImageDraw.Draw(im)
    f_k = ImageFont.truetype(SANS_B, 27)
    fr = ImageFont.truetype(SERIF, 104)
    fb = ImageFont.truetype(SERIF_B, 104)
    k = "SAME COLOUR, OR PICK ANOTHER"
    tot = sum(d.textlength(c, font=f_k) + 5 for c in k) - 5
    track(d, ((W - tot) / 2, _P["kicker_offer"]), k, f_k, (255, 255, 255, 245), 5)
    y = _P["hero_offer"]
    for runs in ([("BUY 1, GET 1", False, False)], [("FREE.", True, True)]):
        lw = runs_width(d, runs, fr, fb)
        draw_runs(d, (W - lw) / 2, y, runs, fr, fb, rule_w=7)
        y += 124
    pill(im, "58% OFF  \u00b7  2 PAIRS $49.95", _P["offer_pill"], fs=34)
    return im


plates = {
    "label": toplabel(),
    "c0_title": title(),
    "c1_shape": card("PULLED TO ITS LIMIT",
                     [[("KEEPS ITS ", False, False), ("SHAPE.", True, True)]],
                     "bottom-left", 92),
    "c2_pocket": card("A POCKET ON EACH SIDE",
                      [[("HOLDS YOUR", False, False)], [("PHONE.", True, True)]],
                      "top-right", 96),
    "c3_stays": card("NO PULLING THEM UP",
                     [[("STAYS ", False, False), ("UP.", True, True)]],
                     "bottom-left", 104),
    "c4_free": offer(),
}

for name, im in plates.items():
    im.save(os.path.join(out, name + ".png"))
    print("wrote", name)
