"""Reference colours from Celeste's own photos: hand-placed thigh/hip boxes (verified on refs_rois.png),
garment-only pixels, outlier rejection, then a trimmed mean over the 35-90th L* percentile (drops seam shadows
and the shaded flanks; keeps the lit body) - the SAME sampler used on the generated leggings."""
import os, json, numpy as np
from PIL import Image, ImageDraw
import heroqc_lib as L

R = os.path.join(L.KIT, "refs", "celeste")
# boxes in original pixels (x0, y0, x1, y1); one or two per photo
FRONT_POSE = [(480, 400, 580, 690), (628, 400, 735, 690)]
ROIS = {
    "scrunch/black__front.png": [(466, 390, 562, 670), (610, 390, 712, 670)],
    "scrunch/blue-flower-gray__front.png": FRONT_POSE,
    "scrunch/carbon__front.png": FRONT_POSE,
    "scrunch/dawn-brown__front.png": FRONT_POSE,
    "scrunch/deep-woodland-green__front.jpg": FRONT_POSE,
    "scrunch/hot-fudge__front.png": FRONT_POSE,
    "scrunch/mood-indigo__front.png": FRONT_POSE,
    "scrunch/thick-earthy-brown__front.png": FRONT_POSE,
    "scrunch/volcanic-ash__front.png": FRONT_POSE,
    "ultrasculpt/almond-milk__front.png": [(420, 320, 560, 460), (425, 560, 520, 760)],
    "ultrasculpt/black__ghost.png": [(455, 330, 570, 700), (630, 330, 745, 700)],
    "ultrasculpt/buckskin__front.png": [(470, 380, 580, 700), (625, 380, 735, 700)],
    "ultrasculpt/carbon__front.png": [(470, 380, 580, 700), (625, 380, 735, 700)],
    "ultrasculpt/chocolate-torte__front.png": [(470, 380, 580, 700), (625, 380, 735, 700)],
    "ultrasculpt/dawn-brown__front.png": [(445, 330, 560, 600), (600, 520, 700, 700)],
    "ultrasculpt/deep-woodland-green__front.jpg": [(470, 380, 580, 700), (625, 380, 735, 700)],
    "ultrasculpt/deep-woodland-green__ghost.jpg": [(460, 330, 570, 700), (630, 330, 740, 700)],
    "ultrasculpt/hot-fudge__front.png": [(420, 320, 560, 460), (425, 560, 520, 760)],
    "ultrasculpt/mood-indigo__front.png": [(470, 380, 580, 700), (625, 380, 735, 700)],
    "ultrasculpt/thick-earthy-brown__front.png": [(470, 380, 580, 700), (625, 380, 735, 700)],
    "ultrasculpt/volcanic-ash__front.png": [(470, 380, 580, 700), (625, 380, 735, 700)],
}


def robust_colour(lab_px, lo=35, hi=90, reject=14.0):
    """lab_px: (N,3). Reject pixels > `reject` dE76 from the median, then trimmed mean over the lo-hi L* percentiles."""
    med = np.median(lab_px, 0)
    d = np.sqrt(((lab_px - med) ** 2).sum(-1))
    px = lab_px[d < reject] if (d < reject).sum() > 50 else lab_px
    Ls = px[:, 0]
    a, b = np.percentile(Ls, [lo, hi])
    sel = px[(Ls >= a) & (Ls <= b)]
    if len(sel) < 20:
        sel = px
    return sel.mean(0), {"n": int(len(sel)), "L_p10": float(np.percentile(Ls, 10)), "L_p50": float(np.percentile(Ls, 50)), "L_p90": float(np.percentile(Ls, 90))}


def ref_colour(rel):
    rgb = L.load_rgb(os.path.join(R, rel))
    lab = L.srgb_to_lab(rgb)
    px = np.concatenate([lab[y0:y1, x0:x1].reshape(-1, 3) for x0, y0, x1, y1 in ROIS[rel]])
    return robust_colour(px)


def swatch_colour(rel):
    im = Image.open(os.path.join(R, rel))
    a = np.asarray(im.convert("RGBA")).astype(float)
    c = a[10:70, 10:70].reshape(-1, 4)
    c = c[c[:, 3] > 250][:, :3]
    lab = L.srgb_to_lab(c)
    return np.median(lab, 0)


def all_refs():
    """{product: {colour_slug: {'front': lab, 'swatch': lab, 'ghost': lab}}}"""
    out = {}
    for prod in ("ultrasculpt", "scrunch"):
        for f in sorted(os.listdir(os.path.join(R, prod))):
            slug, kind = f.split("__"); kind = kind.split(".")[0]
            rel = prod + "/" + f
            if kind == "swatch":
                v = swatch_colour(rel); meta = {}
            else:
                v, meta = ref_colour(rel)
            out.setdefault(prod, {}).setdefault(slug, {})[kind] = {"lab": [round(float(x), 2) for x in v], "hex": "#%02X%02X%02X" % tuple(L.lab_to_srgb(v)), "file": "refs/celeste/" + rel, **meta}
    return out


def draw_rois(out_path):
    tiles = []
    for rel, boxes in ROIS.items():
        im = Image.open(os.path.join(R, rel)).convert("RGB")
        d = ImageDraw.Draw(im)
        for b in boxes:
            d.rectangle(b, outline=(255, 0, 0), width=6)
        im.thumbnail((300, 348))
        dd = ImageDraw.Draw(im); dd.text((4, 4), rel, fill=(255, 0, 0))
        tiles.append(im)
    cols = 7
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 300, rows * 350), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 300, (i // cols) * 350))
    sheet.save(out_path)


if __name__ == "__main__":
    draw_rois(os.path.join(L.HERE, "refs_rois.png"))
    refs = all_refs()
    for p, cs in refs.items():
        for c, kinds in cs.items():
            print(p, c, {k: (v["hex"], v["lab"]) for k, v in kinds.items()})
