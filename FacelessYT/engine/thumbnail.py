"""
Thumbnail generator — 1280x720, matching the reference channel's formula.

Measured from six of his thumbnails, the formula is rigid:
  * 2-3 words of ALL-CAPS yellow text with a heavy black outline, nearly always
    a question. Never a sentence.
  * One oversized stick-figure head carrying an exaggerated expression, used as
    the focal point. Head is far bigger relative to body than in the video.
  * A saturated background — sky blue, grass green, desert tan, cosmic dark.
    The video is flat white; the thumbnail never is.

Usage:
    python thumbnail.py ../projects/<name>/thumb.json
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("FACELESS_THEME", "theme_stick.json")
sys.path.insert(0, str(Path(__file__).parent))

from playwright.sync_api import sync_playwright

from render import font_css
import scenes_stick as S

W, H = 1280, 720
ROOT = Path(__file__).parent.parent

# Saturated backgrounds. He never uses white here.
BG = {
    "sky":     ("#7EC8F0", "#BFE6FA"),
    "grass":   ("#8FD3F4", "#A8DE7B"),
    "desert":  ("#F2C46B", "#F7E0A8"),
    "cosmic":  ("#1A1436", "#4B2C6B"),
    "warm":    ("#F6D96B", "#FBEFAF"),
    "cold":    ("#5FA8D3", "#9BD0EA"),
    "danger":  ("#E8674F", "#F5A38E"),
    "night":   ("#20304A", "#3E5A80"),
}

# Oversized-head expressions. These are deliberately more extreme than the
# in-video faces — a thumbnail is read at 210px wide.
EXPR = {
    "shock":   {"eye_r": 44, "pupil": 25, "brow": "high", "mouth": "o"},
    "worry":   {"eye_r": 40, "pupil": 21, "brow": "worry", "mouth": "wave"},
    "confused": {"eye_r": 41, "pupil": 22, "brow": "tilt", "mouth": "flat"},
    "stare":   {"eye_r": 46, "pupil": 27, "brow": "flat", "mouth": "flat"},
    "smug":    {"eye_r": 36, "pupil": 19, "brow": "low", "mouth": "smile"},
    "pain":    {"eye_r": 38, "pupil": 20, "brow": "worry", "mouth": "open"},
}


def head(cx: float, cy: float, r: float, expr: str = "stare", ink: str = "#141414") -> str:
    """A single oversized head. The whole thumbnail usually hangs off this."""
    e = EXPR.get(expr, EXPR["stare"])
    er, pr = e["eye_r"] * r / 190, e["pupil"] * r / 190
    ex, ey = r * 0.40, -r * 0.10
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{ink}" stroke-width="{r*0.075}"/>']
    for sx in (-1, 1):
        out.append(f'<circle cx="{cx+sx*ex}" cy="{cy+ey}" r="{er}" fill="#FFFFFF" stroke="{ink}" '
                   f'stroke-width="{r*0.045}"/>')
        # Pupils ride high — that reads as alarm rather than calm.
        out.append(f'<circle cx="{cx+sx*ex}" cy="{cy+ey-er*0.18}" r="{pr}" fill="{ink}"/>')

    # Brow geometry decides the whole expression, so state it in terms of which
    # END is raised rather than raw offsets. Inner-end-DOWN reads angry;
    # inner-end-UP reads worried. Getting these backwards flips the emotion.
    bw, by = r * 0.34, cy + ey - er - r * 0.18
    DY = {                      # (inner_dy, outer_dy) — negative is higher
        "worry": (-bw * 0.40, bw * 0.30),
        "low":   (bw * 0.34, -bw * 0.24),
        "high":  (-bw * 0.34, -bw * 0.46),
        "tilt":  (-bw * 0.34, bw * 0.30),
        "flat":  (0.0, 0.0),
    }
    inner_dy, outer_dy = DY.get(e["brow"], DY["flat"])
    for k, sx in enumerate((-1, 1)):
        # "tilt" is the confused, one-brow-up look, so only skew one side.
        idy = inner_dy if (e["brow"] != "tilt" or k == 0) else 0.0
        ody = outer_dy if (e["brow"] != "tilt" or k == 0) else 0.0
        d = (f'M {cx+sx*(ex-bw*0.75)},{by+idy} L {cx+sx*(ex+bw*0.75)},{by+ody}')
        out.append(f'<path d="{d}" stroke="{ink}" stroke-width="{r*0.058}" stroke-linecap="round"/>')

    my, mw = cy + r * 0.42, r * 0.26
    if e["mouth"] == "o":
        out.append(f'<ellipse cx="{cx}" cy="{my}" rx="{mw*0.62}" ry="{mw*0.90}" fill="{ink}"/>')
    elif e["mouth"] == "open":
        out.append(f'<ellipse cx="{cx}" cy="{my}" rx="{mw*0.85}" ry="{mw*0.62}" fill="{ink}"/>')
    elif e["mouth"] == "wave":
        out.append(f'<path d="M {cx-mw},{my} Q {cx-mw/2},{my-mw*0.5} {cx},{my} T {cx+mw},{my}" fill="none" '
                   f'stroke="{ink}" stroke-width="{r*0.05}" stroke-linecap="round"/>')
    elif e["mouth"] == "smile":
        out.append(f'<path d="M {cx-mw},{my-mw*0.3} Q {cx},{my+mw*0.7} {cx+mw},{my-mw*0.3}" fill="none" '
                   f'stroke="{ink}" stroke-width="{r*0.05}" stroke-linecap="round"/>')
    else:
        out.append(f'<path d="M {cx-mw*0.8},{my} L {cx+mw*0.8},{my}" stroke="{ink}" '
                   f'stroke-width="{r*0.05}" stroke-linecap="round"/>')
    return "".join(out)


def marks(x: float, y: float, n: int = 3, length: float = 190, gap: float = 46,
          rot: float = -16, color: str = "#D8382C") -> str:
    """Red scratch streaks. The `claw` prop reads as a rake at thumbnail scale;
    these are just tapered parallel strokes, which read instantly as scratches."""
    out = []
    for i in range(n):
        ox = (i - (n - 1) / 2) * gap
        out.append(
            f'<path d="M {x+ox},{y} q {length*0.13},{length*0.5} {length*0.03},{length}" '
            f'fill="none" stroke="{color}" stroke-width="18" stroke-linecap="round" '
            f'transform="rotate({rot},{x},{y})"/>')
    return "".join(out)


def headline(text: str, y: float, size: float = 132, fill: str = "#FFE81F",
             stroke: str = "#141414") -> str:
    """Yellow on black outline. paint-order keeps the stroke behind the fill."""
    lines = [l.strip() for l in text.upper().split("|")]
    out = []
    for i, ln in enumerate(lines):
        ly = y + i * size * 1.02
        out.append(
            f'<text x="{W/2}" y="{ly}" text-anchor="middle" dominant-baseline="middle" '
            f'font-family="Fredoka" font-size="{size}" font-weight="600" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{size*0.15}" stroke-linejoin="round" '
            f'paint-order="stroke fill">{S.esc(ln)}</text>')
    return "".join(out)


def build(spec: dict) -> str:
    top, bot = BG.get(spec.get("bg", "sky"), BG["sky"])
    parts = [
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient></defs>',
        f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
    ]
    if spec.get("ground"):
        gy = spec.get("ground_y", 560)
        parts.append(f'<rect x="0" y="{gy}" width="{W}" height="{H-gy}" '
                     f'fill="{S.PAL.get(spec["ground"], spec["ground"])}"/>')

    for p in spec.get("props", []):
        parts.append(S.prop(p["name"], p.get("x", W / 2), p.get("y", 420),
                            S.PAL.get(p.get("color", ""), p.get("color")), p.get("scale", 2.0))
                     .replace('class="pop"', "").replace(f'style="--d:{0.0}s"', ""))

    for f in spec.get("figures", []):
        parts.append(S.figure(f.get("x", W / 2), f.get("y", 690), f.get("pose", "stand"),
                              f.get("face", "neutral"), f.get("scale", 0.62),
                              color=f.get("color"), flip=f.get("flip", False))
                     .replace('class="pop"', ""))

    if spec.get("head"):
        h = spec["head"]
        if h.get("glow", True):
            parts.append(f'<circle cx="{h.get("x", W/2)}" cy="{h.get("y", 430)}" '
                         f'r="{h.get("r", 258)*1.75}" fill="url(#glow)"/>')
        parts.append(head(h.get("x", W / 2), h.get("y", 430), h.get("r", 258),
                          h.get("expr", "stare")))

    for m in spec.get("marks", []):
        parts.append(marks(m.get("x", 900), m.get("y", 300), m.get("n", 3),
                           m.get("length", 190), m.get("gap", 46), m.get("rot", -16)))

    parts.append(headline(spec["text"], spec.get("text_y", 110), spec.get("text_size", 132)))

    body = S.wob("".join(parts)) if spec.get("wobble", True) else "".join(parts)
    return (f'<!doctype html><meta charset="utf-8"><style>{font_css()}'
            f'*{{margin:0;padding:0}}html,body{{width:{W}px;height:{H}px;overflow:hidden}}'
            f'svg{{display:block}}</style>'
            f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            f'{S.defs()}{body}</svg>')


def render(spec: dict, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--force-color-profile=srgb"])
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(build(spec), wait_until="load")
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=str(out))
        b.close()
    return out


if __name__ == "__main__":
    p = Path(sys.argv[1])
    spec = json.loads(p.read_text(encoding="utf-8"))
    dest = Path(sys.argv[2]) if len(sys.argv) > 2 else p.parent / "thumbnail.png"
    print("wrote", render(spec, dest))
