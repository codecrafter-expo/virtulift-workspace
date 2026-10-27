"""Replace the brand word in a burned-in caption with a neutral one.

Inpainting the word removes the brand and leaves a smear that reads as damage -
the same objection as muting the audio. These captions sit directly on video,
so there is nothing behind them to recover and no fill will be invisible.

Re-typing the word is what an editor would do. The substitute is always a
demonstrative or an article - "these", "the" - so the sentence keeps its
meaning and makes no claim the creator did not: "sis when Halara leggings
dropped under $25" becomes "sis when these leggings dropped under $25".

Style is measured from the caption rather than assumed: the fill colour from
the brightest pixels of the word being replaced, the outline from the darkest,
and the point size from the actual height of its letters. A guessed size shows
up immediately next to the words left standing on either side.

Usage: capfix.py MASKS.json OUT.json   (writes the per-video substitute plan)
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {
    "arial_bold": "C:/Windows/Fonts/arialbd.ttf",
    "segoe_bold": "C:/Windows/Fonts/segoeuib.ttf",
    "segoe_black": "C:/Windows/Fonts/seguibl.ttf",
    "arial_black": "C:/Windows/Fonts/ariblk.ttf",
}

# vid -> (substitute, font key). Each substitute is no longer than the word it
# replaces, so it can be set at the caption's own size instead of shrunk to fit
# a hole that is too small for it.
SUBS = {
    "7572387961954749727": ("THESE", "arial_bold"),     # 22  ON HALARA TUMMY
    "7636036148225264910": ("These", "segoe_bold"),     # 23  Halara leggings without
    "7525637488191229215": ("Comfy", "arial_bold"),     # 24  styled standalone title
    "7575659858871979295": ("these", "segoe_bold"),     # 34  sis when Halara leggings
    "7573113474851589390": ("these", "segoe_bold"),     # 41  that the Halara leggings
    "7602633126048828685": ("GIRLS", "arial_black"),    # 54  RUNN!!! HALARA
}


def style_of(frame, box, line):
    """Fill and outline colour, measured against the caption's own background.

    Taking the brightest pixels as the fill fails wherever the caption sits on a
    bright plate - on the green card of #54 it returned the plate, and the word
    was then typed in the colour of the thing behind it. What separates a glyph
    from its surroundings is distance from the local background, not brightness.
    """
    x0, y0, x1, y1 = [int(v) for v in box]
    crop = frame[max(0, y0):y1, max(0, x0):x1].astype(np.float32)
    if crop.size == 0:
        return (255, 255, 255), (0, 0, 0), False
    # background = the strip of the line just outside the word
    lx0, ly0, lx1, ly1 = [int(v) for v in line]
    ring = []
    if x0 - lx0 > 6:
        ring.append(frame[max(0, y0):y1, max(0, lx0):x0 - 2])
    if lx1 - x1 > 6:
        ring.append(frame[max(0, y0):y1, x1 + 2:min(frame.shape[1], lx1)])
    bg = (np.median(np.concatenate([r.reshape(-1, 3) for r in ring if r.size], 0), axis=0)
          if any(r.size for r in ring) else np.median(crop.reshape(-1, 3), axis=0))
    d = np.linalg.norm(crop - bg[None, None, :], axis=2)
    thr = np.percentile(d, 85)
    core = crop[d >= thr]
    fill = tuple(int(v) for v in np.median(core, axis=0)) if len(core) else (255, 255, 255)
    g = cv2.cvtColor(frame[max(0, y0):y1, max(0, x0):x1], cv2.COLOR_BGR2GRAY)
    light = float(np.mean(fill)) > 127
    band = np.percentile(g, 8) if light else np.percentile(g, 92)
    sel = (g <= band) if light else (g >= band)
    outl = (tuple(int(v) for v in np.median(crop[sel], axis=0)) if sel.sum() > 8
            else (0, 0, 0) if light else (255, 255, 255))
    # only draw an outline if the original really had one distinct from the plate
    has_outline = float(np.linalg.norm(np.array(outl, float) - bg)) > 40
    return fill, outl, has_outline


def fit_font(path, text, box_w, box_h):
    """Largest size that still fits inside the hole the word left."""
    best = None
    for size in range(8, 220):
        f = ImageFont.truetype(path, size)
        bb = f.getbbox(text)
        if (bb[2] - bb[0]) > box_w or (bb[3] - bb[1]) > box_h:
            break
        best = (f, size)
    if best is None:
        return ImageFont.truetype(path, 8), 8
    return best


def draw_sub(frame, box, line, sub, fontpath, stroke_scale=0.11):
    """Inpaint the word away, then type the substitute in its place."""
    fill, outl, has_outline = style_of(frame, box, line)
    x0, y0, x1, y1 = [int(v) for v in box]
    m = np.zeros(frame.shape[:2], np.uint8)
    m[max(0, y0):y1, max(0, x0):x1] = 255
    base = cv2.inpaint(frame, m, 7, cv2.INPAINT_TELEA)

    bw, bh = (x1 - x0) - 6, (y1 - y0) - 6
    font, size = fit_font(fontpath, sub, bw, bh)
    img = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(img)
    sw = max(1, int(round(size * stroke_scale))) if has_outline else 0
    bb = font.getbbox(sub)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px = x0 + ((x1 - x0) - tw) // 2 - bb[0]
    py = y0 + ((y1 - y0) - th) // 2 - bb[1]
    d.text((px, py), sub, font=font,
           fill=(fill[2], fill[1], fill[0]),
           stroke_width=sw, stroke_fill=(outl[2], outl[1], outl[0]))
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), {
        "sub": sub, "font": os.path.basename(fontpath), "size": size,
        "fill_bgr": list(fill), "outline_bgr": list(outl),
        "stroke": sw, "outlined": bool(has_outline),
    }


if __name__ == "__main__":
    src = json.load(open(sys.argv[1]))
    out = {}
    for vid, lst in src.items():
        if vid not in SUBS:
            continue
        sub, fk = SUBS[vid]
        for m in lst:
            m2 = dict(m)
            m2["mode"] = "subtext"
            m2["sub"] = sub
            m2["font"] = FONTS[fk]
            m2["why"] = ("brand word retyped as a neutral demonstrative so the caption "
                         "keeps its sentence and makes no claim of its own")
            out.setdefault(vid, []).append(m2)
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    print("wrote %s  (%d video(s))" % (sys.argv[2], len(out)))
