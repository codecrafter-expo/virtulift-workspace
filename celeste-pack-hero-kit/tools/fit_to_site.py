"""Fit every image in outputs/raw/ to the shape of your existing product photos, into outputs/final/.

Measured 2026-10-06:
  - Your product photos are 2414 x 2800 (ratio 0.862): 202 of 235 on UltraSculpt, 148 of 178 on
    Sculpt Scrunch. The ChatGPT-made Black photos already live are 1164 x 1351 - the same shape.
  - Your theme DISPLAYS photos in 4:5 frames - the PDP gallery (aspect-ratio 358/448), product cards
    (4/5) and the pack tiles - with object-fit: cover, so ~3.6% is trimmed off each side of every
    photo. Thumbnails are square crops.

So each final image:
  1. has exactly your photos' shape, 2414:2800, made by trimming plain background from the top and
     bottom of the ChatGPT render (pure crop: no resampling, no upscaling, no "enhancement" - those
     looked worse live before);
  2. keeps the leggings inside the central 4:5 window, so the site's own display crop never cuts them;
  3. keeps the bottom ~15% empty, because the pack tile's "Customize" bar covers it;
  4. leaves ~17% empty background above the group (True Classic's headroom).
Then, by default, every final is downscaled (never upscaled) to the narrowest width in the batch so
all pack images have identical pixel dimensions.

Run from the kit root:
  python tools/fit_to_site.py               # crop + checks + uniform size
  python tools/fit_to_site.py --native      # keep each image's own width (still the same shape)
  python tools/fit_to_site.py --exact       # also resize to exactly 2414 x 2800 (UPSCALES - not
                                            #   recommended: softer, and it looked worse live before)

A kit for another product keeps its renders in its own folders, so it does not mix with the
UltraSculpt finals this script would otherwise re-crop. Point it at them:

  python tools/fit_to_site.py --raw outputs/plus/raw --final outputs/plus/final

Exits 1 if any image is flagged.
"""
import os, sys
from PIL import Image, ImageStat

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, FINAL = os.path.join(ROOT, "outputs", "raw"), os.path.join(ROOT, "outputs", "final")
STORE_W, STORE_H = 2414, 2800
RATIO = STORE_W / STORE_H          # 0.862 - your product photos
DISPLAY = 4 / 5                    # how the theme frames them (cover)
TOP_MARGIN = 0.17                  # headroom above the group, share of the final height
BOTTOM_CLEAR = 0.15                # Customize bar: keep this share of the bottom empty
SIDE_SAFETY = 0.02                 # extra margin inside the 4:5 window
DIFF = 16                          # a pixel this far from the background counts as garment


def background(im):
    w, h = im.size
    patches = [im.crop((0, 0, 24, 24)), im.crop((w - 24, 0, w, 24)), im.crop((0, h - 24, 24, h)), im.crop((w - 24, h - 24, w, h))]
    meds = [tuple(int(v) for v in ImageStat.Stat(p).median) for p in patches]
    return tuple(sorted(m[i] for m in meds)[1] for i in range(3))


def garment_box(im, bg):
    mask = Image.merge("RGB", [im.getchannel(i).point(lambda v, b=bg[i]: 255 if abs(v - b) > DIFF else 0) for i in range(3)])
    return mask.convert("L").point(lambda v: 255 if v else 0).getbbox()


def fit(im):
    """Crop to the store ratio. Returns (image, notes)."""
    w, h = im.size
    bg = background(im)
    box = garment_box(im, bg)
    notes = []
    if not box:
        return im, ["no garment found"], bg
    if box[0] <= 2 or box[1] <= 2 or box[2] >= w - 2 or box[3] >= h - 2:
        notes.append("garment touches an edge")
    target_h = round(w / RATIO)
    if h >= target_h:
        top = box[1] - round(target_h * TOP_MARGIN)
        top = max(0, min(top, h - target_h))
        if box[3] > top + target_h - round(target_h * BOTTOM_CLEAR):   # keep the Customize band clear
            top = max(0, min(h - target_h, box[3] - target_h + round(target_h * BOTTOM_CLEAR)))
        out, ox, oy = im.crop((0, top, w, top + target_h)), 0, top
    else:
        # wider than your photos: trim the sides instead, centred on the garments
        target_w = round(h * RATIO)
        cx = (box[0] + box[2]) // 2
        left = max(0, min(cx - target_w // 2, w - target_w))
        out, ox, oy = im.crop((left, 0, left + target_w, h)), left, 0
    fw, fh = out.size
    gb = (box[0] - ox, box[1] - oy, box[2] - ox, box[3] - oy)
    # checks against the final frame
    if gb[1] < 0 or gb[3] > fh:
        notes.append("garments cut by the crop - regenerate with more empty space above/below")
    if gb[3] > fh * (1 - BOTTOM_CLEAR):
        notes.append("garments reach into the bottom %d%% (Customize bar)" % round(BOTTOM_CLEAR * 100))
    win_w = fh * DISPLAY                                   # the 4:5 window the theme shows
    side = (fw - win_w) / 2 + fw * SIDE_SAFETY
    if gb[0] < side or gb[2] > fw - side:
        notes.append("garments outside the central 4:5 window - the site's display crop would cut them")
    if gb[1] < fh * 0.08:
        notes.append("too little headroom (<8%)")
    return out, notes, bg


def _opt(flag, default):
    """--flag <value>, resolved against the kit root. Defaults keep the historic behaviour."""
    if flag not in sys.argv:
        return default
    i = sys.argv.index(flag)
    if i + 1 >= len(sys.argv):
        raise SystemExit("fit_to_site: %s needs a directory" % flag)
    v = sys.argv[i + 1]
    return v if os.path.isabs(v) else os.path.join(ROOT, v)


def main():
    native = "--native" in sys.argv
    exact = "--exact" in sys.argv
    raw, final = _opt("--raw", RAW), _opt("--final", FINAL)
    rel = os.path.relpath(raw, ROOT).replace("\\", "/")
    os.makedirs(final, exist_ok=True)
    if not os.path.isdir(raw):
        print("%s does not exist - move the downloaded images there first." % rel); return 1
    files = sorted(f for f in os.listdir(raw) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
    if not files:
        print("%s/ is empty - move the downloaded images there first." % rel); return 1
    results = []
    for f in files:
        im = Image.open(os.path.join(raw, f)).convert("RGB")
        out, notes, bg = fit(im)
        results.append((f, im.size, out, notes, bg))
    if exact:
        target = (STORE_W, STORE_H)
    elif native:
        target = None
    else:
        minw = min(r[2].size[0] for r in results)
        target = (minw, round(minw / RATIO))
    flagged = 0
    for f, src, out, notes, bg in results:
        if target and out.size != target:
            if target[0] > out.size[0] and not exact:
                pass                                   # never upscale unless --exact
            else:
                out = out.resize(target, Image.LANCZOS)
        out.save(os.path.join(final, os.path.splitext(f)[0] + ".png"))
        flagged += bool(notes)
        print("%-52s %4dx%-4d -> %4dx%-4d (ratio %.3f) bg #%02x%02x%02x%s" % (
            f, src[0], src[1], out.size[0], out.size[1], out.size[0] / out.size[1], *bg,
            (" | FLAG: " + "; ".join(notes)) if notes else ""))
    print("\n%d image(s) written to %s/ at your product photos' shape (2414:2800), %d flagged."
          % (len(results), os.path.relpath(final, ROOT).replace("\\", "/"), flagged))
    if exact:
        print("NOTE: --exact upscaled to 2414 x 2800; compare against the native files before uploading.")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
