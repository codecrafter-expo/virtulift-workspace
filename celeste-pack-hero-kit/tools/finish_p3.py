"""Phase-3 finishing for the photos that need no labels, plus the gallery photos made without ChatGPT.
Pure crops and format changes only - never resamples a photo up, never "enhances" (memory: ship raw ChatGPT renders).

    python tools/finish_p3.py

  fabric x2        outputs/p3/raw 1024x1536 -> centre crop 1024x1188 -> outputs/p3/final/*.png
                   + outputs/gallery/clx-pack-us-fabric-<colour>.jpg (q88)
  Custom Pack x2   make_tiles.custom_crop (bag top at 22.5%) -> outputs/p3/final/*.png (1024x1188)
                   + outputs/gallery/clx-pack-us-hero-custom<3|6>.jpg (q85, gallery)
                   + outputs/tiles/clx-pack-us-custom<3|6>.jpg (600x696, the widget's Custom Pack tile)
  Dawn Brown front P3-ONM-01 ships raw (1163x1352, ratio within 0.005 of the store's) -> clx-pack-us-dawn-brown-front.jpg
  Dawn Brown full / side   outputs/p4/local (recoloured on this computer from the pixel-aligned Volcanic Ash and Black
                   originals) -> clx-pack-us-dawn-brown-full.jpg / -side.jpg
  Black side       Black's original studio side shot (celeste-black-recreate/current-black/01_Black.png) -> clx-pack-us-black-side.jpg
"""
import os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_tiles import custom_crop, save_jpeg, TILES  # noqa: E402
from fit_to_site import RATIO  # noqa: E402

RAW, FINAL, GAL = (os.path.join(ROOT, "outputs", p) for p in ("p3/raw", "p3/final", "gallery"))
BLACK = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop", "celeste-black-recreate", "current-black")


def jpg(im, name, q=88):
    p = os.path.join(GAL, name)
    im.convert("RGB").save(p, "JPEG", quality=q, progressive=True, optimize=True, subsampling="4:2:0")
    print("  %-40s %4dx%-4d %6.1f KB" % (name, im.width, im.height, os.path.getsize(p) / 1024))


def centre_crop(im):
    w, h = im.size
    th = round(w / RATIO)
    top = (h - th) // 2
    return im.crop((0, top, w, top + th))


def main():
    for d in (FINAL, GAL, TILES):
        os.makedirs(d, exist_ok=True)
    print("fabric")
    for c in ("black", "hot-fudge"):
        im = centre_crop(Image.open(os.path.join(RAW, "celeste-ultrasculpt-fabric-%s.png" % c)).convert("RGB"))
        im.save(os.path.join(FINAL, "celeste-ultrasculpt-fabric-%s.png" % c), optimize=True)
        jpg(im, "clx-pack-us-fabric-%s.jpg" % c)
    print("Custom Pack bags")
    for n in ("3", "6"):
        im, (gt, gb) = custom_crop(Image.open(os.path.join(RAW, "celeste-ultrasculpt-custom-pack-%s.png" % n)).convert("RGB"))
        im.save(os.path.join(FINAL, "celeste-ultrasculpt-custom-pack-%s.png" % n), optimize=True)
        jpg(im, "clx-pack-us-hero-custom%s.jpg" % n, 85)
        q, size = save_jpeg(im, os.path.join(TILES, "clx-pack-us-custom%s.jpg" % n))
        print("  %-40s  600x696  q%d %6.1f KB  (bag %.1f%%-%.1f%% of the height)" % ("tile clx-pack-us-custom%s.jpg" % n, q, size / 1024, gt * 100, gb * 100))
    print("single photos")
    im = Image.open(os.path.join(RAW, "celeste-ultrasculpt-onmodel-front-dawn-brown.png")).convert("RGB")
    if abs(im.width / im.height - RATIO) > 0.005:
        raise SystemExit("Dawn Brown front ratio %.4f is off the store's %.4f by > 0.005 - crop it first" % (im.width / im.height, RATIO))
    jpg(im, "clx-pack-us-dawn-brown-front.jpg")
    for kind in ("full", "side"):
        jpg(Image.open(os.path.join(ROOT, "outputs", "p4", "local", "celeste-ultrasculpt-onmodel-%s-dawn-brown.png" % kind)), "clx-pack-us-dawn-brown-%s.jpg" % kind)
    jpg(Image.open(os.path.join(BLACK, "01_Black.png")), "clx-pack-us-black-side.jpg")


if __name__ == "__main__":
    main()
