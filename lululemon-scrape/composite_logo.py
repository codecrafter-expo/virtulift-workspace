"""Stamp the real Celeste logo onto a back-waistband, replacing whatever glyph is there.

Two steps per image:
  1. inpaint  - cover the existing (wrong) glyph with surrounding waistband fabric
  2. stamp    - composite brand/celeste-logo.png at the same spot, tinted to read as printed

Usage: composite_logo.py <image> <x> <y> <w> <h> [out]
Coordinates are the bounding box of the EXISTING mark, in pixels.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

LOGO = Path(__file__).parent / "brand" / "celeste-logo.png"

def inpaint(im, x, y, w, h, pad=6):
    """Replace the box with fabric sampled from a ring around it, feathered."""
    a = np.asarray(im.convert("RGB")).astype(float)
    H, W, _ = a.shape
    X0, Y0 = max(0, x - pad), max(0, y - pad)
    X1, Y1 = min(W, x + w + pad), min(H, y + h + pad)
    # ring = the padded box minus the inner box
    ring = []
    for yy in range(Y0, Y1):
        for xx in range(X0, X1):
            if not (x <= xx < x + w and y <= yy < y + h):
                ring.append(a[yy, xx])
    if not ring:
        return im
    fill = np.median(np.array(ring), axis=0)
    patch = a[Y0:Y1, X0:X1].copy()
    # vertical gradient so the fill follows the waistband's shading
    col_med = np.median(a[Y0:Y1, X0:X1], axis=1, keepdims=True)
    patch[:] = col_med * 0.55 + fill * 0.45
    # feather the patch edges into the original
    ph, pw, _ = patch.shape
    fy = np.minimum(np.arange(ph), ph - 1 - np.arange(ph))[:, None]
    fx = np.minimum(np.arange(pw), pw - 1 - np.arange(pw))[None, :]
    alpha = np.clip(np.minimum(fy, fx) / max(1.0, pad), 0, 1)[:, :, None]
    a[Y0:Y1, X0:X1] = patch * alpha + a[Y0:Y1, X0:X1] * (1 - alpha)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return out

def stamp(im, x, y, w, h, scale=1.15, opacity=0.92):
    """Composite the real logo, tinted to a silver that reads on this fabric."""
    logo = Image.open(LOGO).convert("RGBA")
    # trim transparent margin so the glyph fills the box
    bbox = logo.split()[3].getbbox()
    logo = logo.crop(bbox)
    # preserve aspect, fit inside the (scaled) target box
    tw, th = int(w * scale), int(h * scale)
    lr = logo.width / logo.height
    if tw / th > lr:
        th2 = th; tw2 = int(th * lr)
    else:
        tw2 = tw; th2 = int(tw / lr)
    logo = logo.resize((max(1, tw2), max(1, th2)), Image.LANCZOS)
    mask = logo.split()[3]
    # sample fabric right around the target, make the mark a touch lighter than it
    a = np.asarray(im.convert("RGB")).astype(float)
    H, W, _ = a.shape
    sy0, sy1 = max(0, y - h), min(H, y + 2 * h)
    sx0, sx1 = max(0, x - w), min(W, x + 2 * w)
    fabric = np.median(a[sy0:sy1, sx0:sx1].reshape(-1, 3), axis=0)
    tint = np.clip(fabric + (255 - fabric) * 0.72, 0, 255).astype(int)
    solid = Image.new("RGB", logo.size, tuple(tint))
    cx = x + w // 2 - logo.width // 2
    cy = y + h // 2 - logo.height // 2
    mask = mask.point(lambda v: int(v * opacity))
    mask = mask.filter(ImageFilter.GaussianBlur(0.5))
    base = im.convert("RGB").copy()
    base.paste(solid, (cx, cy), mask)
    return base

def apply(path, x, y, w, h, out=None, scale=1.15):
    im = Image.open(path)
    im = inpaint(im, x, y, w, h)
    im = stamp(im, x, y, w, h, scale=scale)
    out = out or path
    im.save(out)
    return out

if __name__ == "__main__":
    p = sys.argv[1]; x, y, w, h = map(int, sys.argv[2:6])
    o = sys.argv[6] if len(sys.argv) > 6 else None
    print("wrote", apply(p, x, y, w, h, o))
