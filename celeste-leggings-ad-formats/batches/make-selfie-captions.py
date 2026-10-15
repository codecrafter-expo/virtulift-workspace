"""Caption plates for the selfie unboxing, matched to the supplied reference.

Measured off the reference at 1080x1920:
  white header   centred, two lines, y 0.101-0.139, soft rounded sans, with an
                 emoji row beneath; it swaps to the offer in the final shot
  yellow subtitle centred, ONE short line at a time, around y 0.74,
                 #FCD000, sentence case WITH punctuation

The subtitles are the film's own spoken lines, taken from its prompt, split so
that each caption is one short phrase the way the reference does it - the
two-sentence pocket line becomes two captions.

usage: make-selfie-captions.py <out_dir>
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import placement as placement_table

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

SEMI = "C:/Windows/Fonts/segoeuib.ttf"
EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
W, H = 1080, 1920
WHITE = (255, 255, 255, 255)
YELLOW = (252, 208, 0, 255)

F_HEAD = ImageFont.truetype(SEMI, 74)
F_SUB = ImageFont.truetype(SEMI, 64)
F_EMOJI = ImageFont.truetype(EMOJI, 58)

# header, and the swap to the offer in the last shot - as the reference does
HEADERS = {
    "head_main": ["Unboxing my new", "UltraSculpt leggings"],
    "head_offer": ["Buy 1 get 1 free", "2 pairs for $49.95"],
}
EMOJI_ROW = "\u2728\U0001F5A4\u2601\uFE0F\u2728"

# the film's own lines, with their spoken windows
SUBS = [
    ("s0", "Okay, girls, these finally came."),
    ("s1", "Feel how soft that is."),
    ("s2", "And you cannot see through them."),
    ("s3", "There's a real pocket."),
    ("s4", "My whole phone."),
    ("s5", "And that waistband does not roll."),
    ("s6", "Honestly, I'm ordering a second pair."),
    ("s7", "Perfect."),
]


def shadowed(draw_fn):
    """Render on its own layer, give it a soft dark backing, composite."""
    ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(ink))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 190), (0, 0, W, H), ink.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    return Image.alpha_composite(sh, ink)


def centred(d, text, font, cap_top, fill, emoji=False):
    w = d.textlength(text, font=font)
    b = font.getbbox("H")
    baseline = cap_top + (b[3] - b[1])
    if emoji:
        d.text(((W - w) / 2, cap_top), text, font=font, embedded_color=True)
    else:
        d.text(((W - w) / 2, baseline), text, font=font, fill=fill, anchor="ls")


out = sys.argv[1]
_P = placement_table.SELFIE[placement_table.mode(sys.argv, 2)]
os.makedirs(out, exist_ok=True)

for name, lines in HEADERS.items():
    def fn(d, lines=lines):
        centred(d, lines[0], F_HEAD, int(_P["head"][0] * H), WHITE)
        centred(d, lines[1], F_HEAD, int(_P["head"][1] * H), WHITE)
        centred(d, EMOJI_ROW, F_EMOJI, int(_P["head"][2] * H), WHITE, emoji=True)
    shadowed(fn).save(os.path.join(out, name + ".png"))
    print("%-12s %s / %s" % (name, lines[0], lines[1]))

MAXW = 0.82 * W


def wrap(text, font):
    """Break into at most two lines so neither exceeds MAXW, as the reference
    never lets a caption reach the frame edge."""
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    if probe.textlength(text, font=font) <= MAXW:
        return [text]
    words = text.split()
    best, bd = None, 1e9
    for i in range(1, len(words)):
        a_, b_ = " ".join(words[:i]), " ".join(words[i:])
        wa, wb = probe.textlength(a_, font=font), probe.textlength(b_, font=font)
        if max(wa, wb) <= MAXW and abs(wa - wb) < bd:
            best, bd = (a_, b_), abs(wa - wb)
    return list(best) if best else [text]


for name, text in SUBS:
    lines = wrap(text, F_SUB)

    def fn(d, lines=lines):
        top = int(_P["sub_top"] * H) - (len(lines) - 1) * 76
        for i, ln in enumerate(lines):
            centred(d, ln, F_SUB, top + i * 76, YELLOW)
    im = shadowed(fn)
    bb = im.getbbox()
    im.save(os.path.join(out, name + ".png"))
    print("%-12s %-40s width %.0f%% of frame" % (name, text, (bb[2] - bb[0]) / W * 100))
