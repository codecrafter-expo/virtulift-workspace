"""Gallery-size pack photos for the pack page's gallery (snippets/clx-pack-gallery.liquid).

    python tools/make_heroes.py

Reads the kit's finished pack photos (celeste-pack-hero-kit/outputs/final/celeste-ultrasculpt-*.png, 1024 x 1188 = the
store's 2414:2800 photo shape) and writes JPEGs into celeste-pack-hero-kit/outputs/gallery/ as
clx-pack-us-hero-<3pack|6pack>-<slug>.jpg and clx-pack-us-hero-custom.jpg: same pixels, no resize, q85, progressive,
optimised, 4:2:0. The tiles (outputs/tiles, 600 px) stay the tile images; these are the full-size gallery slides.
"""
import glob, os
from PIL import Image

KIT = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-pack-hero-kit")
SRC = os.path.join(KIT, "outputs", "final")
OUT = os.path.join(KIT, "outputs", "gallery")


def main():
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for f in sorted(glob.glob(os.path.join(SRC, "celeste-ultrasculpt-*.png"))):
        rest = os.path.splitext(os.path.basename(f))[0][len("celeste-ultrasculpt-"):]   # 3pack-top-seller | custom-pack
        name = "clx-pack-us-hero-%s.jpg" % ("custom" if rest == "custom-pack" else rest)
        im = Image.open(f).convert("RGB")
        dst = os.path.join(OUT, name)
        im.save(dst, "JPEG", quality=85, progressive=True, optimize=True, subsampling="4:2:0")
        print("%-44s %dx%d  %6.1f KB" % (name, im.width, im.height, os.path.getsize(dst) / 1024))
        n += 1
    print(n, "files ->", OUT)


if __name__ == "__main__":
    main()
