"""
Story scene pack — a recurring cast, scenery, and continuous motion.

What separates the shows toddlers actually watch from flashcards is not art
budget, it's three structural things: characters who come back, a world they
stand in, and a screen where something is always moving. This pack adds all
three to the engine while keeping every design rule from scenes.py.

Motion contract (render.py depends on this):
  * Finite intro animations: pop / grow / draw / walkin, delays via --d.
  * Infinite loop animations: bounce / sway / breathe / floaty / twinkle /
    drift — every duration must divide LOOP_T (2.0 s), because assembly tiles
    a single 2-second cycle for the rest of the beat. A 3-second animation
    here would visibly jump at every loop seam.
  * Phase offsets on loop elements use inline `animation-delay:-0.Ns`, NOT
    --d — the burst estimator sums --d values and a negative one would
    shorten every intro.

All characters and props are original geometry: the cast are the engine's own
blob mascots with accessories, not anyone's trade dress.
"""
from __future__ import annotations

import math

from scenes import FACES, INK, PAL, SW, THEME, W, H, _BLOB, esc
from scenes_kids import _item_markup

# The cast and scenery are colour-bound to the Bloom palette. Under any other
# theme (Driftwood explainer, stickman) this raises ImportError so scenes.py's
# optional-import guard skips the pack instead of dying on a KeyError deep in
# CAST at import time — which is exactly what took down the stickman build.
_REQUIRED = {"berry", "sunny", "leaf", "ocean", "plum", "peach"}
if not _REQUIRED <= set(PAL):
    raise ImportError(f"story pack needs the Bloom palette (missing {_REQUIRED - set(PAL)})")

DISPLAY = THEME["fonts"]["display"]

GROUND_Y = 660          # skyline; hills fill below
CHAR_Y = 700            # a standing character's translate-y
CAP_SAFE = 880          # nothing load-bearing below this (caption zone)

# --------------------------------------------------------------------------
# the cast — five Bloomies
# --------------------------------------------------------------------------

def _acc_cap(c: str) -> str:
    return (f'<path d="M -62,-138 A 62,52 0 0 1 62,-138 L 62,-126 L -62,-126 Z" '
            f'fill="{PAL["ocean"]}" stroke="{INK}" stroke-width="{SW-2}" stroke-linejoin="round"/>'
            f'<rect x="30" y="-138" width="72" height="16" rx="8" fill="{PAL["ocean"]}" '
            f'stroke="{INK}" stroke-width="{SW-3}"/>')

def _acc_bow(c: str) -> str:
    return (f'<g transform="translate(-84,-132) rotate(-18)">'
            f'<path d="M 0,0 L -44,-26 L -44,26 Z" fill="{PAL["sunny"]}" stroke="{INK}" stroke-width="{SW-3}" stroke-linejoin="round"/>'
            f'<path d="M 0,0 L 44,-26 L 44,26 Z" fill="{PAL["sunny"]}" stroke="{INK}" stroke-width="{SW-3}" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="12" fill="{PAL["berry"]}" stroke="{INK}" stroke-width="{SW-4}"/></g>')

def _acc_glasses(c: str) -> str:
    return (f'<circle cx="-46" cy="-40" r="26" fill="none" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="46" cy="-40" r="26" fill="none" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M -20,-40 L 20,-40" stroke="{INK}" stroke-width="7"/>')

def _acc_flower(c: str) -> str:
    return (f'<g transform="translate(88,-130) scale(0.55)">{_item_markup("flower", PAL["peach"])}</g>')

def _acc_freckles(c: str) -> str:
    return (f'<circle cx="-70" cy="-8" r="6" fill="{INK}" opacity="0.35"/>'
            f'<circle cx="-52" cy="0" r="6" fill="{INK}" opacity="0.35"/>'
            f'<circle cx="70" cy="-8" r="6" fill="{INK}" opacity="0.35"/>'
            f'<circle cx="52" cy="0" r="6" fill="{INK}" opacity="0.35"/>')

# name -> (colour, default face, accessory)
CAST = {
    "sunny": (PAL["sunny"], "happy",   _acc_cap),
    "berry": (PAL["berry"], "happy",   _acc_bow),
    "kiwi":  (PAL["leaf"],  "neutral", _acc_glasses),
    "momo":  (PAL["ocean"], "happy",   _acc_freckles),
    "plum":  (PAL["plum"],  "neutral", _acc_flower),
}


def character(name: str, x: float, y: float = CHAR_Y, face: str | None = None,
              scale: float = 1.0, delay: float = 0.0, anim: str = "bounce",
              phase: float = 0.0, walk_from: float | None = None) -> str:
    """One cast member: pops (or walks) in, then loops its idle motion forever."""
    color, default_face, acc = CAST[name]
    f = FACES.get(face or default_face, FACES["neutral"]).format(ink=INK)
    body = (f'<ellipse cx="0" cy="150" rx="122" ry="17" fill="{INK}" opacity="0.07"/>'
            f'<rect x="-72" y="96" width="46" height="40" rx="19" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>'
            f'<rect x="26" y="96" width="46" height="40" rx="19" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>'
            f'<path d="{_BLOB}" fill="{color}" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
            f'{f}{acc(color)}')
    if anim and anim != "none":
        body = f'<g class="{anim}" style="animation-delay:{-phase:.2f}s">{body}</g>'
    inner = (f'<g class="pop" style="--d:{delay}s" '
             f'transform="translate({x},{y}) scale({scale})">{body}</g>')
    if walk_from is not None:
        return f'<g class="walkin" style="--fx:{walk_from}px; --d:{delay}s">{inner}</g>'
    return inner


# --------------------------------------------------------------------------
# scenery
# --------------------------------------------------------------------------

def _cloud(x: float, y: float, s: float, phase: float, delay: float) -> str:
    return (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({s})">'
            f'<g class="drift" style="animation-delay:{-phase:.2f}s">'
            f'<circle cx="-46" cy="6" r="34" fill="#FFFFFF" opacity="0.92"/>'
            f'<circle cx="0" cy="-8" r="44" fill="#FFFFFF" opacity="0.92"/>'
            f'<circle cx="48" cy="8" r="32" fill="#FFFFFF" opacity="0.92"/></g></g>')


def _sparkle(x: float, y: float, s: float, phase: float, delay: float) -> str:
    return (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({s})">'
            f'<path class="twinkle" style="animation-delay:{-phase:.2f}s" '
            f'd="M 0,-16 L 4,-4 L 16,0 L 4,4 L 0,16 L -4,4 L -16,0 L -4,-4 Z" '
            f'fill="#FFF3C2" stroke="{INK}" stroke-width="3"/></g>')


def background(kind: str = "meadow") -> str:
    """Sky band + hills + always-moving weather. Ground stays light in every
    variant because the caption ink is dark and burns over it."""
    out = []
    if kind == "night":
        out.append(f'<rect width="{W}" height="{GROUND_Y+80}" fill="#3B4770"/>')
        out.append(f'<g class="pop" style="--d:0.05s" transform="translate(1660,150)">'
                   f'<g class="breathe"><path d="M 26,-62 C -16,-62 -50,-30 -50,6 C -50,42 -16,68 26,68 '
                   f'C 8,50 -2,28 -2,3 C -2,-25 8,-46 26,-62 Z" fill="#F6E7A8" stroke="{INK}" '
                   f'stroke-width="{SW-2}" stroke-linejoin="round"/></g></g>')
        for i, (sx, sy, ss) in enumerate([(260, 130, 1.0), (620, 240, 0.7), (1010, 110, 0.85),
                                          (1360, 300, 0.6), (820, 380, 0.5)]):
            out.append(_sparkle(sx, sy, ss, phase=i * 0.23, delay=0.1 + i * 0.1))
        hills = ("#8E86B8", "#9C93C6")
        base = "#B4ACd8".upper()
    else:
        out.append(f'<rect width="{W}" height="{GROUND_Y+80}" fill="#CDE9F5"/>')
        out.append(f'<g class="pop" style="--d:0.05s" transform="translate(1680,150)">'
                   f'<g class="breathe">{_item_markup("sun", PAL["sunny"])}</g></g>')
        out.append(_cloud(380, 160, 1.1, 0.0, 0.1))
        out.append(_cloud(1080, 110, 0.8, 1.0, 0.2))
        hills = ("#A9D68F", "#B9E0A2")
        base = "#C6E6AE"
    out.append(f'<rect y="{GROUND_Y+40}" width="{W}" height="{H-GROUND_Y-40}" fill="{base}"/>')
    out.append(f'<ellipse cx="380" cy="{GROUND_Y+270}" rx="980" ry="300" fill="{hills[0]}"/>')
    out.append(f'<ellipse cx="1560" cy="{GROUND_Y+310}" rx="1020" ry="330" fill="{hills[1]}"/>')
    return "".join(out)


# --------------------------------------------------------------------------
# story-only props (the toddler pack covers the rest)
# --------------------------------------------------------------------------

def _story_prop(name: str, color: str) -> str:
    s, ink = SW, INK
    P = {
        "boat": (
            f'<path d="M -90,0 L 90,0 L 56,44 L -56,44 Z" fill="{color}" stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M 0,-8 L 0,-96" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
            f'<path d="M 8,-90 L 74,-26 L 8,-26 Z" fill="#FFFDF6" stroke="{ink}" stroke-width="{s-3}" stroke-linejoin="round"/>'
        ),
        "pond": (
            f'<ellipse cx="0" cy="0" rx="230" ry="64" fill="#9FD3EE" stroke="{ink}" stroke-width="{s-2}"/>'
            f'<path d="M -120,-8 Q -90,-22 -60,-8 M 20,10 Q 50,-4 80,10" fill="none" '
            f'stroke="#FFFDF6" stroke-width="{s-4}" stroke-linecap="round" opacity="0.8"/>'
        ),
        "sack": (
            f'<path d="M -44,-30 C -58,10 -52,46 0,46 C 52,46 58,10 44,-30 Z" fill="{color}" '
            f'stroke="{ink}" stroke-width="{s}" stroke-linejoin="round"/>'
            f'<path d="M -30,-34 L 30,-34" stroke="{ink}" stroke-width="{s}" stroke-linecap="round"/>'
            f'<path d="M -18,-34 C -20,-52 20,-52 18,-34" fill="none" stroke="{ink}" stroke-width="{s-3}"/>'
        ),
        "spider": (
            f'<g stroke="{ink}" stroke-width="{s-4}" stroke-linecap="round">'
            + "".join(f'<path d="M 0,4 Q {dx},{dy-26} {dx*1.7},{dy}" fill="none"/>'
                      for dx, dy in [(-40, -18), (-48, 4), (-46, 26), (-36, 44),
                                     (40, -18), (48, 4), (46, 26), (36, 44)])
            + f'</g><circle cx="0" cy="0" r="34" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<circle cx="-11" cy="-6" r="6" fill="#FFFDF6"/><circle cx="11" cy="-6" r="6" fill="#FFFDF6"/>'
            f'<circle cx="-11" cy="-6" r="3" fill="{ink}"/><circle cx="11" cy="-6" r="3" fill="{ink}"/>'
        ),
        "spout": (
            f'<rect x="-26" y="-120" width="52" height="240" rx="12" fill="#C9C2B6" stroke="{ink}" stroke-width="{s-2}"/>'
            f'<rect x="-40" y="-150" width="80" height="34" rx="12" fill="#B8B0A2" stroke="{ink}" stroke-width="{s-2}"/>'
        ),
        "blanket": (
            f'<g transform="scale(1,0.5) rotate(45)">'
            f'<rect x="-150" y="-150" width="300" height="300" rx="18" fill="{color}" stroke="{ink}" stroke-width="{s}"/>'
            f'<rect x="-150" y="-150" width="150" height="150" fill="#FFFDF6" opacity="0.45"/>'
            f'<rect x="0" y="0" width="150" height="150" fill="#FFFDF6" opacity="0.45"/></g>'
        ),
    }
    return P.get(name, "")


def prop(item: str, x: float, y: float, color: str | None = None, scale: float = 1.0,
         delay: float = 0.0, anim: str = "none", phase: float = 0.0) -> str:
    body = _story_prop(item, color or PAL["berry"]) or _item_markup(item, color or PAL["berry"])
    if anim and anim != "none":
        body = f'<g class="{anim}" style="animation-delay:{-phase:.2f}s">{body}</g>'
    return (f'<g class="pop" style="--d:{delay}s" '
            f'transform="translate({x},{y}) scale({scale})">{body}</g>')


# --------------------------------------------------------------------------
# emotes — thought-noises above a character's head
# --------------------------------------------------------------------------

def _emote_body(kind: str) -> str:
    if kind == "note":
        return (f'<ellipse cx="-8" cy="26" rx="15" ry="11" fill="{INK}"/>'
                f'<path d="M 6,24 L 6,-28 L 34,-36 L 34,-20 L 12,-14" fill="{INK}"/>')
    if kind == "heart":
        return (f'<path d="M 0,26 C -28,7 -35,-9 -25,-20 C -17,-29 -5,-25 0,-16 '
                f'C 5,-25 17,-29 25,-20 C 35,-9 28,7 0,26 Z" fill="{PAL["berry"]}" '
                f'stroke="{INK}" stroke-width="5"/>')
    glyph = {"quest": "?", "excl": "!", "zzz": "z"}.get(kind, "?")
    return (f'<text x="0" y="14" text-anchor="middle" font-family="{DISPLAY}" font-size="72" '
            f'font-weight="600" fill="{INK}">{glyph}</text>')


def emote(kind: str, x: float, y: float, delay: float = 0.4, scale: float = 1.0,
          phase: float = 0.0) -> str:
    return (f'<g class="pop" style="--d:{delay}s" transform="translate({x},{y}) scale({scale})">'
            f'<g class="floaty" style="animation-delay:{-phase:.2f}s">{_emote_body(kind)}</g></g>')


# --------------------------------------------------------------------------
# scene types
# --------------------------------------------------------------------------

def _big_text(value: str, x: float, y: float, size: int = 120,
              color: str = INK, delay: float = 0.3) -> str:
    """Display type with a cream keyline so it reads on sky or hills."""
    return (f'<text class="pop" style="--d:{delay}s" x="{x}" y="{y}" text-anchor="middle" '
            f'font-family="{DISPLAY}" font-size="{size}" font-weight="600" fill="{color}" '
            f'stroke="{THEME["bg"]}" stroke-width="{max(8, size//12)}" paint-order="stroke" '
            f'stroke-linejoin="round">{esc(value)}</text>')


def s_story_title(spec: dict) -> str:
    """Episode title card: the whole cast bouncing under the name. Runs at the
    top of every story so the channel has a recognizable opening beat."""
    out = [background(spec.get("bg", "meadow"))]
    names = spec.get("cast", list(CAST))
    n = len(names)
    x0 = W / 2 - (n - 1) * 300 / 2
    for i, name in enumerate(names):
        out.append(character(name, x0 + i * 300, CHAR_Y + 30, scale=0.82,
                             delay=0.35 + i * 0.22, phase=i * 0.19))
    out.append(_big_text(spec.get("text", ""), W / 2, 240, size=136, delay=0.15))
    if spec.get("sub"):
        out.append(_big_text(spec["sub"], W / 2, 360, size=64,
                             color=THEME["ink_soft"], delay=0.55))
    return "".join(out)


def s_story_scene(spec: dict) -> str:
    """The universal story beat: scenery + characters + props + emotes + text.
    Everything idles forever; the script.json decides who is on stage."""
    out = [background(spec.get("bg", "meadow"))]
    for i, p in enumerate(spec.get("props", [])):
        out.append(prop(p["item"], p["x"], p.get("y", CHAR_Y + 60),
                        color=p.get("color"), scale=p.get("scale", 1.0),
                        delay=p.get("delay", 0.25 + i * 0.2),
                        anim=p.get("anim", "breathe"), phase=i * 0.31))
    for i, c in enumerate(spec.get("chars", [])):
        out.append(character(c["name"], c["x"], c.get("y", CHAR_Y),
                             face=c.get("face"), scale=c.get("scale", 1.0),
                             delay=c.get("delay", 0.2 + i * 0.25),
                             anim=c.get("anim", "bounce"), phase=i * 0.27,
                             walk_from=c.get("walk_from")))
    for i, e in enumerate(spec.get("emotes", [])):
        out.append(emote(e["kind"], e["x"], e["y"], delay=e.get("delay", 0.5 + i * 0.2),
                         scale=e.get("scale", 1.0), phase=i * 0.4))
    if spec.get("text"):
        t = spec["text"]
        out.append(_big_text(t["value"], t.get("x", W / 2), t.get("y", 260),
                             size=t.get("size", 150), color=t.get("color", INK)))
    return "".join(out)


def s_story_count(spec: dict) -> str:
    """Counting inside the world: a presenter character watches each item land
    on its own count, then everything breathes together."""
    out = [background(spec.get("bg", "meadow"))]
    presenter = spec.get("presenter", "berry")
    out.append(character(presenter, 260, CHAR_Y, face=spec.get("face", "happy"),
                         scale=0.95, delay=0.15))
    n = int(spec.get("n", 3))
    item = spec.get("item", "apple")
    color = spec.get("color", PAL["berry"])
    step = float(spec.get("step", 0.78))
    start = float(spec.get("start", 0.4))
    cols = n if n <= 5 else math.ceil(n / 2)
    rows = math.ceil(n / cols)
    zone_l, zone_r = 620, 1780
    pitch = min(250.0, (zone_r - zone_l) / max(cols - 1, 1)) if cols > 1 else 0
    scale = min(1.15, (pitch or 250) / 200.0) * float(spec.get("scale", 1.0))
    x0 = (zone_l + zone_r) / 2 - (cols - 1) * pitch / 2
    y0 = CHAR_Y - 40 - (rows - 1) * 150
    # Story props first, then the toddler-pack vocabulary — _item_markup's own
    # fallback is the explainer icon set, whose miss case is a "?" glyph, which
    # turns a counting payoff beat into three question marks.
    item_svg = _story_prop(item, color) or _item_markup(item, color)
    for i in range(n):
        cx = x0 + (i % cols) * pitch
        cy = y0 + (i // cols) * 220
        body = (f'<g class="breathe" style="animation-delay:{-(i*0.17):.2f}s">'
                f'{item_svg}</g>')
        out.append(f'<g class="pop" style="--d:{start + i*step:.2f}s" '
                   f'transform="translate({cx:.0f},{cy:.0f}) scale({scale:.2f})">{body}</g>')
    if spec.get("show_number", True):
        out.append(_big_text(str(n), 1200, 300, size=230, color=INK,
                             delay=start + (n - 1) * step + 0.35))
    if spec.get("label"):
        out.append(_big_text(spec["label"], 1200, 430, size=64,
                             color=THEME["ink_soft"], delay=start + (n - 1) * step + 0.6))
    return "".join(out)


STORY_RENDERERS = {
    "story_title": s_story_title,
    "story_scene": s_story_scene,
    "story_count": s_story_count,
}
