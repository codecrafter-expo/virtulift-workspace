"""Make a colourway photo the store doesn't have, exactly, from two pixel-aligned photos of the same shot (no ChatGPT).

UltraSculpt's colourway photos are one photograph per pose with the legging recoloured: Volcanic Ash and Black's
originals (Desktop/celeste-black-recreate/current-black/) match pixel for pixel outside the legging. With two
aligned exposures, the legging's shading S(x) and sheen are known, so per linear-RGB channel
    T = BK + (VA - BK) * k,   k = (A_va * r - A_bk) / (A_va - A_bk)
where A_va / A_bk are the robust legging colours in the two photos and r = target / Volcanic Ash, from the
photo-measured colours (phase3_jobs.json -> colour_hex). Pixels that are the same in both photos (background, skin,
top, shoes) are left exactly as they are.

    python tools/recolour_aligned.py <volcanic-ash photo> <black photo> <target hex> <out.png>
    e.g. Dawn Brown full body (2026-10-06):
    python tools/recolour_aligned.py refs/celeste/p4/volcanic-ash__full-body.png \
        ../celeste-black-recreate/current-black/07_Black.png "#726458" outputs/p4/local/celeste-ultrasculpt-onmodel-full-dawn-brown.png
"""
import sys
import numpy as np
from PIL import Image

VA_HEX = "#49494D"   # Volcanic Ash, photo #2 front (colour_hex)


def lin(s8):
    s = s8 / 255.0
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def srgb8(l):
    l = np.clip(l, 0, 1)
    s = np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055)
    return np.clip(np.round(s * 255), 0, 255).astype(np.uint8)


def hexlin(h):
    h = h.lstrip("#")
    return lin(np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float))


def robust(px, lo=20, hi=80):
    a, b = np.percentile(px, [lo, hi])
    sel = px[(px >= a) & (px <= b)]
    return sel.mean() if len(sel) else px.mean()


def main():
    va_p, bk_p, target, out = sys.argv[1:5]
    VA8 = np.asarray(Image.open(va_p).convert("RGB")).astype(np.float64)
    BK8 = np.asarray(Image.open(bk_p).convert("RGB")).astype(np.float64)
    if VA8.shape != BK8.shape:
        raise SystemExit("the two photos differ in size - they must be the same shot")
    d = np.abs(VA8 - BK8).sum(-1)
    same = float((d < 12).mean())
    if same < 0.6:
        raise SystemExit("only %.0f%% of pixels match - not an aligned pair" % (same * 100))
    m = d > 30
    vl, bl = lin(VA8), lin(BK8)
    A_va = np.array([robust(vl[..., c][m]) for c in range(3)])
    A_bk = np.array([robust(bl[..., c][m]) for c in range(3)])
    k = (A_va * (hexlin(target) / hexlin(VA_HEX)) - A_bk) / (A_va - A_bk)
    T = bl + (vl - bl) * k
    g = np.clip((d - 4) / 10.0, 0, 1)[..., None]
    Image.fromarray(srgb8(vl * (1 - g) + T * g)).save(out, optimize=True)
    print("%s: aligned %.0f%%, k = %s -> %s" % (target, same * 100, np.round(k, 2), out))


if __name__ == "__main__":
    main()
