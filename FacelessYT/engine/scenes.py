"""
Scene library — every scene type is a pure function that returns SVG markup.

Design rules (keep these if you add scene types):
  * Work in the full 1920x1080 canvas coordinate space.
  * Animate by adding class="pop" / "draw" / "grow" and style="--d:<delay>s".
    The delays are what make elements arrive one at a time instead of all at once.
  * Never bake captions in here — captions are burned on at assembly from the
    real voiceover timings, so they stay in sync no matter how scenes shift.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

# Which art identity to load. Default is "Driftwood" (the explainer channel);
# set FACELESS_THEME=theme_kids.json to render the toddler channel instead.
# Nothing else in the engine needs to know which skin is active.
_THEME_FILE = os.environ.get("FACELESS_THEME", "theme.json")
THEME = json.loads((Path(__file__).parent.parent / "style" / _THEME_FILE).read_text(encoding="utf-8"))
W, H = THEME["canvas"]["w"], THEME["canvas"]["h"]
INK = THEME["ink"]
SW = THEME["stroke"]
PAL = THEME["palette"]
ORDER = THEME["order"]

# Scenes sit slightly above centre so the caption bar never crowds the art.
CY = 470


def _c(i: int) -> str:
    """Pick a palette colour by index, cycling through the theme's order."""
    return PAL[ORDER[i % len(ORDER)]]


def esc(t: str) -> str:
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# --------------------------------------------------------------------------
# mascot
# --------------------------------------------------------------------------

FACES = {
    "neutral": '<circle cx="-46" cy="-40" r="15" fill="{ink}"/><circle cx="46" cy="-40" r="15" fill="{ink}"/>',
    "happy": (
        '<path d="M -62,-36 Q -46,-58 -30,-36" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M 30,-36 Q 46,-58 62,-36" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M -20,6 Q 0,26 20,6" fill="none" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>'
    ),
    "worried": (
        '<circle cx="-46" cy="-34" r="14" fill="{ink}"/><circle cx="46" cy="-34" r="14" fill="{ink}"/>'
        '<path d="M -66,-72 L -30,-60" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>'
        '<path d="M 66,-72 L 30,-60" stroke="{ink}" stroke-width="9" stroke-linecap="round"/>'
        # Without a mouth the slanted brows alone read as anger, not worry.
        '<path d="M -14,16 Q 0,8 14,16" fill="none" stroke="{ink}" stroke-width="8" stroke-linecap="round"/>'
    ),
    "flat": (
        '<path d="M -60,-40 L -32,-40" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M 32,-40 L 60,-40" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
    ),
    "surprised": (
        '<circle cx="-46" cy="-42" r="17" fill="none" stroke="{ink}" stroke-width="8"/>'
        '<circle cx="46" cy="-42" r="17" fill="none" stroke="{ink}" stroke-width="8"/>'
        '<ellipse cx="0" cy="16" rx="14" ry="18" fill="{ink}"/>'
    ),
    "sleepy": (
        '<path d="M -62,-40 Q -46,-26 -30,-40" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M 30,-40 Q 46,-26 62,-40" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<ellipse cx="0" cy="12" rx="11" ry="14" fill="{ink}"/>'
    ),
    "laugh": (
        '<path d="M -62,-40 Q -46,-60 -30,-40" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M 30,-40 Q 46,-60 62,-40" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
        '<path d="M -26,2 Q 0,34 26,2 Z" fill="{ink}"/>'
    ),
}

_BLOB = ("M -150,-20 C -150,-112 -95,-156 0,-156 C 95,-156 150,-112 150,-20 "
         "C 150,62 100,116 0,116 C -100,116 -150,62 -150,-20 Z")


def mascot(x: float, y: float, color: str, face: str = "neutral",
           scale: float = 1.0, delay: float = 0.0, tilt: float = 0.0) -> str:
    """One blob character. The recurring cast member of the channel."""
    f = FACES.get(face, FACES["neutral"]).format(ink=INK)
    return f'''<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({scale}) rotate({tilt})">
  <ellipse cx="0" cy="150" rx="122" ry="17" fill="{INK}" opacity="0.07"/>
  <rect x="-72" y="96" width="46" height="40" rx="19" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>
  <rect x="26" y="96" width="46" height="40" rx="19" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>
  <path d="{_BLOB}" fill="{color}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
  {f}
</g>'''


# --------------------------------------------------------------------------
# icon set — each drawn inside a 100x100 box centred on (0,0)
# --------------------------------------------------------------------------

def _icon_body(name: str, color: str) -> str:
    s, ink = SW, INK
    I = {
        "brain": (
            f'<path d="M -6,-42 C -34,-46 -52,-28 -48,-8 C -62,4 -56,28 -36,34 C -30,48 -8,52 -6,38 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 6,-42 C 34,-46 52,-28 48,-8 C 62,4 56,28 36,34 C 30,48 8,52 6,38 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,-42 L 0,44" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "book": (
            f'<path d="M -52,-30 C -30,-42 -10,-40 0,-30 L 0,38 C -10,28 -30,26 -52,38 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 52,-30 C 30,-42 10,-40 0,-30 L 0,38 C 10,28 30,26 52,38 Z" '
            f'fill="#FFFDF6" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "clipboard": (
            f'<rect x="-38" y="-44" width="76" height="92" rx="12" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="-17" y="-56" width="34" height="24" rx="9" fill="#FFFDF6" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -20,-6 L 20,-6 M -20,16 L 6,16" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "clock": (
            f'<circle cx="0" cy="4" r="44" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 0,4 L 0,-22 M 0,4 L 22,12" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
        ),
        "bulb": (
            f'<path d="M 0,-46 C 22,-46 38,-30 38,-10 C 38,6 26,14 24,28 L -24,28 C -26,14 -38,6 -38,-10 '
            f'C -38,-30 -22,-46 0,-46 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -18,38 L 18,38 M -14,50 L 14,50" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
        ),
        "chip": (
            f'<rect x="-34" y="-34" width="68" height="68" rx="10" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="-14" y="-14" width="28" height="28" rx="5" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<path d="M -18,-34 L -18,-50 M 0,-34 L 0,-50 M 18,-34 L 18,-50 M -18,34 L -18,50 M 0,34 L 0,50 '
            f'M 18,34 L 18,50 M -34,-18 L -50,-18 M -34,0 L -50,0 M -34,18 L -50,18 M 34,-18 L 50,-18 '
            f'M 34,0 L 50,0 M 34,18 L 50,18" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "phone": (
            f'<rect x="-28" y="-48" width="56" height="96" rx="12" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -10,-36 L 10,-36" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
            f'<circle cx="0" cy="36" r="6" fill="{ink}"/>'
        ),
        "plant": (
            f'<path d="M -26,14 L 26,14 L 20,50 L -20,50 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" '
            f'stroke-linejoin="round"/>'
            f'<path d="M 0,14 L 0,-22" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
            f'<path d="M 0,-8 C -26,-14 -32,-34 -12,-38 C -2,-36 0,-20 0,-8 Z" fill="{color}" stroke="{ink}" '
            f'stroke-width="{s-2}" stroke-linejoin="round"/>'
            f'<path d="M 0,-14 C 26,-20 32,-42 12,-46 C 2,-44 0,-26 0,-14 Z" fill="{color}" stroke="{ink}" '
            f'stroke-width="{s-2}" stroke-linejoin="round"/>'
        ),
        "dollar": (
            f'<path d="M 22,-26 C 14,-38 -22,-40 -22,-16 C -22,4 22,0 22,20 C 22,42 -14,42 -24,28" fill="none" '
            f'stroke="{color}" stroke-width="{s+5}" stroke-linecap="round"/>'
            f'<path d="M 0,-48 L 0,44" stroke="{color}" stroke-width="{s+5}" stroke-linecap="round"/>'
        ),
        "question": f'<text x="0" y="42" text-anchor="middle" font-family="Fredoka" font-size="120" font-weight="600" fill="{color}">?</text>',
        "check": f'<path d="M -34,2 L -10,28 L 36,-28" fill="none" stroke="{color}" stroke-width="{s+6}" stroke-linecap="round" stroke-linejoin="round"/>',
        "cross": f'<path d="M -28,-28 L 28,28 M 28,-28 L -28,28" stroke="{color}" stroke-width="{s+5}" stroke-linecap="round"/>',
        "eye": (
            f'<path d="M -46,0 C -26,-30 26,-30 46,0 C 26,30 -26,30 -46,0 Z" fill="{color}" stroke="{ink}" '
            f'stroke-width="{s}" stroke-linejoin="round"/><circle cx="0" cy="0" r="13" fill="{ink}"/>'
        ),
        "seed": (
            f'<ellipse cx="0" cy="6" rx="24" ry="32" fill="{color}" stroke="{ink}" stroke-width="{s}" '
            f'transform="rotate(-18)"/>'
        ),
        "flask": (
            f'<path d="M -12,-42 L -12,-8 L -34,36 C -38,46 -32,52 -22,52 L 22,52 C 32,52 38,46 34,36 '
            f'L 12,-8 L 12,-42 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -20,-42 L 20,-42" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
        ),
        "globe": (
            f'<circle cx="0" cy="0" r="44" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -44,0 L 44,0 M 0,-44 C 22,-22 22,22 0,44 C -22,22 -22,-22 0,-44" fill="none" '
            f'stroke="{ink}" stroke-width="{s-3}"/>'
        ),
    }
    return I.get(name, I["question"])


def icon(name: str, x: float, y: float, color: str, scale: float = 1.0, delay: float = 0.0) -> str:
    return (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({scale})">'
            f'{_icon_body(name, color)}</g>')


# --------------------------------------------------------------------------
# scene types
# --------------------------------------------------------------------------

def s_title(spec: dict) -> str:
    """Big display card — used to name a concept. Zenn does this ~3x a video."""
    text = esc(spec["text"]).upper()
    t = THEME["title"]
    lines = text.split("|")
    n = len(lines)
    size = spec.get("size", t["size"])
    out = []
    for i, ln in enumerate(lines):
        y = CY + (i - (n - 1) / 2) * size * 1.02
        out.append(f'<text class="pop" style="--d:{i*0.09}s" x="{W/2}" y="{y}" text-anchor="middle" '
                   f'dominant-baseline="middle" font-family="Fredoka" font-size="{size}" '
                   f'font-weight="{t["weight"]}" fill="{INK}" letter-spacing="{t["tracking"]}">{ln.strip()}</text>')
    if spec.get("underline", True):
        # Clear the descenders of the last line, and roughly match its width.
        y = CY + ((n - 1) / 2) * size * 1.02 + size * 0.56
        half = min(760, max(220, max(len(l.strip()) for l in lines) * size * 0.27))
        out.append(f'<path class="draw" style="--d:{n*0.09+0.15}s" pathLength="1" d="M {W/2-half},{y} '
                   f'Q {W/2},{y+26} {W/2+half},{y}" fill="none" stroke="{_c(0)}" stroke-width="14" '
                   f'stroke-linecap="round"/>')
    return "".join(out)


def s_bignum(spec: dict) -> str:
    """A single statistic, dominating the frame."""
    val = esc(str(spec["value"]))
    b = THEME["bignum"]
    out = [f'<text class="pop" x="{W/2}" y="{CY-20}" text-anchor="middle" dominant-baseline="middle" '
           f'font-family="Fredoka" font-size="{b["size"]}" font-weight="{b["weight"]}" fill="{INK}">{val}</text>']
    if spec.get("label"):
        out.append(f'<text class="pop" style="--d:0.25s" x="{W/2}" y="{CY+140}" text-anchor="middle" '
                   f'font-family="Nunito" font-size="52" font-weight="700" fill="{THEME["ink_soft"]}">'
                   f'{esc(spec["label"])}</text>')
    if spec.get("dots", True):
        n = spec.get("dot_count", 4)
        for i in range(n):
            x = W / 2 + (i - (n - 1) / 2) * 92
            out.append(f'<circle class="pop" style="--d:{0.35+i*0.07}s" cx="{x}" cy="{CY+230}" r="30" '
                       f'fill="{_c(i)}" stroke="{INK}" stroke-width="{SW}"/>')
    return "".join(out)


def s_chars(spec: dict) -> str:
    """A row of mascots. The workhorse scene — comparison, family, generations."""
    items = spec["items"]
    n = len(items)
    gap = spec.get("gap", 420 if n <= 3 else 340)
    scale = spec.get("scale", 1.0 if n <= 3 else 0.78)
    out = []
    for i, it in enumerate(items):
        x = W / 2 + (i - (n - 1) / 2) * gap
        sc = scale * it.get("scale", 1.0)
        out.append(mascot(x, CY + it.get("dy", 0), it.get("color", _c(i)),
                          it.get("face", "neutral"), sc, delay=i * 0.16,
                          tilt=it.get("tilt", 0)))
        if it.get("label"):
            out.append(f'<text class="pop" style="--d:{i*0.16+0.2}s" x="{x}" y="{CY+230*sc+70}" '
                       f'text-anchor="middle" font-family="Nunito" font-size="40" font-weight="700" '
                       f'fill="{THEME["ink_soft"]}">{esc(it["label"])}</text>')
    return "".join(out)


def s_line(spec: dict) -> str:
    """A line chart that draws itself on. The single most-used Zenn visual."""
    pts = spec["points"]                       # normalised 0..1, y=0 is bottom
    x0, y0, w, h = 460, CY + 260, 1000, 480
    color = spec.get("color", _c(0))
    d = " ".join(("M" if i == 0 else "L") + f" {x0+px*w},{y0-py*h}" for i, (px, py) in enumerate(pts))
    out = []
    if spec.get("axes", True):
        out.append(f'<path d="M {x0},{y0-h-30} L {x0},{y0} L {x0+w+30},{y0}" fill="none" stroke="{INK}" '
                   f'stroke-width="{THEME["stroke_thin"]}" stroke-linecap="round"/>')
    out.append(f'<path class="draw" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="16" '
               f'stroke-linecap="round" stroke-linejoin="round"/>')
    # optional second leg, e.g. the reversal
    if spec.get("drop"):
        dp = spec["drop"]
        dd = " ".join(("M" if i == 0 else "L") + f" {x0+px*w},{y0-py*h}" for i, (px, py) in enumerate(dp))
        out.append(f'<path class="draw" style="--d:0.85s" pathLength="1" d="{dd}" fill="none" '
                   f'stroke="{spec.get("drop_color", PAL["coral"])}" stroke-width="16" stroke-linecap="round" '
                   f'stroke-linejoin="round"/>')
    for m in spec.get("markers", []):
        mx, my = x0 + m["x"] * w, y0 - m["y"] * h
        out.append(f'<circle class="pop" style="--d:{m.get("d",0.9)}s" cx="{mx}" cy="{my}" r="17" '
                   f'fill="{PAL["coral"]}" stroke="{INK}" stroke-width="{SW-2}"/>')
        if m.get("label"):
            # Sit the label clear of the line: above by default, below if told to.
            ly = my + 72 if m.get("below") else my - 52
            out.append(f'<text class="pop" style="--d:{m.get("d",0.9)+0.1}s" x="{mx}" y="{ly}" '
                       f'text-anchor="middle" font-family="Fredoka" font-size="46" font-weight="600" '
                       f'fill="{INK}">{esc(m["label"])}</text>')
    return "".join(out)


def s_bars(spec: dict) -> str:
    """Bars that grow from the baseline."""
    vals = spec["values"]
    n = len(vals)
    bw = spec.get("bar_w", 150)
    gap = bw + 70
    base = CY + 280
    maxh = 470
    out = []
    for i, v in enumerate(vals):
        x = W / 2 + (i - (n - 1) / 2) * gap - bw / 2
        h = max(0.06, v) * maxh
        col = spec.get("colors", [None] * n)[i] or _c(i)
        out.append(f'<rect class="grow" style="--d:{i*0.13}s" '
                   f'x="{x}" y="{base-h}" width="{bw}" height="{h}" rx="14" fill="{col}" stroke="{INK}" '
                   f'stroke-width="{SW}"/>')
        if spec.get("labels"):
            out.append(f'<text class="pop" style="--d:{i*0.13+0.3}s" x="{x+bw/2}" y="{base+62}" '
                       f'text-anchor="middle" font-family="Nunito" font-size="38" font-weight="700" '
                       f'fill="{THEME["ink_soft"]}">{esc(spec["labels"][i])}</text>')
    out.append(f'<path d="M {W/2-(n*gap)/2-40},{base} L {W/2+(n*gap)/2+40},{base}" stroke="{INK}" '
               f'stroke-width="{THEME["stroke_thin"]}" stroke-linecap="round"/>')
    return "".join(out)


def s_icons(spec: dict) -> str:
    """A row of icons — the generic 'here are the things' scene."""
    items = spec["items"]
    n = len(items)
    gap = spec.get("gap", 380 if n <= 3 else 300)
    scale = spec.get("scale", 2.0 if n <= 3 else 1.5)
    out = []
    for i, it in enumerate(items):
        name = it if isinstance(it, str) else it["name"]
        lbl = None if isinstance(it, str) else it.get("label")
        col = _c(i) if isinstance(it, str) else it.get("color", _c(i))
        x = W / 2 + (i - (n - 1) / 2) * gap
        out.append(icon(name, x, CY, col, scale, delay=i * 0.15))
        if lbl:
            out.append(f'<text class="pop" style="--d:{i*0.15+0.2}s" x="{x}" y="{CY+150*scale/2+80}" '
                       f'text-anchor="middle" font-family="Nunito" font-size="38" font-weight="700" '
                       f'fill="{THEME["ink_soft"]}">{esc(lbl)}</text>')
    return "".join(out)


def s_compare(spec: dict) -> str:
    """LEFT  <op>  RIGHT — for equivalences and trade-offs."""
    op = esc(spec.get("op", "="))
    lx, rx = W / 2 - 420, W / 2 + 420
    out = []
    for side, x, dl in ((spec["left"], lx, 0.0), (spec["right"], rx, 0.3)):
        if side.get("kind") == "mascot":
            out.append(mascot(x, CY, side.get("color", _c(0)), side.get("face", "neutral"),
                              side.get("scale", 1.0), delay=dl))
        elif side.get("kind") == "text":
            out.append(f'<text class="pop" style="--d:{dl}s" x="{x}" y="{CY}" text-anchor="middle" '
                       f'dominant-baseline="middle" font-family="Fredoka" font-size="{side.get("size",120)}" '
                       f'font-weight="600" fill="{INK}">{esc(side["text"])}</text>')
        else:
            out.append(icon(side.get("name", "question"), x, CY, side.get("color", _c(0)),
                            side.get("scale", 2.2), delay=dl))
    out.append(f'<text class="pop" style="--d:0.18s" x="{W/2}" y="{CY}" text-anchor="middle" '
               f'dominant-baseline="middle" font-family="Fredoka" font-size="120" font-weight="600" '
               f'fill="{INK}">{op}</text>')
    return "".join(out)


def s_timeline(spec: dict) -> str:
    """A thick arrow with eras/objects along it."""
    y = CY + 90
    x0, x1 = 300, W - 300
    out = [f'<path class="draw" pathLength="1" d="M {x0},{y} L {x1-70},{y}" fill="none" stroke="{INK}" '
           f'stroke-width="26" stroke-linecap="round"/>',
           f'<path class="pop" style="--d:0.6s" d="M {x1-90},{y-46} L {x1},{y} L {x1-90},{y+46} Z" fill="{INK}"/>']
    items = spec.get("items", [])
    for i, it in enumerate(items):
        name = it if isinstance(it, str) else it["name"]
        x = x0 + 120 + i * ((x1 - x0 - 260) / max(1, len(items) - 1))
        out.append(icon(name, x, y - 190, _c(i), 1.5, delay=0.7 + i * 0.14))
    for key, x, anchor in (("from", x0 + 60, "start"), ("to", x1 - 120, "end")):
        if spec.get(key):
            out.append(f'<text class="pop" style="--d:{1.1 if key=="to" else 0.9}s" x="{x}" y="{y+90}" '
                       f'text-anchor="{anchor}" font-family="Fredoka" font-size="58" font-weight="600" '
                       f'fill="{INK}">{esc(spec[key])}</text>')
    return "".join(out)


def s_arrow(spec: dict) -> str:
    """One enormous arrow. Punctuation, not information."""
    up = spec.get("dir", "up") == "up"
    col = spec.get("color", PAL["mint"] if up else PAL["coral"])
    cy, s = CY, spec.get("scale", 2.6)
    d = ("M 0,-90 L 60,-10 L 24,-10 L 24,90 L -24,90 L -24,-10 L -60,-10 Z" if up else
         "M 0,90 L 60,10 L 24,10 L 24,-90 L -24,-90 L -24,10 L -60,10 Z")
    return (f'<g class="pop" transform="translate({W/2},{cy}) scale({s})">'
            f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="{SW/s*1.6}" stroke-linejoin="round"/></g>')


def s_stack(spec: dict) -> str:
    """Stacked blocks — hierarchy, accumulation, steps."""
    n = spec.get("n", 3)
    bw, bh = spec.get("bar_w", 620), 96
    base = CY + 200
    out = []
    for i in range(n):
        w = bw * (0.55 + 0.45 * (i + 1) / n)
        out.append(f'<rect class="pop" style="--d:{i*0.15}s" x="{W/2-w/2}" y="{base-i*(bh+18)}" '
                   f'width="{w}" height="{bh}" rx="18" fill="{_c(i)}" stroke="{INK}" stroke-width="{SW}"/>')
    return "".join(out)


def s_grid(spec: dict) -> str:
    """A dot grid with the first `filled` highlighted — proportions you can count."""
    total = spec.get("total", 100)
    filled = spec.get("filled", 50)
    cols = spec.get("cols", 20)
    rows = math.ceil(total / cols)
    r = spec.get("r", 22)
    pitch = r * 2.9
    on = spec.get("color", PAL["mint"])
    off = spec.get("off_color", "#DED8CA")
    x0 = W / 2 - (cols - 1) * pitch / 2
    y0 = CY - (rows - 1) * pitch / 2
    out = []
    for i in range(total):
        cx, cy = x0 + (i % cols) * pitch, y0 + (i // cols) * pitch
        # Stagger by row so it fills in like a wave rather than all at once.
        out.append(f'<circle class="pop" style="--d:{(i//cols)*0.07+(i%cols)*0.006:.3f}s" cx="{cx}" '
                   f'cy="{cy}" r="{r}" fill="{on if i < filled else off}"/>')
    if spec.get("label"):
        out.append(f'<text class="pop" style="--d:{rows*0.07+0.2}s" x="{W/2}" y="{y0+rows*pitch+40}" '
                   f'text-anchor="middle" font-family="Fredoka" font-size="62" font-weight="600" '
                   f'fill="{INK}">{esc(spec["label"])}</text>')
    return "".join(out)


RENDERERS = {
    "title": s_title, "bignum": s_bignum, "chars": s_chars, "line": s_line,
    "bars": s_bars, "icons": s_icons, "compare": s_compare, "timeline": s_timeline,
    "arrow": s_arrow, "stack": s_stack, "grid": s_grid,
}

# Scene types whose markup contains looping animations. The renderer treats
# these differently: instead of burst-then-hold it captures the intro plus one
# full loop cycle, and assembly tiles the cycle for the rest of the beat.
LOOP_TYPES: set[str] = set()

# Toddler scene pack (count / shape / colorcard / animal / letter). Optional —
# the explainer channel runs fine without it.
try:
    from scenes_kids import KIDS_RENDERERS
    RENDERERS.update(KIDS_RENDERERS)
except ImportError:
    pass

# Story pack (cast + scenery + song scenes). Depends on scenes_kids for its
# prop vocabulary, so it loads after and degrades away with it.
#
# Gate on the palette, NOT on ImportError: its CAST table does PAL["sunny"] at
# module scope, so under any non-kids theme it raises KeyError during import —
# which sails straight through `except ImportError` and takes down every build.
_CAST_COLOURS = {"sunny", "berry", "leaf", "ocean", "plum", "peach"}
if _CAST_COLOURS <= set(PAL):
    try:
        from scenes_story import STORY_RENDERERS
        RENDERERS.update(STORY_RENDERERS)
        LOOP_TYPES.update(STORY_RENDERERS)
    except ImportError:
        pass


def render_scene(spec: dict) -> str:
    # The theme picks the art library. Imported lazily: scenes_stick imports
    # THEME/W/H from this module, so a top-level import would be circular.
    if THEME.get("library") == "stick":
        import scenes_stick
        return scenes_stick.render_scene(spec)
    fn = RENDERERS.get(spec.get("type"))
    if fn is None:
        raise ValueError(f"unknown scene type {spec.get('type')!r}; known: {sorted(RENDERERS)}")
    return fn(spec)
