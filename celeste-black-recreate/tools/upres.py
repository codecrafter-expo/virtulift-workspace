"""
Rebuild the Black frames at full 2414x2800 resolution.

The ChatGPT renders came back at 1164x1351 -- correct colour, correct layout,
but half the linear resolution of the live gallery.

Because the renders are near-pixel-aligned with the Dawn Brown sources
(silhouette IoU 0.97-0.998), we can keep the render's COLOUR and take the
DETAIL from the full-res Dawn Brown original:

    out = lowfreq(black_render)  +  (dawn_brown_full - lowfreq(dawn_brown))  * GAMMA

Low frequency carries colour and broad shading; high frequency carries seam
topstitching, fabric texture, skin, shoe tread and the overlay text edges --
all of which are identical between the two colourways.

Where nothing changed (background, skin, sneakers, white text) the two low-freq
terms cancel and the output is the original pixel, untouched.
"""
import os
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS = os.path.join(BASE, "refs-dawn-brown")
NEW = os.path.join(BASE, "new-black")
OUT = os.path.join(BASE, "output-black")

TARGET = (2414, 2800)
SIGMA = 4.0    # low-pass radius, in render pixels
GAMMA = 0.85   # how much original micro-contrast to retain

# The Dawn Brown sources carry a competitor logo on the waistband. It is a
# high-frequency mark, so the detail transfer drags it back in. Suppress the
# detail layer over these patches (full-res x, y, radius) and let the clean
# render colour stand -- it has no logo.
LOGO_PATCHES = {
    "05": [(840, 733, 70)],
    "07": [(1057, 317, 55)],
}
FEATHER = 25.0

os.makedirs(OUT, exist_ok=True)


def lowpass(img, sigma):
    return np.asarray(
        img.filter(ImageFilter.GaussianBlur(sigma)), dtype=np.float32
    )


def detail_mask(frame):
    """1.0 everywhere, falling to 0 over each logo patch."""
    patches = LOGO_PATCHES.get(frame)
    if not patches:
        return None
    w, h = TARGET
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    mask = np.ones((h, w), dtype=np.float32)
    for cx, cy, r in patches:
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        falloff = np.clip((dist - r) / FEATHER, 0.0, 1.0)
        mask = np.minimum(mask, falloff)
    return mask[:, :, None]


def build(frame, src_ext):
    src_path = os.path.join(REFS, f"{frame}_Dawn_Brown.{src_ext}")
    new_path = os.path.join(NEW, f"{frame}_Black.png")

    full = Image.open(src_path).convert("RGB")
    if full.size != TARGET:
        full = full.resize(TARGET, Image.LANCZOS)
    render = Image.open(new_path).convert("RGB")

    # Low-frequency colour from the render, lifted to full resolution.
    tgt_low = Image.fromarray(
        lowpass(render, SIGMA).clip(0, 255).astype(np.uint8)
    ).resize(TARGET, Image.LANCZOS)
    tgt_low = np.asarray(tgt_low, dtype=np.float32)

    # Matching low frequency of the source, so the subtraction cancels
    # wherever the two colourways agree.
    src_small = full.resize(render.size, Image.LANCZOS)
    src_low = Image.fromarray(
        lowpass(src_small, SIGMA).clip(0, 255).astype(np.uint8)
    ).resize(TARGET, Image.LANCZOS)
    src_low = np.asarray(src_low, dtype=np.float32)

    src_full = np.asarray(full, dtype=np.float32)
    detail = src_full - src_low
    mask = detail_mask(frame)
    if mask is not None:
        detail = detail * mask

    # The white overlay graphics sit on fabric that got much darker, so the
    # detail layer carries a negative ring just outside each glyph and prints
    # a dark halo. Keep the positive spike (crisp white text), damp the ring.
    glyph = Image.fromarray(
        ((np.asarray(render, dtype=np.float32).min(axis=2) > 225) * 255)
        .astype(np.uint8)
    )
    halo = np.asarray(
        glyph.filter(ImageFilter.MaxFilter(7))
        .filter(ImageFilter.GaussianBlur(3))
        .resize(TARGET, Image.LANCZOS),
        dtype=np.float32,
    )[:, :, None] / 255.0
    detail = np.where(detail < 0, detail * (1.0 - halo * 0.9), detail)

    out = tgt_low + detail * GAMMA

    out = np.clip(out, 0, 255).astype(np.uint8)
    dst = os.path.join(OUT, f"{frame}_Black.png")
    Image.fromarray(out).save(dst, optimize=True)

    body = out[1250:1400, 1000:1200].reshape(-1, 3).mean(axis=0).astype(int)
    bg = out[200:500, 100:400].reshape(-1, 3).mean(axis=0).astype(int)
    print(
        f"  {frame}  {TARGET[0]}x{TARGET[1]}  "
        f"body #{body[0]:02X}{body[1]:02X}{body[2]:02X}  "
        f"bg #{bg[0]:02X}{bg[1]:02X}{bg[2]:02X}  "
        f"{os.path.getsize(dst) // 1024} KB"
    )


if __name__ == "__main__":
    print("Rebuilding Black frames at 2414x2800")
    for n in ["01", "02", "03", "04", "05", "06", "07", "08"]:
        build(n, "jpg" if n in ("01", "02", "03", "04") else "png")
