#!/usr/bin/env python
"""
hook_image.py - render a caption/hook as a transparent PNG in the @atomlightningyt style:
black text on ONE continuous white rounded block, centred, with colour emoji.

Built as an image rather than ffmpeg drawtext because drawtext cannot do rounded corners,
cannot draw a single block behind multiple lines, and cannot render colour emoji.

    python hook_image.py --text "N3on REVEALS ... 👀😳" --out hook.png
    python hook_image.py --text "..." --out hook.png --fontsize 62 --maxw 860

Emoji: Windows ships Segoe UI Emoji (seguiemj.ttf), a COLR/CPAL colour font. Pillow renders it
only via embedded_color=True, and only at the sizes the font provides, so emoji are drawn in a
separate pass and pasted inline.
"""

import argparse
import os
import sys
import urllib.request

# Twemoji (Twitter/X, CC-BY 4.0) - flat colour PNGs, one file per codepoint sequence.
# Used instead of a colour font because Apple Color Emoji is proprietary (Apple-device
# licence only) and cannot legitimately be installed here. Assets cache to emoji_cache/.
TWEMOJI_BASE = "https://raw.githubusercontent.com/jdecked/twemoji/main/assets/72x72/"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emoji_cache")


def twemoji_png(ch_seq):
    """Fetch (and cache) the Twemoji PNG for a codepoint sequence. None if unavailable."""
    cps = [f"{ord(c):x}" for c in ch_seq if ord(c) != 0xFE0F]
    if not cps:
        return None
    name = "-".join(cps) + ".png"
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        return path if os.path.getsize(path) > 0 else None
    try:
        req = urllib.request.Request(TWEMOJI_BASE + name, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
        return path
    except Exception:
        open(path, "wb").close()      # negative-cache so we do not retry every render
        return None

from PIL import Image, ImageDraw, ImageFont

TEXT_FONTS = [
    r"C:\Windows\Fonts\seguibl.ttf",    # Segoe UI Black - closest installed to TikTok's face
    r"C:\Windows\Fonts\ariblk.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]
EMOJI_FONT = r"C:\Windows\Fonts\seguiemj.ttf"

# Codepoint ranges that should be drawn with the colour emoji font.
def is_emoji(ch):
    o = ord(ch)
    return (0x1F300 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF
            or 0x1F000 <= o <= 0x1F2FF or o in (0xFE0F, 0x2764, 0x203C, 0x2049))


def pick(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    return None


def tokenize(text):
    """Split into runs of (is_emoji, string) so each run uses the right font."""
    runs, cur, cur_e = [], "", None
    for ch in text:
        e = is_emoji(ch)
        if cur_e is None or e == cur_e:
            cur += ch
            cur_e = e
        else:
            runs.append((cur_e, cur))
            cur, cur_e = ch, e
    if cur:
        runs.append((cur_e, cur))
    return runs


def measure_word(word, f_text, f_emoji):
    w = 0
    for e, run in tokenize(word):
        f = f_emoji if (e and f_emoji) else f_text
        try:
            w += f.getbbox(run)[2] if not e else int(f.size * 1.15 * len(run))
        except Exception:
            w += int(f_text.size * 0.6 * len(run))
    return w


def wrap(text, f_text, f_emoji, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if measure_word(trial, f_text, f_emoji) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_line(draw, img, x, y, line, f_text, f_emoji, fill, emoji_set="twemoji"):
    """Draw a line run-by-run, pasting colour emoji as images."""
    VS16 = "\ufe0f"                      # variation selector - never drawn
    for e, run in tokenize(line):
        if not e:
            draw.text((x, y), run, font=f_text, fill=fill)
            x += f_text.getbbox(run)[2] if run else 0
            continue

        for ch in run:
            if ch == VS16:
                continue

            if emoji_set == "twemoji":
                png = twemoji_png(ch)
                if png:
                    sz = int(f_text.size * 1.05)
                    em = Image.open(png).convert("RGBA").resize((sz, sz), Image.LANCZOS)
                    img.alpha_composite(em, (int(x), int(y + f_text.size * 0.12)))
                    x += sz + int(sz * 0.06)
                    continue
                # asset missing -> fall through to the Windows colour font

            if f_emoji:
                sz = int(f_emoji.size * 1.15)
                em = Image.new("RGBA", (sz + 8, sz + 8), (0, 0, 0, 0))
                ed = ImageDraw.Draw(em)
                try:
                    ed.text((0, 0), ch, font=f_emoji, embedded_color=True)
                except TypeError:
                    ed.text((0, 0), ch, font=f_emoji, fill=fill)
                img.alpha_composite(em, (int(x), int(y - sz * 0.06)))
                x += sz
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fontsize", type=int, default=60)
    ap.add_argument("--maxw", type=int, default=860, help="max text width in px")
    ap.add_argument("--padx", type=int, default=None)
    ap.add_argument("--pady", type=int, default=None)
    ap.add_argument("--radius", type=int, default=None)
    ap.add_argument("--emoji-set", choices=["twemoji", "segoe"], default="twemoji",
                    help="twemoji = flat CC-BY set (default); segoe = Windows colour font. "
                         "Apple Color Emoji is proprietary and cannot be used here.")
    ap.add_argument("--bg", default="255,255,255,255")
    ap.add_argument("--fg", default="0,0,0,255")
    a = ap.parse_args()

    tf = pick(TEXT_FONTS)
    if not tf:
        sys.exit("no heavy sans font found")
    f_text = ImageFont.truetype(tf, a.fontsize)
    f_emoji = None
    if os.path.exists(EMOJI_FONT):
        # Segoe UI Emoji only has strikes at certain sizes; 109 is the reliable colour size.
        for trial in (a.fontsize, 109):
            try:
                f_emoji = ImageFont.truetype(EMOJI_FONT, trial)
                break
            except OSError:
                continue

    padx = a.padx if a.padx is not None else int(a.fontsize * 0.42)
    pady = a.pady if a.pady is not None else int(a.fontsize * 0.20)
    radius = a.radius if a.radius is not None else int(a.fontsize * 0.30)

    lines = wrap(a.text, f_text, f_emoji, a.maxw)
    line_h = int(a.fontsize * 1.22)
    widths = [measure_word(l, f_text, f_emoji) for l in lines]
    block_w = max(widths) + padx * 2
    block_h = line_h * len(lines) + pady * 2

    img = Image.new("RGBA", (block_w, block_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, block_w - 1, block_h - 1], radius=radius,
                        fill=tuple(int(v) for v in a.bg.split(",")))

    fg = tuple(int(v) for v in a.fg.split(","))
    for i, line in enumerate(lines):
        x = (block_w - widths[i]) / 2
        y = pady + i * line_h
        draw_line(d, img, x, y, line, f_text, f_emoji, fg, a.emoji_set)

    img.save(a.out)
    print(f"-> {a.out}  {block_w}x{block_h}px  {len(lines)} line(s)")


if __name__ == "__main__":
    main()
