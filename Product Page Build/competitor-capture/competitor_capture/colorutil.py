"""Minimal CSS color + length parsing for token normalization (no deps)."""

from __future__ import annotations

import re

# Named colors we actually expect on ecommerce pages; enough to collapse
# white/#fff/rgb(255,255,255) into one canonical value.
_NAMED: dict[str, tuple[int, int, int, float]] = {
    "transparent": (0, 0, 0, 0.0),
    "white": (255, 255, 255, 1.0),
    "black": (0, 0, 0, 1.0),
    "red": (255, 0, 0, 1.0),
    "green": (0, 128, 0, 1.0),
    "blue": (0, 0, 255, 1.0),
    "gray": (128, 128, 128, 1.0),
    "grey": (128, 128, 128, 1.0),
    "silver": (192, 192, 192, 1.0),
    "navy": (0, 0, 128, 1.0),
    "beige": (245, 245, 220, 1.0),
    "ivory": (255, 255, 240, 1.0),
    "orange": (255, 165, 0, 1.0),
    "yellow": (255, 255, 0, 1.0),
    "pink": (255, 192, 203, 1.0),
    "purple": (128, 0, 128, 1.0),
    "brown": (165, 42, 42, 1.0),
}

_RGB_RE = re.compile(
    r"rgba?\(\s*([\d.]+%?)[\s,]+([\d.]+%?)[\s,]+([\d.]+%?)\s*(?:[,/]\s*([\d.]+%?)\s*)?\)",
    re.I,
)
_LEN_RE = re.compile(r"(-?[\d.]+)\s*(px|rem|em|%)?")


def _chan(token: str) -> int:
    token = token.strip()
    if token.endswith("%"):
        return round(float(token[:-1]) / 100 * 255)
    return max(0, min(255, round(float(token))))


def parse_color(value: str) -> tuple[int, int, int, float] | None:
    """Return (r,g,b,a) in 0-255 / 0-1, or None if not a color."""
    v = value.strip().lower()
    if v in _NAMED:
        return _NAMED[v]
    if v.startswith("#"):
        h = v[1:]
        if len(h) == 3:
            r, g, b = (int(c * 2, 16) for c in h)
            return (r, g, b, 1.0)
        if len(h) == 4:
            r, g, b, a = (int(c * 2, 16) for c in h)
            return (r, g, b, round(a / 255, 3))
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0)
        if len(h) == 8:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), round(int(h[6:8], 16) / 255, 3))
        return None
    m = _RGB_RE.match(v)
    if m:
        r, g, b = _chan(m.group(1)), _chan(m.group(2)), _chan(m.group(3))
        a = float(m.group(4)) if m.group(4) else 1.0
        return (r, g, b, round(a, 3))
    return None


def canonical_color(rgba: tuple[int, int, int, float]) -> str:
    """Canonical string so equivalent colors collapse to one token_map value."""
    r, g, b, a = rgba
    if a >= 1.0:
        return f"rgb({r}, {g}, {b})"
    return f"rgba({r}, {g}, {b}, {a})"


def lightness(rgba: tuple[int, int, int, float]) -> float:
    """L* proxy on 0..100 (HSL lightness)."""
    r, g, b = rgba[0] / 255, rgba[1] / 255, rgba[2] / 255
    return (max(r, g, b) + min(r, g, b)) / 2 * 100


def saturation(rgba: tuple[int, int, int, float]) -> float:
    r, g, b = rgba[0] / 255, rgba[1] / 255, rgba[2] / 255
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == mn:
        return 0.0
    l = (mx + mn) / 2
    d = mx - mn
    return d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)


def is_neutral(rgba: tuple[int, int, int, float]) -> bool:
    return saturation(rgba) < 0.12


def to_px(value: str) -> float | None:
    """Parse a CSS length to px (rem/em assume 16px root). None if not a length."""
    m = _LEN_RE.fullmatch(value.strip())
    if not m:
        # take the first length token from a compound value (e.g. shadows handled elsewhere)
        m = _LEN_RE.match(value.strip())
        if not m:
            return None
    num = float(m.group(1))
    unit = (m.group(2) or "px").lower()
    if unit == "px":
        return num
    if unit in ("rem", "em"):
        return num * 16
    return None  # % is context-dependent; skip


def to_ratio(value: str) -> float | None:
    """Parse a unitless line-height ratio. None if it carries a unit."""
    v = value.strip()
    try:
        if v.endswith(("px", "rem", "em", "%")):
            return None
        return float(v)
    except ValueError:
        return None


def shadow_blur_px(value: str) -> float | None:
    """Approximate a box-shadow's blur radius (largest px length present)."""
    if not value or value == "none":
        return None
    nums = [float(x) for x in re.findall(r"(-?[\d.]+)px", value)]
    if not nums:
        return 0.0
    return max(abs(n) for n in nums)
