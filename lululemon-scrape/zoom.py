"""Crop a region of an image and save it enlarged, for precise logo localisation.

  python zoom.py <image> <x0> <y0> <x1> <y1> [out.png]      # crop a box, 6x enlarged
  python zoom.py <image> band                                # auto: upper-garment strip, gridded
Grid overlay prints full-image pixel coordinates every 25px so you can read the
logo's bounding box directly off the enlarged crop.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

def gridded(im, x0, y0, x1, y1, scale, step=25):
    crop = im.crop((x0, y0, x1, y1))
    w, h = crop.size
    big = crop.resize((int(w * scale), int(h * scale)), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(big)
    for gx in range(((x0 + step - 1) // step) * step, x1, step):
        px = int((gx - x0) * scale)
        d.line([(px, 0), (px, big.height)], fill=(255, 0, 0), width=1)
        d.text((px + 2, 2), str(gx), fill=(255, 0, 0))
    for gy in range(((y0 + step - 1) // step) * step, y1, step):
        py = int((gy - y0) * scale)
        d.line([(0, py), (big.width, py)], fill=(0, 128, 255), width=1)
        d.text((2, py + 2), str(gy), fill=(0, 128, 255))
    return big

def main():
    p = Path(sys.argv[1]); im = Image.open(p).convert("RGB"); W, H = im.size
    if len(sys.argv) >= 3 and sys.argv[2] == "band":
        x0, y0, x1, y1 = int(.28 * W), int(.02 * H), int(.72 * W), int(.42 * H)
        scale = 3.0
        out = sys.argv[3] if len(sys.argv) > 3 else "zoom_band.png"
    else:
        x0, y0, x1, y1 = map(int, sys.argv[2:6])
        scale = 6.0
        out = sys.argv[6] if len(sys.argv) > 6 else "zoom_box.png"
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    big = gridded(im, x0, y0, x1, y1, scale)
    big.save(out)
    print(f"image {p.name} is {W}x{H}; cropped ({x0},{y0})-({x1},{y1}) at {scale}x -> {out}")
    print("Red vertical lines = X in FULL-image pixels. Blue horizontal lines = Y in FULL-image pixels.")

main()
