"""Visual check of the reference sampler: photo with its boxes | measured colour | swatch file | prompt hex."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
import heroqc_lib as L, refs as R
PROMPT_HEX = {"almond-milk": "#D6D0BD", "black": "#000000", "blue-flower-gray": "#8A95A5", "buckskin": "#B68D4C", "carbon": "#263640",
              "chocolate-torte": "#392D2F", "dawn-brown": "#5C4033", "deep-woodland-green": "#334531", "hot-fudge": "#3E2723",
              "mood-indigo": "#42516B", "thick-earthy-brown": "#4E382A", "volcanic-ash": "#5C5C5A"}
refs = R.all_refs()
font = ImageFont.truetype("arial.ttf", 13)
rows = []
for prod, cs in refs.items():
    for slug, kinds in cs.items():
        rows.append((prod, slug, kinds))
W = 520; H = 190
sheet = Image.new("RGB", (2 * W, ((len(rows) + 1) // 2) * H), "white")
d = ImageDraw.Draw(sheet)
for i, (prod, slug, kinds) in enumerate(rows):
    x0, y0 = (i % 2) * W, (i // 2) * H
    k = "front" if "front" in kinds else ("ghost" if "ghost" in kinds else None)
    if k:
        rel = kinds[k]["file"].replace("refs/celeste/", "")
        im = Image.open(os.path.join(R.R, rel)).convert("RGB")
        dd = ImageDraw.Draw(im)
        for b in R.ROIS[rel]:
            dd.rectangle(b, outline=(255, 0, 0), width=8)
        im.thumbnail((150, 174)); sheet.paste(im, (x0 + 2, y0 + 14))
    d.text((x0 + 2, y0), prod + "/" + slug, fill="black", font=font)
    xx = x0 + 160
    for kind in ("front", "ghost", "swatch"):
        if kind in kinds:
            hx = kinds[kind]["hex"]
            d.rectangle([xx, y0 + 20, xx + 80, y0 + 120], fill=hx)
            d.text((xx, y0 + 124), kind, fill="black", font=font); d.text((xx, y0 + 140), hx, fill="black", font=font)
            xx += 88
    d.rectangle([xx, y0 + 20, xx + 80, y0 + 120], fill=PROMPT_HEX[slug]); d.text((xx, y0 + 124), "prompt", fill="black", font=font); d.text((xx, y0 + 140), PROMPT_HEX[slug], fill="black", font=font)
sheet.save("refs_check.png"); print(sheet.size)
for prod, slug, kinds in rows:
    print(prod, slug, {k: (v["hex"], v["lab"]) for k, v in kinds.items()})
