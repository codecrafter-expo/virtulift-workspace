"""Side-by-side composites: TC left, Celeste right, same scale, labelled.

    python sbs.py <state> <vp> <tc_png> <cl_png> [<tc_label> <cl_label>]
    python sbs.py --all            # build every pair listed in PAIRS from shots/popup
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "shots", "popup")
OUTDIR = os.path.join(ROOT, "popup")


def font(sz):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def compose(state, vp, left, right, llab, rlab, out=None, max_h=None):
    L, R = Image.open(left).convert("RGB"), Image.open(right).convert("RGB")
    # same scale: both shots come from the same viewport + DPR, so keep native pixels.
    # if a caller mixes DPRs, normalise the right one to the left's width ratio
    if max_h:
        for im in (L, R):
            pass
    gap, bar = 24, 56
    fs = font(26 if L.width > 500 else 20)
    W = L.width + R.width + gap * 3
    Hh = max(L.height, R.height) + bar + gap
    canvas = Image.new("RGB", (W, Hh), (245, 245, 245))
    d = ImageDraw.Draw(canvas)
    canvas.paste(L, (gap, bar))
    canvas.paste(R, (gap * 2 + L.width, bar))
    d.text((gap, 14), llab, fill=(20, 20, 20), font=fs)
    d.text((gap * 2 + L.width, 14), rlab, fill=(150, 30, 60), font=fs)
    # thin frame round each
    d.rectangle([gap - 1, bar - 1, gap + L.width, bar + L.height], outline=(200, 200, 200))
    d.rectangle([gap * 2 + L.width - 1, bar - 1, gap * 2 + L.width + R.width, bar + R.height], outline=(200, 200, 200))
    out = out or os.path.join(OUTDIR, "sbs_%s_%s.png" % (state, vp))
    canvas.save(out, optimize=True)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] != "--all":
        state, vp, l, r = a[:4]
        ll = a[4] if len(a) > 4 else "True Classic"
        rl = a[5] if len(a) > 5 else "Celeste"
        p = lambda x: x if os.path.isabs(x) else os.path.join(SHOTS, x)
        print(compose(state, vp, p(l), p(r), ll, rl))
