#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
sunny_assets.py - Static overlay assets for the card-over-blur composition.

Two PNGs, generated once and loaded into every segment's filtergraph via
movie= sources:

  sunny_mask.png    white rounded-rect on transparent, card-sized - alphamerged
                    onto the foreground media so its corners round off
  sunny_shadow.png  soft black drop shadow, slightly larger than the card -
                    overlaid on the blurred background before the card lands

Card geometry is defined here in ONE place; build_ep002 and edit.py both read
it from the JSON sidecar this script writes.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
OUT = HERE / "build"

W, H = 1920, 1080
CARD_W, CARD_H = 1552, 873          # ~81% of frame, 16:9 preserved
RADIUS = 26
SHADOW_GROW = 34
SHADOW_BLUR = 22
SHADOW_ALPHA = 150


def render() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)

    mask = Image.new("L", (CARD_W, CARD_H), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], RADIUS, fill=255)
    mask_p = OUT / "sunny_mask.png"
    mask.save(mask_p)

    sw, sh = CARD_W + SHADOW_GROW * 2, CARD_H + SHADOW_GROW * 2
    shadow = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)
    d.rounded_rectangle([SHADOW_GROW, SHADOW_GROW, sw - SHADOW_GROW, sh - SHADOW_GROW],
                        RADIUS + 6, fill=(0, 0, 0, SHADOW_ALPHA))
    shadow = shadow.filter(ImageFilter.GaussianBlur(SHADOW_BLUR))
    shadow_p = OUT / "sunny_shadow.png"
    shadow.save(shadow_p)

    cfg = {
        "mask": str(mask_p), "shadow": str(shadow_p),
        "card_w": CARD_W, "card_h": CARD_H,
        "shadow_w": sw, "shadow_h": sh,
    }
    (OUT / "sunny_cfg.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
    print(f"  mask {CARD_W}x{CARD_H} r{RADIUS}, shadow {sw}x{sh} -> {OUT}")
    return cfg


if __name__ == "__main__":
    render()
