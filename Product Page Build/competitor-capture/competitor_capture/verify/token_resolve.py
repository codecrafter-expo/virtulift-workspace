"""Resolve an OUR token -> its concrete CSS value, for the TOKEN rebuild.

Numeric tokens come straight from token_scale (space.200 -> 16px, etc.). Color
tokens need concrete values our system actually renders:
  - neutral.X  -> pure grayscale at that ramp lightness (so off-whites / tinted
                  greys collapse to a clean neutral — different ON PURPOSE).
  - brand/accent slots -> a fixed OUR reference palette (defined here). These are
                  *our* brand colors, not the competitor's, so a brand-colored
                  region will differ from the original — exactly the "different on
                  purpose" the TOKEN rebuild is meant to expose. SSIM tolerates it.

Shadow tokens carry only a blur bucket, not a full shadow string, so they cannot
be reconstructed; resolve() returns None for them and the caller leaves the raw
value in place (and does not count it as unmapped).
"""

from __future__ import annotations

from .. import token_scale as ts

# OUR brand/accent reference palette — concrete, fixed, deterministic.
OUR_BRAND_PALETTE: dict[str, str] = {
    "color.brand.primary": "#111827",
    "color.brand.secondary": "#4b5563",
    "color.accent.1": "#2563eb",
    "color.accent.2": "#db2777",
    "color.accent.3": "#059669",
    "color.accent.4": "#d97706",
}


def _fmt_px(value: float) -> str:
    return f"{int(value)}px" if float(value).is_integer() else f"{value}px"


def resolve(our_token: str) -> str | None:
    """Concrete CSS value for an our_token, or None if it can't be reconstructed."""
    if our_token.startswith("color.neutral."):
        lightness = ts.NEUTRAL_RAMP.get(our_token)
        if lightness is None:
            return None
        v = round(lightness / 100 * 255)
        return f"rgb({v}, {v}, {v})"
    if our_token in OUR_BRAND_PALETTE:
        return OUR_BRAND_PALETTE[our_token]
    if our_token in ts.SPACING_SCALE:
        return _fmt_px(ts.SPACING_SCALE[our_token])
    if our_token in ts.RADIUS_SCALE:
        return "9999px" if our_token == "radius.full" else _fmt_px(ts.RADIUS_SCALE[our_token])
    if our_token in ts.FONT_SIZE_SCALE:
        return _fmt_px(ts.FONT_SIZE_SCALE[our_token])
    if our_token in ts.LINE_HEIGHT_SCALE:
        return str(ts.LINE_HEIGHT_SCALE[our_token])
    # shadow.* and anything else: not reconstructable into a concrete declaration
    return None
