"""Pad every gallery image to one aspect ratio so the theme's cover-crop is a no-op.

The PDP gallery sets --gallery-ratio to the most common ratio among the product's
media and cover-crops everything else into it, which is what cuts off heads/feet.
Padding (never cropping) to a single ratio makes the crop an identity operation,
so the whole figure is visible on mobile and desktop without clicking.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

TARGET = 0.75           # 3:4, the theme's own default --gallery-ratio
ROOT = Path(__file__).resolve().parent
BACKUP = ROOT / "pre_normalize_backup"

def bg_colour(im):
    """Studio backdrop colour, from the four corners."""
    a = np.asarray(im.convert("RGB")).astype(float)
    h, w, _ = a.shape
    k = max(8, min(h, w) // 40)
    corners = np.concatenate([
        a[:k, :k].reshape(-1, 3), a[:k, -k:].reshape(-1, 3),
        a[-k:, :k].reshape(-1, 3), a[-k:, -k:].reshape(-1, 3)])
    return tuple(int(v) for v in np.median(corners, axis=0))

def pad_to(im, target=TARGET):
    w, h = im.size
    cur = w / h
    if abs(cur - target) < 0.002:
        return im, "already"
    if cur > target:            # too wide -> add height
        nh = int(round(w / target)); nw = w
    else:                       # too tall -> add width
        nw = int(round(h * target)); nh = h
    canvas = Image.new("RGB", (nw, nh), bg_colour(im))
    canvas.paste(im.convert("RGB"), ((nw - w) // 2, (nh - h) // 2))
    return canvas, f"{w}x{h} -> {nw}x{nh}"

def main():
    q = json.loads((ROOT / "GEN_QUEUE.json").read_text(encoding="utf-8"))
    BACKUP.mkdir(exist_ok=True)
    changed = same = 0
    for x in q:
        for f in sorted(Path(x["out"]).glob("*.png")):
            rel = f.resolve().relative_to((ROOT / "celeste-branded").resolve())
            bak = BACKUP / rel
            bak.parent.mkdir(parents=True, exist_ok=True)
            if not bak.exists():
                import shutil; shutil.copy2(f, bak)
            im = Image.open(bak)          # always normalise from the pre-pad original
            out, note = pad_to(im)
            out.save(f)
            if note == "already": same += 1
            else: changed += 1
    print(f"padded {changed}, already correct {same}")
    from collections import Counter
    c = Counter()
    for x in q:
        for f in sorted(Path(x["out"]).glob("*.png")):
            w, h = Image.open(f).size; c[round(w / h, 3)] += 1
    print("ratios now:", dict(c))
    if len(c) == 1:
        print("PASS - single uniform ratio, cover-crop is now an identity operation")
    else:
        print("FAIL - still mixed")

main()
