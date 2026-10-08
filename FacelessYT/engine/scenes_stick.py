"""
Stick-figure scene library — the hand-drawn marker format.

Differences from the blob library that matter:
  * White ground, with optional colour bands (grass / dirt / sky / water).
  * Every drawing runs through an feTurbulence displacement filter, which is
    what makes clean SVG read as marker-drawn rather than vector-perfect.
  * Figures are posed skeletons, not a single blob path — pose and expression
    carry the storytelling, so the pose table is the heart of this file.
  * No captions. The reference format burns none; the art carries the meaning.
"""
from __future__ import annotations

import math

from scenes import THEME, W, H, INK, SW, PAL, ORDER, esc

CY = 540                      # this format centres in frame — no caption bar to dodge
GROUND_Y = 860                # default standing line
FIG = THEME.get("figure", {"height": 430, "head_r": 54, "default_scale": 1.15})
HEAD_R = FIG["head_r"]


def _c(i: int) -> str:
    return PAL[ORDER[i % len(ORDER)]]


# --------------------------------------------------------------------------
# the hand-drawn filter
# --------------------------------------------------------------------------

def defs() -> str:
    w = THEME.get("wobble", {})
    if not w.get("enabled", True):
        return ""
    return (f'<defs><filter id="wob" x="-10%" y="-10%" width="120%" height="120%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="{w.get("frequency",0.011)}" '
            f'numOctaves="{w.get("octaves",3)}" seed="4" result="n"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{w.get("scale",7)}" '
            f'xChannelSelector="R" yChannelSelector="G"/></filter></defs>')


def wob(inner: str) -> str:
    """Wrap markup so it picks up the marker wobble."""
    return f'<g filter="url(#wob)">{inner}</g>' if THEME.get("wobble", {}).get("enabled", True) else inner


# --------------------------------------------------------------------------
# ground / sky bands
# --------------------------------------------------------------------------

def band(y: float, h: float, color: str, delay: float = 0.0, x: float = 0, w: float = None) -> str:
    w = W if w is None else w
    return (f'<rect class="pop" style="--d:{delay}s" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{color}"/>')


def _bands(spec: dict) -> str:
    """Optional sky/ground colour bands behind a scene."""
    out = []
    if spec.get("sky"):
        out.append(band(0, spec.get("sky_h", 420), PAL.get(spec["sky"], spec["sky"])))
    g = spec.get("ground")
    if g:
        gy = spec.get("ground_y", GROUND_Y)
        out.append(band(gy, H - gy, PAL.get(g, g), x=spec.get("ground_x", 0),
                        w=spec.get("ground_w")))
    return "".join(out)


# --------------------------------------------------------------------------
# the figure
# --------------------------------------------------------------------------
# Poses are limb polylines in a local space with feet at y=0, head up at -400.

_HIP, _SHO, _NECK = -170, -290, -320

POSES = {
    "stand":  {"la": [(0, _SHO), (-52, -215), (-64, -140)], "ra": [(0, _SHO), (52, -215), (64, -140)],
               "ll": [(0, _HIP), (-40, -85), (-52, 0)], "rl": [(0, _HIP), (40, -85), (52, 0)]},
    "walk":   {"la": [(0, _SHO), (-62, -220), (-50, -145)], "ra": [(0, _SHO), (58, -230), (74, -160)],
               "ll": [(0, _HIP), (-62, -80), (-96, 0)], "rl": [(0, _HIP), (44, -84), (66, 0)]},
    "point":  {"la": [(0, _SHO), (-48, -218), (-58, -148)], "ra": [(0, _SHO), (74, -292), (152, -296)],
               "ll": [(0, _HIP), (-40, -85), (-54, 0)], "rl": [(0, _HIP), (40, -85), (54, 0)]},
    "armsup": {"la": [(0, _SHO), (-72, -352), (-96, -424)], "ra": [(0, _SHO), (72, -352), (96, -424)],
               "ll": [(0, _HIP), (-42, -85), (-56, 0)], "rl": [(0, _HIP), (42, -85), (56, 0)]},
    "shrug":  {"la": [(0, _SHO), (-78, -262), (-92, -324)], "ra": [(0, _SHO), (78, -262), (92, -324)],
               "ll": [(0, _HIP), (-40, -85), (-52, 0)], "rl": [(0, _HIP), (40, -85), (52, 0)]},
    "fall":   {"la": [(0, _SHO), (-86, -336), (-146, -300)], "ra": [(0, _SHO), (88, -330), (150, -368)],
               "ll": [(0, _HIP), (-72, -92), (-128, -44)], "rl": [(0, _HIP), (66, -96), (118, -30)]},
    "run":    {"la": [(0, _SHO), (-70, -246), (-40, -186)], "ra": [(0, _SHO), (76, -252), (118, -308)],
               "ll": [(0, _HIP), (-78, -96), (-116, -22)], "rl": [(0, _HIP), (56, -70), (96, -66)]},
    "sit":    {"la": [(0, _SHO), (-54, -224), (-64, -168)], "ra": [(0, _SHO), (54, -224), (64, -168)],
               "ll": [(0, _HIP), (-76, -152), (-76, -80)], "rl": [(0, _HIP), (76, -152), (76, -80)]},
    "climb":  {"la": [(0, _SHO), (-58, -364), (-70, -436)], "ra": [(0, _SHO), (62, -358), (74, -430)],
               "ll": [(0, _HIP), (-72, -108), (-58, -34)], "rl": [(0, _HIP), (58, -96), (72, -18)]},
    "reach":  {"la": [(0, _SHO), (-50, -220), (-60, -150)], "ra": [(0, _SHO), (80, -336), (140, -392)],
               "ll": [(0, _HIP), (-40, -85), (-54, 0)], "rl": [(0, _HIP), (40, -85), (54, 0)]},
}

# Expression lives almost entirely in the eyebrows.
BROWS = {
    "neutral":  [(-34, -20, -12, -22), (12, -22, 34, -20)],
    "worried":  [(-36, -26, -12, -14), (12, -14, 36, -26)],
    "angry":    [(-36, -12, -12, -26), (12, -26, 36, -12)],
    "surprised": [(-36, -30, -12, -32), (12, -32, 36, -30)],
    "happy":    [(-34, -24, -12, -28), (12, -28, 34, -24)],
    "sad":      [(-36, -14, -12, -26), (12, -26, 36, -14)],
}


def figure(x: float, y: float = GROUND_Y, pose: str = "stand", face: str = "neutral",
           scale: float = None, delay: float = 0.0, color: str = None,
           flip: bool = False, glasses: bool = False, hair: bool = False,
           tilt: float = 0.0) -> str:
    """One stick figure. `color` clothes the limbs; default is bare black lines."""
    scale = FIG["default_scale"] if scale is None else scale
    p = POSES.get(pose, POSES["stand"])
    limb = color or INK
    lw = SW if color is None else SW + 4

    def poly(pts):
        d = " ".join(("M" if i == 0 else "L") + f" {a},{b}" for i, (a, b) in enumerate(pts))
        return (f'<path d="{d}" fill="none" stroke="{limb}" stroke-width="{lw}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')

    parts = [poly(p["ll"]), poly(p["rl"]), poly(p["la"]), poly(p["ra"]),
             f'<path d="M 0,{_HIP} L 0,{_NECK}" stroke="{limb}" stroke-width="{lw}" stroke-linecap="round"/>']

    # head
    hy = _NECK - HEAD_R - 6
    parts.append(f'<circle cx="0" cy="{hy}" r="{HEAD_R}" fill="#FFFFFF" stroke="{INK}" stroke-width="{SW}"/>')
    parts.append(f'<circle cx="-20" cy="{hy+2}" r="7.5" fill="{INK}"/>'
                 f'<circle cx="20" cy="{hy+2}" r="7.5" fill="{INK}"/>')
    for (ax, ay, bx, by) in BROWS.get(face, BROWS["neutral"]):
        parts.append(f'<path d="M {ax},{hy+ay} Q {(ax+bx)/2},{hy+min(ay,by)-7} {bx},{hy+by}" fill="none" '
                     f'stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>')
    if glasses:
        parts.append(f'<circle cx="-20" cy="{hy+2}" r="19" fill="none" stroke="{INK}" stroke-width="5"/>'
                     f'<circle cx="20" cy="{hy+2}" r="19" fill="none" stroke="{INK}" stroke-width="5"/>'
                     f'<path d="M -1,{hy+2} L 1,{hy+2}" stroke="{INK}" stroke-width="5"/>')
    if hair:
        parts.append(f'<path d="M -30,{hy-44} L -36,{hy-70} M -6,{hy-52} L -8,{hy-80} '
                     f'M 20,{hy-46} L 26,{hy-72}" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>')

    sx = -scale if flip else scale
    return (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({sx},{scale}) '
            f'rotate({tilt})">{"".join(parts)}</g>')


# --------------------------------------------------------------------------
# props
# --------------------------------------------------------------------------

def _dna(color: str, s: float, ink: str) -> str:
    """Two backbones a half-period apart, with rungs — drawn from sampled points
    so the strands actually cross where the rungs are."""
    N, amp, half = 26, 46, 112
    A = [(amp * math.sin(2 * math.pi * 2 * i / N), -half + i * (2 * half) / N) for i in range(N + 1)]
    B = [(-x, y) for x, y in A]
    def path(pts, col):
        d = " ".join(("M" if i == 0 else "L") + f" {x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{s}" stroke-linecap="round"/>'
    rungs = "".join(f'<path d="M {A[i][0]:.1f},{A[i][1]:.1f} L {B[i][0]:.1f},{B[i][1]:.1f}" '
                    f'stroke="{color}" stroke-width="{s-3}" stroke-linecap="round"/>'
                    for i in range(2, N - 1, 3))
    return rungs + path(A, ink) + path(B, ink)


# Nominal half-height of a prop in local units — used to place labels clear of the art.
_PROP_H = {"dna": 130, "building": 120, "spider": 90, "web": 85, "muscle": 60, "car": 70,
           "radiation": 66, "skull": 80, "heart": 58, "bolt": 88, "weight": 40, "gecko": 55,
           "clock": 62, "syringe": 30, "brain": 68, "suction": 52, "drop": 46,
           "claw": 54, "hand": 62, "brick": 72, "satellite": 66, "glass": 78,
           "wire": 40, "chili": 60, "mouse": 46, "skin": 48}


def _prop_body(name: str, color: str) -> str:
    s, ink = SW, INK
    P = {
        "suction": (
            f'<path d="M -54,-26 C -54,20 -26,34 0,34 C 26,34 54,20 54,-26 Z" fill="{color}" '
            f'stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<rect x="-9" y="-52" width="18" height="30" rx="6" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
        ),
        "drop": (
            f'<path d="M 0,-44 C 22,-12 34,4 34,16 C 34,33 19,44 0,44 C -19,44 -34,33 -34,16 '
            f'C -34,4 -22,-12 0,-44 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "claw": (
            f'<path d="M -34,-40 C -14,-6 -8,22 -10,46" fill="none" stroke="{ink}" stroke-width="{s+3}" stroke-linecap="round"/>'
            f'<path d="M 0,-46 C 8,-10 10,20 6,48" fill="none" stroke="{ink}" stroke-width="{s+3}" stroke-linecap="round"/>'
            f'<path d="M 34,-38 C 30,-4 26,20 22,44" fill="none" stroke="{ink}" stroke-width="{s+3}" stroke-linecap="round"/>'
            f'<path d="M -44,-46 L 44,-46" stroke="{color}" stroke-width="{s+8}" stroke-linecap="round"/>'
        ),
        "hand": (
            f'<path d="M -26,52 L -26,-6 C -26,-16 -10,-16 -10,-6 L -10,-30 C -10,-41 6,-41 6,-30 '
            f'L 6,-34 C 6,-45 22,-45 22,-34 L 22,4 C 22,34 8,52 -4,52 Z" fill="{color}" '
            f'stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "brick": (
            f'<rect x="-58" y="-44" width="116" height="88" rx="5" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -58,-15 L 58,-15 M -58,14 L 58,14 M -20,-44 L -20,-15 M 20,-15 L 20,14 '
            f'M -20,14 L -20,44" stroke="{ink}" stroke-width="{s-3}"/>'
        ),
        "satellite": (
            f'<rect x="-17" y="-22" width="34" height="44" rx="6" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="-70" y="-14" width="46" height="28" rx="4" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="24" y="-14" width="46" height="28" rx="4" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 0,-22 L 0,-44" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "glass": (
            f'<rect x="-46" y="-64" width="92" height="128" rx="5" fill="{color}" stroke="{ink}" '
            f'stroke-width="{s}" opacity="0.45"/>'
            f'<path d="M -30,-46 L -4,-46 M -30,-30 L -14,-30" stroke="{ink}" stroke-width="{s-3}" stroke-linecap="round"/>'
        ),
        "spider": (
            f'<ellipse cx="0" cy="6" rx="30" ry="24" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="0" cy="-26" r="17" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            + "".join(f'<path d="M {sx*24},{-2} Q {sx*62},{-30+i*20} {sx*84},{6+i*26}" fill="none" '
                      f'stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
                      for sx in (-1, 1) for i in range(4))
        ),
        "web": (
            "".join(f'<path d="M 0,0 L {80*math.cos(math.radians(a))},{80*math.sin(math.radians(a))}" '
                    f'stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round"/>'
                    for a in range(0, 360, 45))
            + "".join(f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{ink}" stroke-width="{s-4}"/>'
                      for r in (28, 54, 80))
        ),
        "building": (
            f'<rect x="-52" y="-110" width="104" height="220" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            + "".join(f'<rect x="{-34+cx*34}" y="{-88+ry*44}" width="20" height="26" fill="#FFFFFF" '
                      f'stroke="{ink}" stroke-width="4"/>' for cx in range(3) for ry in range(4))
        ),
        "syringe": (
            f'<rect x="-46" y="-16" width="76" height="32" rx="5" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 30,0 L 78,0" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
            f'<path d="M -46,-26 L -46,26 M -62,0 L -46,0" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "radiation": (
            f'<circle cx="0" cy="0" r="62" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            + "".join(f'<path d="M 0,0 L {56*math.cos(math.radians(a-30))},{56*math.sin(math.radians(a-30))} '
                      f'A 56,56 0 0,1 {56*math.cos(math.radians(a+30))},{56*math.sin(math.radians(a+30))} Z" '
                      f'fill="{ink}"/>' for a in (270, 30, 150))
            + f'<circle cx="0" cy="0" r="15" fill="#FFFFFF" stroke="{ink}" stroke-width="5"/>'
        ),
        "dna": _dna(color, s, ink),
        "muscle": (
            f'<path d="M -84,-14 Q -50,-56 -6,-40 Q 44,-24 84,-44 L 84,40 Q 40,20 -6,36 Q -50,52 -84,22 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            + "".join(f'<path d="M {-60+i*30},-30 Q {-56+i*30},0 {-60+i*30},30" fill="none" stroke="{ink}" '
                      f'stroke-width="4"/>' for i in range(5))
        ),
        "brain": (
            f'<path d="M -6,-52 C -42,-58 -66,-34 -60,-8 C -78,8 -70,38 -44,44 C -36,62 -8,66 -6,48 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 6,-52 C 42,-58 66,-34 60,-8 C 78,8 70,38 44,44 C 36,62 8,66 6,48 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "heart": (
            f'<path d="M 0,52 C -70,4 -60,-46 -28,-46 C -10,-46 0,-30 0,-22 C 0,-30 10,-46 28,-46 '
            f'C 60,-46 70,4 0,52 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "bolt": (
            f'<path d="M 12,-84 L -34,8 L -2,8 L -14,84 L 36,-12 L 2,-12 Z" fill="{color}" stroke="{ink}" '
            f'stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "car": (
            f'<path d="M -84,18 L -66,-20 L 44,-20 L 76,18 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" '
            f'stroke-linejoin="round"/><rect x="-88" y="14" width="176" height="26" rx="10" fill="{color}" '
            f'stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-48" cy="44" r="20" fill="#FFFFFF" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="48" cy="44" r="20" fill="#FFFFFF" stroke="{ink}" stroke-width="{s}"/>'
        ),
        "clock": (
            f'<circle cx="0" cy="0" r="58" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 0,0 L 0,-32 M 0,0 L 28,14" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "weight": (
            f'<rect x="-22" y="-30" width="44" height="60" rx="8" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -60,0 L 60,0" stroke="{ink}" stroke-width="{s+4}" stroke-linecap="round"/>'
            f'<rect x="-78" y="-26" width="26" height="52" rx="7" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="52" y="-26" width="26" height="52" rx="7" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
        ),
        "gecko": (
            f'<ellipse cx="0" cy="0" rx="58" ry="26" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-62" cy="-6" r="20" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 56,0 Q 100,-14 112,18" fill="none" stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
            + "".join(f'<path d="M {sx*26},{sy*20} L {sx*46},{sy*50}" stroke="{ink}" stroke-width="{s-3}" '
                      f'stroke-linecap="round"/>' for sx in (-1, 1) for sy in (-1, 1))
        ),
        # Two parallel cables, only the top one live. The whole labelled-line
        # argument is this picture, so it gets redrawn dozens of times a video.
        "wire": (
            f'<path d="M -96,-26 L 96,-26" stroke="{color}" stroke-width="{s+9}" stroke-linecap="round"/>'
            f'<path d="M -96,26 L 96,26" stroke="#BDB8B0" stroke-width="{s+9}" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{sx*96}" cy="{sy*26}" r="14" fill="{color if sy<0 else "#BDB8B0"}" '
                      f'stroke="{ink}" stroke-width="{s-3}"/>'
                      for sx in (-1, 1) for sy in (-1, 1))
        ),
        "chili": (
            f'<path d="M 6,-46 C 8,-30 2,-22 -6,-18 C -34,-6 -44,26 -26,44 C -6,62 30,50 34,18 '
            f'C 38,-8 26,-30 6,-46 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 6,-46 Q -6,-60 -26,-58" fill="none" stroke="{PAL["green"]}" '
            f'stroke-width="{s+2}" stroke-linecap="round"/>'
        ),
        "mouse": (
            f'<ellipse cx="6" cy="12" rx="54" ry="32" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-46" cy="-4" r="25" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-40" cy="-32" r="16" fill="{color}" stroke="{ink}" stroke-width="{s-2}"/>'
            f'<circle cx="-64" cy="-8" r="5" fill="{ink}"/>'
            f'<path d="M 56,18 Q 100,14 104,48" fill="none" stroke="{ink}" stroke-width="{s-3}" stroke-linecap="round"/>'
        ),
        # Cross-section: epidermis on top, dermis below, one nerve ending rising
        # into the top layer only — which is where the itch neurons terminate.
        "skin": (
            f'<rect x="-96" y="-42" width="192" height="36" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="-96" y="-6" width="192" height="54" fill="#F2DCC6" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -18,48 L -18,-16 M -18,-16 L -36,-34 M -18,-16 L 0,-34" fill="none" '
            f'stroke="{ink}" stroke-width="{s-2}" stroke-linecap="round"/>'
        ),
        "question": f'<text x="0" y="52" text-anchor="middle" font-family="Fredoka" font-size="150" font-weight="600" fill="{color}">?</text>',
        "cross": f'<path d="M -40,-40 L 40,40 M 40,-40 L -40,40" stroke="{color}" stroke-width="{s+7}" stroke-linecap="round"/>',
        "check": f'<path d="M -46,4 L -14,38 L 48,-38" fill="none" stroke="{color}" stroke-width="{s+8}" stroke-linecap="round" stroke-linejoin="round"/>',
        "skull": (
            f'<path d="M -46,-10 C -46,-56 -24,-76 0,-76 C 24,-76 46,-56 46,-10 C 46,16 30,26 30,44 '
            f'L -30,44 C -30,26 -46,16 -46,-10 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<circle cx="-18" cy="-8" r="12" fill="{ink}"/><circle cx="18" cy="-8" r="12" fill="{ink}"/>'
            f'<path d="M -12,44 L -12,26 M 0,44 L 0,26 M 12,44 L 12,26" stroke="{ink}" stroke-width="5"/>'
        ),
    }
    return P.get(name, P["question"])


def prop(name: str, x: float, y: float, color: str = None, scale: float = 1.0,
         delay: float = 0.0, flip: bool = False, strike: bool = False) -> str:
    """`strike` draws a red slash across the prop *after* it lands.

    This exists because a bare ✕ on white says nothing — it negates without
    naming the subject. Striking the actual object says which idea is wrong,
    which is what the reference format does."""
    color = color or _c(0)
    sx = -scale if flip else scale
    g = (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({sx},{scale})">'
         f'{_prop_body(name, color)}</g>')
    if strike:
        # Drawn in canvas space so the stroke weight stays constant at any scale.
        r = _PROP_H.get(name, 80) * scale * 1.15
        g += (f'<path class="draw" style="--d:{delay+0.5}s" pathLength="1" '
              f'd="M {x-r},{y-r} L {x+r},{y+r}" stroke="{PAL["red"]}" stroke-width="17" '
              f'stroke-linecap="round"/>')
    return g


# --------------------------------------------------------------------------
# scene types
# --------------------------------------------------------------------------

def s_stick(spec: dict) -> str:
    """One or more figures on optional ground. The backbone scene."""
    items = spec.get("items", [{}])
    n = len(items)
    gap = spec.get("gap", 520 if n <= 2 else 400)
    gy = spec.get("ground_y", GROUND_Y)
    out = [_bands(spec)]
    for i, it in enumerate(items):
        x = W / 2 + (i - (n - 1) / 2) * gap + it.get("dx", 0)
        out.append(figure(x, gy + it.get("dy", 0), it.get("pose", "stand"), it.get("face", "neutral"),
                          it.get("scale"), delay=i * 0.14, color=it.get("color"),
                          flip=it.get("flip", False), glasses=it.get("glasses", False),
                          hair=it.get("hair", False), tilt=it.get("tilt", 0)))
        if it.get("label"):
            out.append(f'<text class="pop" style="--d:{i*0.14+0.2}s" x="{x}" y="{gy+64}" text-anchor="middle" '
                       f'font-family="Nunito" font-size="42" font-weight="700" fill="{THEME["ink_soft"]}">'
                       f'{esc(it["label"])}</text>')
    return wob("".join(out))


def s_scene(spec: dict) -> str:
    """A figure plus props — the composed illustration."""
    gy = spec.get("ground_y", GROUND_Y)
    out = [_bands(spec)]
    for i, f in enumerate(spec.get("figures", [])):
        out.append(figure(f.get("x", W / 2), gy + f.get("dy", 0), f.get("pose", "stand"),
                          f.get("face", "neutral"), f.get("scale"), delay=f.get("d", i * 0.14),
                          color=f.get("color"), flip=f.get("flip", False),
                          glasses=f.get("glasses", False), hair=f.get("hair", False),
                          tilt=f.get("tilt", 0)))
    for i, p in enumerate(spec.get("props", [])):
        out.append(prop(p["name"], p.get("x", W / 2), p.get("y", CY),
                        PAL.get(p.get("color", ""), p.get("color")), p.get("scale", 1.0),
                        delay=p.get("d", 0.3 + i * 0.12), flip=p.get("flip", False),
                        strike=p.get("strike", False)))
    for t in spec.get("text", []):
        out.append(f'<text class="pop" style="--d:{t.get("d",0.5)}s" x="{t.get("x",W/2)}" y="{t.get("y",240)}" '
                   f'text-anchor="middle" font-family="Fredoka" font-size="{t.get("size",84)}" '
                   f'font-weight="600" fill="{INK}">{esc(t["text"])}</text>')
    return wob("".join(out))


def s_prop(spec: dict) -> str:
    """One or a row of props, no figure."""
    items = spec.get("items", [])
    if isinstance(items, str):
        items = [items]
    n = max(1, len(items))
    gap = spec.get("gap", 560 if n <= 3 else 400)
    sc = spec.get("scale", 4.0 if n == 1 else (2.6 if n <= 3 else 1.9))
    y = spec.get("y", CY)
    out = [_bands(spec)]
    for i, it in enumerate(items):
        name = it if isinstance(it, str) else it["name"]
        col = _c(i) if isinstance(it, str) else PAL.get(it.get("color", ""), it.get("color", _c(i)))
        x = W / 2 + (i - (n - 1) / 2) * gap
        out.append(prop(name, x, y, col, sc, delay=i * 0.14,
                        strike=(not isinstance(it, str)) and it.get("strike", False)))
        if not isinstance(it, str) and it.get("label"):
            # Sit the label below this prop's own height, not a fixed guess.
            ly = y + _PROP_H.get(name, 80) * sc + 62
            out.append(f'<text class="pop" style="--d:{i*0.14+0.2}s" x="{x}" y="{ly}" '
                       f'text-anchor="middle" font-family="Nunito" font-size="44" font-weight="700" '
                       f'fill="{THEME["ink_soft"]}">{esc(it["label"])}</text>')
    return wob("".join(out))


def s_title(spec: dict) -> str:
    lines = esc(spec["text"]).upper().split("|")
    size = spec.get("size", THEME["title"]["size"])
    n = len(lines)
    out = []
    for i, ln in enumerate(lines):
        y = CY + (i - (n - 1) / 2) * size * 1.04
        out.append(f'<text class="pop" style="--d:{i*0.09}s" x="{W/2}" y="{y}" text-anchor="middle" '
                   f'dominant-baseline="middle" font-family="Fredoka" font-size="{size}" font-weight="600" '
                   f'fill="{INK}">{ln.strip()}</text>')
    if spec.get("underline", True):
        y = CY + ((n - 1) / 2) * size * 1.04 + size * 0.56
        half = min(780, max(220, max(len(l.strip()) for l in lines) * size * 0.27))
        out.append(f'<path class="draw" style="--d:{n*0.09+0.15}s" pathLength="1" d="M {W/2-half},{y} '
                   f'Q {W/2},{y+24} {W/2+half},{y}" fill="none" stroke="{PAL["red"]}" stroke-width="13" '
                   f'stroke-linecap="round"/>')
    return wob("".join(out))


def s_bignum(spec: dict) -> str:
    b = THEME["bignum"]
    out = [f'<text class="pop" x="{W/2}" y="{CY-10}" text-anchor="middle" dominant-baseline="middle" '
           f'font-family="Fredoka" font-size="{spec.get("size", b["size"])}" font-weight="600" '
           f'fill="{INK}">{esc(str(spec["value"]))}</text>']
    if spec.get("label"):
        out.append(f'<text class="pop" style="--d:0.25s" x="{W/2}" y="{CY+165}" text-anchor="middle" '
                   f'font-family="Nunito" font-size="56" font-weight="700" fill="{THEME["ink_soft"]}">'
                   f'{esc(spec["label"])}</text>')
    return wob("".join(out))


def s_compare(spec: dict) -> str:
    lx, rx = W / 2 - 460, W / 2 + 460
    out = [_bands(spec)]
    for side, x, dl in ((spec["left"], lx, 0.0), (spec["right"], rx, 0.28)):
        k = side.get("kind", "prop")
        if k == "figure":
            out.append(figure(x, spec.get("ground_y", GROUND_Y) + side.get("dy", 0),
                              side.get("pose", "stand"), side.get("face", "neutral"),
                              side.get("scale", 0.95), delay=dl, color=side.get("color"),
                              flip=side.get("flip", False)))
        elif k == "text":
            out.append(f'<text class="pop" style="--d:{dl}s" x="{x}" y="{CY}" text-anchor="middle" '
                       f'dominant-baseline="middle" font-family="Fredoka" font-size="{side.get("size",120)}" '
                       f'font-weight="600" fill="{INK}">{esc(side["text"])}</text>')
        else:
            out.append(prop(side.get("name", "question"), x, CY,
                            PAL.get(side.get("color", ""), side.get("color")),
                            side.get("scale", 3.0), delay=dl))
    out.append(f'<text class="pop" style="--d:0.16s" x="{W/2}" y="{CY}" text-anchor="middle" '
               f'dominant-baseline="middle" font-family="Fredoka" font-size="120" font-weight="600" '
               f'fill="{INK}">{esc(spec.get("op","="))}</text>')
    return wob("".join(out))


def s_bars(spec: dict) -> str:
    vals = spec["values"]
    n = len(vals)
    bw = spec.get("bar_w", 160)
    gap = bw + 80
    base, maxh = CY + 300, 520
    out = []
    for i, v in enumerate(vals):
        x = W / 2 + (i - (n - 1) / 2) * gap - bw / 2
        h = max(0.05, v) * maxh
        col = PAL.get((spec.get("colors") or [None] * n)[i] or "", (spec.get("colors") or [None] * n)[i]) or _c(i)
        out.append(f'<rect class="grow" style="--d:{i*0.12}s" x="{x}" y="{base-h}" width="{bw}" height="{h}" '
                   f'fill="{col}" stroke="{INK}" stroke-width="{SW}"/>')
        if spec.get("labels"):
            out.append(f'<text class="pop" style="--d:{i*0.12+0.3}s" x="{x+bw/2}" y="{base+62}" '
                       f'text-anchor="middle" font-family="Nunito" font-size="40" font-weight="700" '
                       f'fill="{THEME["ink_soft"]}">{esc(spec["labels"][i])}</text>')
    out.append(f'<path d="M {W/2-(n*gap)/2-40},{base} L {W/2+(n*gap)/2+40},{base}" stroke="{INK}" '
               f'stroke-width="{SW}" stroke-linecap="round"/>')
    return wob("".join(out))


def s_line(spec: dict) -> str:
    pts = spec["points"]
    x0, y0, w, h = 420, CY + 300, 1080, 540
    color = PAL.get(spec.get("color", ""), spec.get("color")) or PAL["red"]
    d = " ".join(("M" if i == 0 else "L") + f" {x0+px*w},{y0-py*h}" for i, (px, py) in enumerate(pts))
    out = [f'<path d="M {x0},{y0-h-20} L {x0},{y0} L {x0+w+30},{y0}" fill="none" stroke="{INK}" '
           f'stroke-width="{THEME["stroke_thin"]}" stroke-linecap="round"/>',
           f'<path class="draw" pathLength="1" d="{d}" fill="none" stroke="{color}" stroke-width="15" '
           f'stroke-linecap="round" stroke-linejoin="round"/>']
    for m in spec.get("markers", []):
        mx, my = x0 + m["x"] * w, y0 - m["y"] * h
        out.append(f'<circle class="pop" style="--d:{m.get("d",0.9)}s" cx="{mx}" cy="{my}" r="16" '
                   f'fill="{PAL["red"]}" stroke="{INK}" stroke-width="{SW-3}"/>')
        if m.get("label"):
            out.append(f'<text class="pop" style="--d:{m.get("d",0.9)+0.1}s" x="{mx}" y="{my-48}" '
                       f'text-anchor="middle" font-family="Fredoka" font-size="48" font-weight="600" '
                       f'fill="{INK}">{esc(m["label"])}</text>')
    return wob("".join(out))


RENDERERS = {
    "stick": s_stick, "scene": s_scene, "prop": s_prop, "title": s_title,
    "bignum": s_bignum, "compare": s_compare, "bars": s_bars, "line": s_line,
}


def render_scene(spec: dict) -> str:
    fn = RENDERERS.get(spec.get("type"))
    if fn is None:
        raise ValueError(f"unknown stick scene {spec.get('type')!r}; known: {sorted(RENDERERS)}")
    return defs() + fn(spec)
