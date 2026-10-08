"""OUR canonical design-token scale.

This is the system competitor values get *mapped into*. The fidelity target is
"clean reusable components in OUR tokens, inspired by the competitor" — so a
section never stores raw `#f4f4f4`/`14px` as its design intent; it stores the
nearest token in these scales. Raw values are still kept (token_map keys, and
the computed-CSS blob on disk) so nothing is lost.

The scales below are deliberate, fixed, and documented. Rule-based mapping
(tokens.py) snaps any raw value to the nearest entry here. The optional Claude
pass (STEP 6) proposes a cleaner brand-level mapping over the same vocabulary.
"""

from __future__ import annotations

# --- Spacing: 4px base, t-shirt-ish numeric scale (value in px) -------------
SPACING_SCALE: dict[str, float] = {
    "space.0": 0,
    "space.025": 2,
    "space.050": 4,
    "space.100": 8,
    "space.150": 12,
    "space.200": 16,
    "space.250": 20,
    "space.300": 24,
    "space.400": 32,
    "space.500": 40,
    "space.600": 48,
    "space.800": 64,
    "space.1000": 80,
    "space.1200": 96,
    "space.1600": 128,
}

# --- Border radius (px); radius.full is the pill/circle sentinel ------------
RADIUS_SCALE: dict[str, float] = {
    "radius.none": 0,
    "radius.xs": 2,
    "radius.sm": 4,
    "radius.md": 8,
    "radius.lg": 12,
    "radius.xl": 16,
    "radius.2xl": 24,
    "radius.full": 9999,
}

# --- Font size (px) ---------------------------------------------------------
FONT_SIZE_SCALE: dict[str, float] = {
    "font.size.100": 11,
    "font.size.200": 12,
    "font.size.300": 14,
    "font.size.400": 16,
    "font.size.500": 18,
    "font.size.600": 20,
    "font.size.700": 24,
    "font.size.800": 30,
    "font.size.900": 36,
    "font.size.1000": 48,
    "font.size.1100": 60,
    "font.size.1200": 72,
}

# --- Line height (unitless ratio) -------------------------------------------
LINE_HEIGHT_SCALE: dict[str, float] = {
    "font.lineHeight.tight": 1.1,
    "font.lineHeight.snug": 1.25,
    "font.lineHeight.normal": 1.5,
    "font.lineHeight.relaxed": 1.625,
    "font.lineHeight.loose": 2.0,
}

# --- Neutral ramp by perceived lightness (L*, 0=black .. 100=white) ---------
# Chromatic colors are assigned brand/accent slots dynamically (see tokens.py);
# only the neutral ramp is a fixed nearest-match target.
NEUTRAL_RAMP: dict[str, float] = {
    "color.neutral.0": 100,    # white
    "color.neutral.50": 97,
    "color.neutral.100": 94,
    "color.neutral.200": 88,
    "color.neutral.300": 80,
    "color.neutral.400": 68,
    "color.neutral.500": 55,
    "color.neutral.600": 44,
    "color.neutral.700": 33,
    "color.neutral.800": 22,
    "color.neutral.900": 12,
    "color.neutral.1000": 0,   # black
}

# Chromatic colors get named slots, assigned in frequency order per brand.
BRAND_COLOR_SLOTS: list[str] = [
    "color.brand.primary",
    "color.brand.secondary",
    "color.accent.1",
    "color.accent.2",
    "color.accent.3",
    "color.accent.4",
]

# --- Elevation / shadow: mapped by blur-radius bucket (px) ------------------
SHADOW_SCALE: dict[str, float] = {
    "shadow.none": 0,
    "shadow.sm": 4,
    "shadow.md": 8,
    "shadow.lg": 16,
    "shadow.xl": 24,
    "shadow.2xl": 40,
}

# Token "kind" -> scale, for the rule mapper to iterate generically.
NUMERIC_SCALES: dict[str, dict[str, float]] = {
    "spacing": SPACING_SCALE,
    "radius": RADIUS_SCALE,
    "font-size": FONT_SIZE_SCALE,
    "line-height": LINE_HEIGHT_SCALE,
    "shadow": SHADOW_SCALE,
}

ALL_KINDS: tuple[str, ...] = ("color", "font-size", "line-height", "spacing", "radius", "shadow")
