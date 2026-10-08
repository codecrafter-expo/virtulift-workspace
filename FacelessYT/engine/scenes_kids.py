"""
Toddler scene pack — counting, shapes, colours, animals, letters.

Same contract as scenes.py: every renderer is a pure function taking a spec dict
and returning SVG markup, animated with class="pop"/"draw"/"grow" plus a
style="--d:<delay>s" stagger. Registered into scenes.RENDERERS on import.

Why these five types: the explainer pack (bars, line, timeline, compare) is
built to carry an argument. Toddler content has no argument — it names one
thing at a time and repeats it. So the scenes here do exactly one thing each,
arrive slowly, and never put two competing subjects on screen.

All artwork is original geometry. Nothing here derives from an existing
character, brand, or show — which is the whole point, since the channel this
feeds is a 24/7 broadcast where a trade-dress complaint would be expensive.
"""
from __future__ import annotations

import math

from scenes import CY, INK, PAL, SW, W, THEME, _c, esc

# Toddler subjects sit slightly BELOW the explainer centre. The Bloom caption
# is oversized and baselines at y=968, so anchoring at 490 balances the subject
# against it instead of stranding it in the top third.
KCY = CY + 20


# --------------------------------------------------------------------------
# geometry primitives
# --------------------------------------------------------------------------

def _star_path(ro: float = 62, ri: float = 26) -> str:
    pts = []
    for i in range(10):
        r = ro if i % 2 == 0 else ri
        a = math.radians(-90 + i * 36)
        pts.append(f"{r*math.cos(a):.1f},{r*math.sin(a):.1f}")
    return "M " + " L ".join(pts) + " Z"


_HEART = ("M 0,46 C -50,12 -62,-16 -45,-36 C -30,-51 -9,-45 0,-28 "
          "C 9,-45 30,-51 45,-36 C 62,-16 50,12 0,46 Z")

SHAPES = {
    "circle":    lambda c: f'<circle cx="0" cy="0" r="62" fill="{c}" stroke="{INK}" stroke-width="{SW}"/>',
    "square":    lambda c: f'<rect x="-56" y="-56" width="112" height="112" rx="10" fill="{c}" stroke="{INK}" stroke-width="{SW}"/>',
    "rectangle": lambda c: f'<rect x="-74" y="-46" width="148" height="92" rx="10" fill="{c}" stroke="{INK}" stroke-width="{SW}"/>',
    "triangle":  lambda c: f'<path d="M 0,-64 L 66,52 L -66,52 Z" fill="{c}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>',
    "star":      lambda c: f'<path d="{_star_path()}" fill="{c}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>',
    "heart":     lambda c: f'<path d="{_HEART}" fill="{c}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>',
    "oval":      lambda c: f'<ellipse cx="0" cy="0" rx="74" ry="50" fill="{c}" stroke="{INK}" stroke-width="{SW}"/>',
    "diamond":   lambda c: f'<path d="M 0,-66 L 60,0 L 0,66 L -60,0 Z" fill="{c}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>',
}


# --------------------------------------------------------------------------
# animals — original flat-vector, head-forward designs
# --------------------------------------------------------------------------

def _animal_body(name: str, color: str) -> str:
    s, ink = SW, INK
    eye = f'<circle cx="-20" cy="-6" r="7" fill="{ink}"/><circle cx="20" cy="-6" r="7" fill="{ink}"/>'
    A = {
        "cat": (
            f'<path d="M -46,-30 L -38,-70 L -8,-46 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 46,-30 L 38,-70 L 8,-46 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="52" fill="{color}" stroke="{ink}" stroke-width="{s}"/>{eye}'
            f'<path d="M -6,14 L 6,14 L 0,22 Z" fill="{ink}"/>'
            f'<path d="M -30,20 L -56,14 M -30,28 L -54,32 M 30,20 L 56,14 M 30,28 L 54,32" '
            f'stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round"/>'
        ),
        "dog": (
            f'<ellipse cx="-52" cy="-2" rx="20" ry="40" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<ellipse cx="52" cy="-2" rx="20" ry="40" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="0" cy="0" r="50" fill="{color}" stroke="{ink}" stroke-width="{s}"/>{eye}'
            f'<ellipse cx="0" cy="24" rx="24" ry="18" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<ellipse cx="0" cy="16" rx="10" ry="7" fill="{ink}"/>'
        ),
        "rabbit": (
            f'<ellipse cx="-24" cy="-62" rx="16" ry="44" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<ellipse cx="24" cy="-62" rx="16" ry="44" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="0" cy="0" r="48" fill="{color}" stroke="{ink}" stroke-width="{s}"/>{eye}'
            f'<path d="M -7,14 L 7,14 L 0,22 Z" fill="{ink}"/>'
        ),
        "bear": (
            f'<circle cx="-42" cy="-40" r="20" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="42" cy="-40" r="20" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="0" cy="0" r="52" fill="{color}" stroke="{ink}" stroke-width="{s}"/>{eye}'
            f'<ellipse cx="0" cy="22" rx="22" ry="16" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<ellipse cx="0" cy="15" rx="9" ry="6" fill="{ink}"/>'
        ),
        "duck": (
            f'<ellipse cx="6" cy="30" rx="56" ry="38" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-24" cy="-24" r="32" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -56,-20 L -84,-12 L -56,-4 Z" fill="#F2A03D" stroke="{ink}" stroke-width="{s-3}" stroke-linejoin="round"/>'
            f'<circle cx="-30" cy="-30" r="6" fill="{ink}"/>'
        ),
        "bird": (
            f'<ellipse cx="0" cy="4" rx="46" ry="42" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 40,-30 L 78,-16 L 44,4 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -40,-16 L -70,-8 L -40,2 Z" fill="#F2A03D" stroke="{ink}" stroke-width="{s-3}" stroke-linejoin="round"/>'
            f'<circle cx="-16" cy="-14" r="6" fill="{ink}"/>'
            f'<path d="M 6,6 C 20,-8 34,-4 34,10 C 34,22 18,26 6,18 Z" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-4}"/>'
        ),
        "fish": (
            f'<ellipse cx="-6" cy="0" rx="52" ry="36" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 44,0 L 82,-28 L 82,28 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<circle cx="-26" cy="-8" r="7" fill="{ink}"/>'
            f'<path d="M -4,-34 L 6,-52 L 20,-30" fill="{color}" stroke="{ink}" stroke-width="{s-3}" stroke-linejoin="round"/>'
        ),
        "frog": (
            f'<circle cx="-28" cy="-40" r="24" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="28" cy="-40" r="24" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-28" cy="-42" r="9" fill="{ink}"/><circle cx="28" cy="-42" r="9" fill="{ink}"/>'
            f'<path d="M -60,-6 C -60,-34 60,-34 60,-6 C 60,30 34,48 0,48 C -34,48 -60,30 -60,-6 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -26,16 Q 0,36 26,16" fill="none" stroke="{ink}" stroke-width="{s-3}" stroke-linecap="round"/>'
        ),
        "bee": (
            f'<ellipse cx="-30" cy="-30" rx="26" ry="16" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-4}" transform="rotate(-24 -30 -30)"/>'
            f'<ellipse cx="30" cy="-30" rx="26" ry="16" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-4}" transform="rotate(24 30 -30)"/>'
            f'<ellipse cx="0" cy="8" rx="46" ry="36" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -10,-26 L -10,42 M 16,-22 L 16,38" stroke="{ink}" stroke-width="{s+3}" stroke-linecap="round"/>'
            f'<circle cx="-28" cy="-2" r="6" fill="{ink}"/>'
        ),
        "cow": (
            f'<ellipse cx="-50" cy="-24" rx="18" ry="13" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<ellipse cx="50" cy="-24" rx="18" ry="13" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            # Bone, not cream — cream horns vanish against the cream background
            # and read as detached outlines.
            f'<path d="M -30,-40 L -52,-74 L -14,-58 Z" fill="#E3D6BE" stroke="{ink}" stroke-width="{s-3}" stroke-linejoin="round"/>'
            f'<path d="M 30,-40 L 52,-74 L 14,-58 Z" fill="#E3D6BE" stroke="{ink}" stroke-width="{s-3}" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="0" rx="48" ry="46" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-18" cy="-14" r="7" fill="{ink}"/><circle cx="18" cy="-14" r="7" fill="{ink}"/>'
            f'<ellipse cx="0" cy="26" rx="28" ry="19" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<circle cx="-10" cy="24" r="5" fill="{ink}"/><circle cx="10" cy="24" r="5" fill="{ink}"/>'
        ),
        "sheep": (
            f'<circle cx="-34" cy="-16" r="26" fill="#FFFDF6" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="0" cy="-32" r="28" fill="#FFFDF6" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="34" cy="-16" r="26" fill="#FFFDF6" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-18" cy="14" r="26" fill="#FFFDF6" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="18" cy="14" r="26" fill="#FFFDF6" stroke="{ink}" stroke-width="{s}"/>'
            f'<ellipse cx="0" cy="10" rx="30" ry="32" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-11" cy="2" r="6" fill="{ink}"/><circle cx="11" cy="2" r="6" fill="{ink}"/>'
            f'<ellipse cx="0" cy="24" rx="9" ry="6" fill="{ink}"/>'
        ),
        "elephant": (
            f'<ellipse cx="-54" cy="-6" rx="30" ry="38" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<ellipse cx="54" cy="-6" rx="30" ry="38" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<ellipse cx="0" cy="0" rx="44" ry="46" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-17" cy="-12" r="7" fill="{ink}"/><circle cx="17" cy="-12" r="7" fill="{ink}"/>'
            f'<path d="M 0,26 C 0,52 26,56 30,40" fill="none" stroke="{color}" stroke-width="24" stroke-linecap="round"/>'
            f'<path d="M 0,26 C 0,52 26,56 30,40" fill="none" stroke="{ink}" stroke-width="{s}" stroke-linecap="round" opacity="0.28"/>'
        ),
        "turtle": (
            f'<ellipse cx="-52" cy="26" rx="16" ry="11" fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<ellipse cx="52" cy="26" rx="16" ry="11" fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<circle cx="-56" cy="-8" r="20" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-62" cy="-12" r="6" fill="{ink}"/>'
            f'<path d="M -44,20 C -44,-24 44,-24 44,20 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,-14 L 0,20 M -24,-2 L -18,20 M 24,-2 L 18,20" stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round"/>'
        ),
    }
    return A.get(name, A["cat"])


ANIMALS = ["cat", "dog", "rabbit", "bear", "duck", "bird", "fish",
           "frog", "bee", "cow", "sheep", "elephant", "turtle"]


def animal(name: str, x: float, y: float, color: str, scale: float = 1.0,
           delay: float = 0.0) -> str:
    return (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({scale})">'
            f'{_animal_body(name, color)}</g>')


# --------------------------------------------------------------------------
# everyday objects — the alphabet needs a concrete noun per letter, and the
# explainer icon set (brain, chip, clipboard…) has none a toddler would name.
# --------------------------------------------------------------------------

def _object_body(name: str, color: str) -> str:
    s, ink = SW, INK
    O = {
        "apple": (
            f'<path d="M 0,-28 C -18,-46 -52,-34 -52,-2 C -52,30 -28,52 0,42 C 28,52 52,30 52,-2 '
            f'C 52,-34 18,-46 0,-28 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,-30 L 0,-52" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
            f'<path d="M 2,-44 C 20,-58 38,-50 32,-36 C 24,-26 8,-32 2,-44 Z" fill="#6FC46B" stroke="{ink}" stroke-width="{s-4}"/>'
        ),
        "ball": (
            f'<circle cx="0" cy="0" r="50" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -50,0 C -20,-22 20,-22 50,0 M -50,0 C -20,22 20,22 50,0 M 0,-50 L 0,50" '
            f'fill="none" stroke="{ink}" stroke-width="{s-4}"/>'
        ),
        "cup": (
            f'<path d="M -38,-34 L 38,-34 L 30,42 L -30,42 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 38,-18 C 66,-18 66,18 36,18" fill="none" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
        ),
        "egg": f'<path d="M 0,-52 C 30,-52 44,-16 44,8 C 44,34 24,52 0,52 C -24,52 -44,34 -44,8 C -44,-16 -30,-52 0,-52 Z" fill="{color}" stroke="{ink}" stroke-width="{s}"/>',
        "flower": (
            "".join(f'<ellipse cx="{40*math.cos(math.radians(-90+i*72)):.1f}" '
                    f'cy="{40*math.sin(math.radians(-90+i*72)):.1f}" rx="24" ry="24" '
                    f'fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>' for i in range(5))
            + f'<circle cx="0" cy="0" r="20" fill="#F5C445" stroke="{ink}" stroke-width="{s-3}"/>'
        ),
        "house": (
            f'<rect x="-40" y="-6" width="80" height="56" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -54,-6 L 0,-52 L 54,-6 Z" fill="#F2795E" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<rect x="-12" y="18" width="24" height="32" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-4}"/>'
        ),
        "icecream": (
            f'<path d="M -30,-2 L 30,-2 L 0,54 Z" fill="#D9A25C" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<circle cx="-14" cy="-18" r="22" fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<circle cx="14" cy="-18" r="22" fill="#F5A38C" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<circle cx="0" cy="-38" r="21" fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>'
        ),
        "jar": (
            f'<rect x="-34" y="-24" width="68" height="72" rx="14" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="-40" y="-44" width="80" height="24" rx="9" fill="#D9A25C" stroke="{ink}" stroke-width="{s-3}"/>'
        ),
        "kite": (
            f'<path d="M 0,-52 L 38,0 L 0,50 L -38,0 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,-52 L 0,50 M -38,0 L 38,0" stroke="{ink}" stroke-width="{s-4}"/>'
            f'<path d="M 0,50 C 12,62 -12,72 0,84" fill="none" stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round"/>'
        ),
        "leaf": (
            f'<path d="M 0,50 C -44,20 -44,-34 0,-52 C 44,-34 44,20 0,50 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,50 L 0,-40" stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round"/>'
        ),
        "moon": f'<path d="M 20,-50 C -14,-50 -40,-24 -40,4 C -40,32 -14,54 20,54 C 6,40 -2,22 -2,2 C -2,-20 6,-38 20,-50 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>',
        "nest": (
            f'<ellipse cx="-16" cy="0" rx="17" ry="21" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-4}"/>'
            f'<ellipse cx="16" cy="0" rx="17" ry="21" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-4}"/>'
            f'<path d="M -52,6 C -52,44 52,44 52,6 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
        ),
        "orange": (
            f'<circle cx="0" cy="2" r="48" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M 0,-46 L 0,50 M -46,2 L 46,2 M -34,-32 L 34,36 M 34,-32 L -34,36" stroke="{ink}" stroke-width="{s-5}" opacity="0.5"/>'
        ),
        "pear": (
            f'<path d="M 0,-34 C 20,-34 26,-14 22,2 C 40,16 42,50 0,50 C -42,50 -40,16 -22,2 C -26,-14 -20,-34 0,-34 Z" '
            f'fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,-34 L 2,-54" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
        ),
        "rainbow": (
            f'<path d="M -60,34 A 60,60 0 0 1 60,34" fill="none" stroke="#F2795E" stroke-width="17"/>'
            f'<path d="M -43,34 A 43,43 0 0 1 43,34" fill="none" stroke="#F5C445" stroke-width="17"/>'
            f'<path d="M -26,34 A 26,26 0 0 1 26,34" fill="none" stroke="#5BAEDC" stroke-width="17"/>'
        ),
        "sun": (
            f'<circle cx="0" cy="0" r="34" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            + "".join(f'<path d="M {48*math.cos(math.radians(i*45)):.1f},{48*math.sin(math.radians(i*45)):.1f} '
                      f'L {66*math.cos(math.radians(i*45)):.1f},{66*math.sin(math.radians(i*45)):.1f}" '
                      f'stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>' for i in range(8))
        ),
        "tree": (
            f'<rect x="-11" y="10" width="22" height="44" fill="#A8763E" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<circle cx="0" cy="-18" r="42" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-26" cy="6" r="26" fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>'
            f'<circle cx="26" cy="6" r="26" fill="{color}" stroke="{ink}" stroke-width="{s-3}"/>'
        ),
        "umbrella": (
            f'<path d="M -56,4 C -56,-38 56,-38 56,4 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,4 L 0,44 C 0,58 -22,58 -22,44" fill="none" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
        ),
        "van": (
            f'<path d="M -58,10 L -58,-16 L 6,-16 L 22,10 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<rect x="-58" y="10" width="106" height="18" rx="6" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-34" cy="32" r="15" fill="#3A3330"/><circle cx="26" cy="32" r="15" fill="#3A3330"/>'
        ),
        "watermelon": (
            f'<path d="M -58,-16 A 58,58 0 0 0 58,-16 Z" fill="#F2795E" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -58,-16 L 58,-16" stroke="#6FC46B" stroke-width="14" stroke-linecap="round"/>'
            f'<circle cx="-22" cy="6" r="6" fill="{ink}"/><circle cx="12" cy="10" r="6" fill="{ink}"/>'
            f'<circle cx="-2" cy="26" r="6" fill="{ink}"/>'
        ),
        "yarn": (
            f'<circle cx="0" cy="0" r="46" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<path d="M -40,-20 C -8,-44 26,-36 42,-8 M -44,6 C -12,-20 22,-14 44,14 M -32,30 C -6,4 26,10 38,32" '
            f'fill="none" stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round"/>'
        ),
        "zigzag": f'<path d="M -62,26 L -30,-26 L 0,26 L 30,-26 L 62,26" fill="none" stroke="{color}" stroke-width="{s+9}" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    return O.get(name, O["ball"])


OBJECTS = ["apple", "ball", "cup", "egg", "flower", "house", "icecream", "jar",
           "kite", "leaf", "moon", "nest", "orange", "pear", "rainbow", "sun",
           "tree", "umbrella", "van", "watermelon", "yarn", "zigzag"]


# --------------------------------------------------------------------------
# countable item dispatch — count scenes can use any vocabulary
# --------------------------------------------------------------------------

def _item_markup(item: str, color: str) -> str:
    if item in SHAPES:
        return SHAPES[item](color)
    if item in ANIMALS:
        return _animal_body(item, color)
    if item in OBJECTS:
        return _object_body(item, color)
    from scenes import _icon_body
    return _icon_body(item, color)


# --------------------------------------------------------------------------
# scene types
# --------------------------------------------------------------------------

def s_count(spec: dict) -> str:
    """N identical objects arriving one at a time under a big numeral.

    The stagger is the pedagogy: each object lands on its own count, so a child
    watching sees one-to-one correspondence rather than a finished pile.
    """
    n = int(spec.get("n", 3))
    item = spec.get("item", "circle")
    color = spec.get("color", _c(spec.get("ci", 0)))
    # `step` should match the narrator's pace on "One. Two. Three." and `start`
    # should skip whatever lead-in comes before the counting begins. Get these
    # wrong and the objects finish landing while the voice is still on "two",
    # which defeats the entire point of a counting scene.
    step = float(spec.get("step", 0.78))          # seconds between arrivals
    start = float(spec.get("start", 0.35))        # when the first object lands
    show_num = spec.get("show_number", True)

    # Two rows past six objects, else a single row reads as a smear at 1080p.
    cols = n if n <= 6 else math.ceil(n / 2)
    rows = math.ceil(n / cols)
    pitch = min(240.0, (W - 320) / max(cols, 1))
    scale = min(1.0, pitch / 190.0) * float(spec.get("scale", 1.0))

    top = KCY + (60 if show_num else -40)
    y0 = top - (rows - 1) * pitch * 0.62 / 2
    x0 = W / 2 - (cols - 1) * pitch / 2

    out = []
    if show_num:
        # 260, not the theme's 340: at 340 the glyph's ascender clips the top
        # of the 1080 frame once the numeral sits above a row of objects.
        out.append(f'<text class="pop" style="--d:0s" x="{W/2}" y="{KCY-170}" text-anchor="middle" '
                   f'font-family="{THEME["fonts"]["display"]}" font-size="260" '
                   f'font-weight="{THEME["bignum"]["weight"]}" fill="{INK}">{n}</text>')

    for i in range(n):
        cx = x0 + (i % cols) * pitch
        cy = y0 + (i // cols) * pitch * 0.62
        # Each item gets its own delay — this is the count.
        out.append(f'<g class="pop" style="--d:{start + i*step:.2f}s" '
                   f'transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">'
                   f'{_item_markup(item, color)}</g>')

    if spec.get("label"):
        # Lands just after the FINAL object, not a full step past it — the label
        # names what was counted, so trailing it by a whole beat only stretches
        # the animation past the narration for no gain.
        out.append(f'<text class="pop" style="--d:{start + (n-1)*step + 0.40:.2f}s" x="{W/2}" '
                   f'y="{y0 + rows*pitch*0.62 + 60}" text-anchor="middle" '
                   f'font-family="{THEME["fonts"]["display"]}" font-size="{THEME["label"]["size"]}" '
                   f'font-weight="600" fill="{INK}">{esc(spec["label"])}</text>')
    return "".join(out)


def s_shape(spec: dict) -> str:
    """One named geometric shape, large and centred."""
    name = spec.get("shape", "circle")
    color = spec.get("color", _c(spec.get("ci", 0)))
    scale = float(spec.get("scale", 2.1))
    out = [f'<g class="pop" style="--d:0.1s" transform="translate({W/2},{KCY-40}) scale({scale})">'
           f'{SHAPES.get(name, SHAPES["circle"])(color)}</g>']
    if spec.get("label", True):
        txt = spec["label"] if isinstance(spec.get("label"), str) else name
        out.append(f'<text class="pop" style="--d:0.75s" x="{W/2}" y="{KCY+250}" text-anchor="middle" '
                   f'font-family="{THEME["fonts"]["display"]}" font-size="120" font-weight="600" '
                   f'fill="{INK}">{esc(txt).upper()}</text>')
    return "".join(out)


def s_colorcard(spec: dict) -> str:
    """A large colour field plus its name — the whole scene is the colour.

    Deliberately a rounded slab rather than an object: naming a colour works
    better when nothing else on screen competes to be named.
    """
    color = spec.get("color", PAL["berry"])
    name = spec.get("name", "colour")
    out = [f'<rect class="pop" style="--d:0.1s" x="{W/2-330}" y="{KCY-260}" width="660" height="420" '
           f'rx="56" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>']
    if spec.get("dots", 3):
        for i in range(int(spec.get("dots", 3))):
            cx = W / 2 - (int(spec.get("dots", 3)) - 1) * 90 / 2 + i * 90
            out.append(f'<circle class="pop" style="--d:{0.8+i*0.28:.2f}s" cx="{cx}" cy="{KCY+232}" '
                       f'r="30" fill="{color}" stroke="{INK}" stroke-width="{SW-3}"/>')
    out.append(f'<text class="pop" style="--d:0.55s" x="{W/2}" y="{KCY-10}" text-anchor="middle" '
               f'font-family="{THEME["fonts"]["display"]}" font-size="130" font-weight="600" '
               f'fill="#FFFDF6" stroke="{INK}" stroke-width="3" paint-order="stroke">'
               f'{esc(name).upper()}</text>')
    return "".join(out)


def s_animal(spec: dict) -> str:
    """One animal, named. Optional sound line for the call-and-response beat."""
    name = spec.get("animal", "cat")
    color = spec.get("color", _c(spec.get("ci", 0)))
    scale = float(spec.get("scale", 2.9))
    out = [animal(name, W / 2, KCY - 70, color, scale=scale, delay=0.1)]
    label = spec.get("label", name)
    if label:
        out.append(f'<text class="pop" style="--d:0.7s" x="{W/2}" y="{KCY+250}" text-anchor="middle" '
                   f'font-family="{THEME["fonts"]["display"]}" font-size="120" font-weight="600" '
                   f'fill="{INK}">{esc(str(label)).upper()}</text>')
    if spec.get("sound"):
        out.append(f'<text class="pop" style="--d:1.15s" x="{W/2}" y="{KCY+350}" text-anchor="middle" '
                   f'font-family="{THEME["fonts"]["display"]}" font-size="76" font-weight="600" '
                   f'fill="{color}">{esc(spec["sound"])}</text>')
    return "".join(out)


def s_letter(spec: dict) -> str:
    """A letter beside the thing it starts — upper and lower case both shown,
    because the pairing is the part that is actually hard to learn."""
    ch = str(spec.get("letter", "A"))[0].upper()
    color = spec.get("color", _c(spec.get("ci", 0)))
    item = spec.get("item")
    word = spec.get("word")

    out = [f'<text class="pop" style="--d:0.1s" x="{W/2 - (250 if item else 0)}" y="{KCY+110}" '
           f'text-anchor="middle" font-family="{THEME["fonts"]["display"]}" font-size="400" '
           f'font-weight="600" fill="{color}" stroke="{INK}" stroke-width="{SW}" '
           f'paint-order="stroke">{ch}</text>']
    out.append(f'<text class="pop" style="--d:0.5s" x="{W/2 - (250 if item else 0)}" y="{KCY+250}" '
               f'text-anchor="middle" font-family="{THEME["fonts"]["display"]}" font-size="130" '
               f'font-weight="600" fill="{INK}">{ch.lower()}</text>')
    if item:
        out.append(f'<g class="pop" style="--d:0.95s" transform="translate({W/2+250},{KCY-10}) scale(2.0)">'
                   f'{_item_markup(item, color)}</g>')
    if word:
        out.append(f'<text class="pop" style="--d:1.3s" x="{W/2+250}" y="{KCY+250}" text-anchor="middle" '
                   f'font-family="{THEME["fonts"]["display"]}" font-size="92" font-weight="600" '
                   f'fill="{INK}">{esc(word).upper()}</text>')
    return "".join(out)


KIDS_RENDERERS = {
    "count": s_count,
    "shape": s_shape,
    "colorcard": s_colorcard,
    "animal": s_animal,
    "letter": s_letter,
}
