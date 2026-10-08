"""Bring every gallery image to ONE exact pixel size: 1086x1448.

Two failures this replaces:
  - the old pad used a colour sampled from the four CORNERS. On tight crops the
    corners are skin, so it painted pink/beige bars down the sides.
  - padding to a common RATIO still left five different pixel SIZES, so the
    gallery rendered images at different scales.

Method per image:
  wider than target  -> cover-crop the width (the overflow is empty side backdrop)
  taller than target -> scale to the target height, then EXTEND the backdrop
                        sideways by replicating the outermost column, which on a
                        smooth studio sweep is seamless. No content is ever cut
                        and no flat fill is used.
Result: identical pixel dimensions everywhere, no bars, nothing clipped.

  python uniform_size.py            # apply
  python uniform_size.py --preview  # write before/after crops, change nothing
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
TARGET = (1086, 1448)
SRC = ROOT / "pre_normalize_backup"


def extend_sides(im, target_w):
    """Widen by replicating the outermost column outward - seamless on a studio sweep."""
    w, h = im.size
    if w >= target_w:
        return im
    total = target_w - w
    left_n, right_n = total // 2, total - total // 2
    a = np.asarray(im.convert("RGB"))
    out = np.empty((h, target_w, 3), dtype=a.dtype)
    out[:, left_n:left_n + w] = a
    if left_n:
        out[:, :left_n] = np.repeat(a[:, :1], left_n, axis=1)
    if right_n:
        out[:, left_n + w:] = np.repeat(a[:, -1:], right_n, axis=1)
    img = Image.fromarray(out)
    # feather the two seams so any faint column noise does not read as a line
    for x in (left_n, left_n + w):
        if 4 < x < target_w - 4:
            strip = img.crop((x - 6, 0, x + 6, h)).filter(ImageFilter.GaussianBlur(2.0))
            img.paste(strip, (x - 6, 0))
    return img


def fit(im, target=TARGET):
    tw, th = target
    w, h = im.size
    if w / h >= tw / th:
        # wider: scale to height, crop width (overflow is side backdrop)
        s = th / h
        big = im.convert("RGB").resize((int(round(w * s)), th), Image.LANCZOS)
        left = (big.width - tw) // 2
        return big.crop((left, 0, left + tw, th))
    # taller: scale to height, then extend the backdrop sideways - nothing cut
    s = th / h
    big = im.convert("RGB").resize((max(1, int(round(w * s))), th), Image.LANCZOS)
    return extend_sides(big, tw)


def main():
    preview = "--preview" in sys.argv
    q = json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))
    items = []
    for x in q:
        d = Path(x["out"])
        for f in sorted(d.glob("*.png")):
            bak = SRC / d.name / f.name
            if bak.exists():
                items.append((f, bak))
    exact = cropped = extended = 0
    samples = []
    for out, bak in items:
        im = Image.open(bak)
        if im.size == TARGET:
            exact += 1
        elif im.size[0] / im.size[1] >= TARGET[0] / TARGET[1]:
            cropped += 1
        else:
            extended += 1
        if not preview:
            fit(im).save(out)
        elif im.size != TARGET and len(samples) < 4:
            samples.append((out.name, im, fit(im)))
    print(f"target {TARGET[0]}x{TARGET[1]}  |  exact already: {exact}   width-cropped: {cropped}   backdrop-extended: {extended}")
    if preview:
        for n, b, a in samples:
            a.save(ROOT / "composite_verify" / f"UNIFORM_{n}")
            print(f"   {n:32} {b.size[0]}x{b.size[1]} -> {a.size[0]}x{a.size[1]}")
    else:
        from collections import Counter
        c = Counter(Image.open(o).size for o, _ in items)
        print("final sizes:", dict(c))
        print("PASS - one uniform size" if len(c) == 1 else "FAIL - still mixed")


main()
