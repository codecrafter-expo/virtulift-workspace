"""
Thumbnail generator — 1920x1080 PNGs from the same SVG engine as the episodes.

  python thumbnail.py           # render every variant
  python thumbnail.py --only a

Design constraints, which are not the same as the episode constraints:

  * A thumbnail is consumed at ~320px wide on a phone. Anything that reads
    fine on this monitor at full size is roughly 6x too small in the feed.
    So: one dominant idea, enormous type, no more than three subjects.
  * Text gets an ink outline (paint-order:stroke) so it survives against any
    background YouTube composites it over.
  * No animation classes here — these are static compositions, so the burst
    is a single settled frame.
  * Same palette and cast as the episodes. A thumbnail that doesn't look like
    the content is a bounce.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("FACELESS_THEME", "theme_kids.json")

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "engine"))

import scenes
from render import Renderer
from scenes import INK, PAL, THEME, W, H, esc
from scenes_kids import _item_markup

DISPLAY = THEME["fonts"]["display"]
BG = THEME["bg"]
OUT = HERE / "thumbnails"


def txt(x, y, s, size, fill, sw=14, anchor="middle", weight=600) -> str:
    """Outlined display type. The stroke is what keeps it legible at 320px."""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{DISPLAY}" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'stroke="{INK}" stroke-width="{sw}" paint-order="stroke" '
            f'stroke-linejoin="round">{esc(s)}</text>')


def badge(cx, cy, label="24/7 LIVE", w=430, h=118) -> str:
    """Red pill. The one element allowed to be loud."""
    return (f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="{h/2}" '
            f'fill="#E03B2F" stroke="{INK}" stroke-width="9"/>'
            f'<circle cx="{cx-w/2+56}" cy="{cy}" r="19" fill="#FFFDF6"/>'
            + txt(cx + 28, cy + 21, label, 62, "#FFFDF6", sw=0))


def item(name, x, y, color, scale) -> str:
    return (f'<g transform="translate({x},{y}) scale({scale})">'
            f'{_item_markup(name, color)}</g>')


# --------------------------------------------------------------------------

def variant_a() -> str:
    """ABC / 123 stacked left, four subjects right. The safe default.

    Strict left/right split: type never crosses x=1050, art never crosses it
    going the other way. Overlap is the fastest way to make a thumbnail
    unreadable at feed size.
    """
    return "".join([
        badge(300, 130),
        txt(540, 500, "ABC", 300, PAL["berry"]),
        txt(540, 780, "123", 300, PAL["ocean"]),
        txt(540, 930, "COLORS · SHAPES · ANIMALS", 56, PAL["plum"], sw=10),
        item("cat", 1330, 330, PAL["sunny"], 3.3),
        item("star", 1690, 330, PAL["berry"], 3.3),
        item("duck", 1330, 720, PAL["ocean"], 3.3),
        item("apple", 1690, 720, PAL["leaf"], 3.3),
    ])


def variant_b() -> str:
    """Counting-forward: one giant numeral, countable objects beneath."""
    return "".join([
        txt(430, 470, "123", 400, PAL["sunny"]),
        txt(430, 690, "COUNT", 130, PAL["berry"], sw=11),
        txt(430, 830, "WITH ME", 130, PAL["berry"], sw=11),
        # Pitch 300 at scale 2.4 — a duck is ~150 wide at that scale, so the
        # rows sit clear of each other and inside the 1920 frame. At 3.6 they
        # overlapped and the third ran off the edge.
        item("duck", 1130, 420, PAL["sunny"], 2.4),
        item("duck", 1430, 420, PAL["sunny"], 2.4),
        item("duck", 1730, 420, PAL["sunny"], 2.4),
        item("apple", 1130, 760, PAL["berry"], 2.4),
        item("apple", 1430, 760, PAL["berry"], 2.4),
        item("apple", 1730, 760, PAL["berry"], 2.4),
        badge(1430, 130, "24/7 LIVE", 400, 108),
    ])


def variant_c() -> str:
    """Animal-forward. Faces outperform abstract shapes with this audience.

    Three subjects, not five: at 320px wide, five faces become texture. The
    lower band is reserved for type and stays empty of art.
    """
    return "".join([
        item("cat", 380, 380, PAL["sunny"], 3.8),
        item("cow", 960, 380, PAL["peach"], 3.8),
        item("elephant", 1540, 380, PAL["ocean"], 3.8),
        txt(960, 830, "LEARN & PLAY", 170, PAL["plum"]),
        badge(960, 990),
    ])


def variant_d() -> str:
    """Shapes + colours, no faces — the counter-programming test."""
    return "".join([
        item("circle", 330, 330, PAL["berry"], 2.6),
        item("square", 680, 330, PAL["sunny"], 2.6),
        item("triangle", 1030, 330, PAL["ocean"], 2.6),
        item("star", 1380, 330, PAL["plum"], 2.6),
        item("heart", 1720, 330, PAL["peach"], 2.6),
        txt(960, 720, "SHAPES", 210, PAL["leaf"]),
        txt(960, 900, "& COLORS", 170, PAL["ocean"]),
        badge(300, 990),
    ])


def variant_e() -> str:
    """The cast. Recognizable recurring characters are the strongest brand
    asset this channel now has — this is the variant to run once the story
    episodes are in the loop."""
    from scenes_story import CAST, character, background
    out = [background("meadow")]
    xs = [340, 650, 960, 1270, 1580]
    faces = ["laugh", "happy", "neutral", "happy", "happy"]
    for (name, x, face) in zip(CAST, xs, faces):
        out.append(character(name, x, 640, face=face, scale=1.15, anim="none"))
    out.append(txt(960, 950, "LEARN & PLAY ALL DAY", 108, "#FFFDF6", sw=16))
    out.append(badge(1600, 130))
    return "".join(out)


VARIANTS = {"a": variant_a, "b": variant_b, "c": variant_c, "d": variant_d,
            "e": variant_e}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, choices=sorted(VARIANTS))
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    keys = [args.only] if args.only else sorted(VARIANTS)

    # Register as scene types so the standard Renderer pipeline applies (fonts
    # embedded, sRGB, correct canvas) without duplicating any of it here.
    for k in keys:
        scenes.RENDERERS[f"_thumb_{k}"] = lambda spec, fn=VARIANTS[k]: fn()

    r = Renderer()
    try:
        for k in keys:
            tmp = OUT / f"_{k}"
            r.scene_frames({"type": f"_thumb_{k}"}, tmp, fps=1)
            frames = sorted(tmp.glob("f*.png"))
            dest = OUT / f"thumb_{k}.png"
            dest.write_bytes(frames[-1].read_bytes())
            for f in frames:
                f.unlink()
            tmp.rmdir()
            kb = dest.stat().st_size / 1024
            print(f"  {dest.name}  {W}x{H}  {kb:.0f} KB")
    finally:
        r.close()

    print(f"\n  {OUT}")
    print("  YouTube accepts 1920x1080 PNG (max 2 MB). Upload in Live Control")
    print("  Room -> Edit -> thumbnail.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
