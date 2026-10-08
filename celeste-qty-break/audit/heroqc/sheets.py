"""Build audit/heroqc/tiles_sheet.png (simulated widget tiles at 390 and 1440, 2x, next to True Classic's own tiles at
the same size) and audit/heroqc/contact.png (every full render with its expected Celeste colours vs the measured
render colours underneath). Reads measure.json + qc.json; writes only into audit/heroqc/."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import heroqc_lib as L, tilesim as T, qc_measure as Q, refs as R

HERE = L.HERE
M = json.load(open(os.path.join(HERE, "measure.json")))
QC = json.load(open(os.path.join(HERE, "qc.json")))
VERD = {i["file"]: i for i in QC["images"]}
TCDIR = os.path.join(L.KIT, "refs", "true-classic")
BUILD_TILES = os.path.join(L.KIT, "outputs", "tiles")
VCOL = {"SHIP": (22, 128, 61), "SHIP-WITH-NOTE": (178, 110, 0), "REGENERATE": (190, 30, 30)}
F = lambda s, b=False: ImageFont.truetype("arialbd.ttf" if b else "arial.ttf", s)


def short(f):
    s = f.replace("celeste-", "").replace(".png", "").replace("ultrasculpt", "US").replace("scrunch", "SC")
    return s.replace("-pack", "").replace("3pack", "3pk").replace("6pack", "6pk")


def tc_img(name):
    im = Image.open(os.path.join(TCDIR, name))
    if im.mode == "RGBA":
        flat = Image.new("RGB", im.size, (255, 255, 255)); flat.paste(im, mask=im.split()[3]); im = flat
    return im.convert("RGB")


ROWS = [
    ("UltraSculpt 3-Pack", ["tc-3pack-top-seller.jpg", "tc-pants-3pack-cascade.jpg"],
     ["celeste-ultrasculpt-3pack-top-seller.png", "celeste-ultrasculpt-3pack-all-black.png", "celeste-ultrasculpt-3pack-core.png",
      "celeste-ultrasculpt-3pack-stealth.png", "celeste-ultrasculpt-3pack-classic.png", "celeste-ultrasculpt-3pack-earth.png"]),
    ("UltraSculpt 6-Pack", ["tc-6pack-the-staple.jpg", "tc-6pack-black-navy-white.jpg"],
     ["celeste-ultrasculpt-6pack-staple.png", "celeste-ultrasculpt-6pack-black-light.png", "celeste-ultrasculpt-6pack-black-light (1).png",
      "celeste-ultrasculpt-6pack-all-black.png", "celeste-ultrasculpt-6pack-classic.png", "celeste-ultrasculpt-6pack-earth.png"]),
    ("Sculpt Scrunch 3-Pack", ["tc-3pack-top-seller.jpg", "tc-pants-3pack-cascade.jpg"],
     ["celeste-scrunch-3pack-top-seller.png", "celeste-scrunch-3pack-all-black.png", "celeste-scrunch-3pack-core.png",
      "celeste-scrunch-3pack-stealth.png", "celeste-scrunch-3pack-classic.png", "celeste-scrunch-3pack-earth.png"]),
    ("Sculpt Scrunch 6-Pack", ["tc-6pack-the-staple.jpg", "tc-6pack-black-navy-white.jpg"],
     ["celeste-scrunch-6pack-staple.png", "celeste-scrunch-6pack-black-light.png", "celeste-scrunch-6pack-all-black.png",
      "celeste-scrunch-6pack-classic.png", "celeste-scrunch-6pack-earth.png"]),
    ("Custom Pack", ["tc-custom-pack-tile.png"],
     ["celeste-ultrasculpt-custom-pack.png", "celeste-scrunch-custom-pack.png", "BUILD:clx-pack-us-custom.jpg", "BUILD:clx-pack-sc-custom.jpg"]),
]


def tiles_sheet():
    finals = {}
    for nm, job in Q.all_items():
        out, *_ = Q.fit_crop(os.path.join(L.DL, nm))
        finals[nm] = out
    meas = {r["file"]: r for r in M["renders"]}
    sections = []
    for vp in ("390", "1440"):
        tw, th = int(round(T.TILE[vp]["w"] * T.DPR)), int(round(T.TILE[vp]["h"] * T.DPR))
        gap, cap, lab = 14, 52, 170
        rows = []
        for title, tcs, ours in ROWS:
            n = len(tcs) + len(ours)
            row = Image.new("RGB", (lab + n * (tw + gap) + 24, th + cap + 8), "white")
            d = ImageDraw.Draw(row)
            d.text((4, 6), title, fill="black", font=F(15, True))
            d.text((4, 26), "@%s viewport, 2x" % vp, fill=(90, 90, 90), font=F(13))
            x = lab
            for t in tcs:
                custom = "custom" in t
                im = T.render(tc_img(t), vp, custom=custom, live_text=False)
                row.paste(im, (x, 0))
                g = M["tc"][t]["tile"][vp]
                d.text((x, th + 3), "TC " + t.replace("tc-", "").replace(".jpg", "").replace(".png", ""), fill=(40, 40, 160), font=F(12, True))
                if not custom:
                    d.text((x, th + 18), "w%.0f%% h%.0f%% gap %.0fpx" % (g["width_pct"], g["height_pct"], g["gap_to_bar_css"]), fill=(40, 40, 160), font=F(12))
                x += tw + gap
            d.line([(x - gap // 2 + 2, 0), (x - gap // 2 + 2, th)], fill=(150, 150, 150), width=2)
            x += 12
            for f in ours:
                if f.startswith("BUILD:"):
                    src = Image.open(os.path.join(BUILD_TILES, f[6:])).convert("RGB")
                    im = T.render(src, vp, custom=True, live_text=True)
                    row.paste(im, (x, 0))
                    d.text((x, th + 3), "BUILD tile " + ("US" if "-us-" in f else "SC"), fill=(60, 60, 60), font=F(12, True))
                    d.text((x, th + 18), "(cross-check)", fill=(60, 60, 60), font=F(12))
                    x += tw + gap
                    continue
                custom = "custom" in f
                im = T.render(finals[f], vp, custom=custom, live_text=True)
                row.paste(im, (x, 0))
                g = meas[f]["tile"][vp]
                v = VERD[f]["verdict"]
                d.text((x, th + 3), short(f), fill="black", font=F(12, True))
                if custom:
                    d.text((x, th + 18), "bag %.0f-%.0fpx of %.0f" % (g["top_css"], g["bottom_css"], T.TILE[vp]["h"]), fill="black", font=F(12))
                else:
                    d.text((x, th + 18), "w%.0f%% h%.0f%% gap %.1fpx" % (g["width_pct"], g["height_pct"], g["gap_to_bar_css"]), fill="black", font=F(12))
                d.text((x, th + 33), v, fill=VCOL[v], font=F(12, True))
                x += tw + gap
            rows.append(row)
        W = max(r.width for r in rows)
        head = Image.new("RGB", (W, 40), "white")
        ImageDraw.Draw(head).text((4, 8), "Viewport %s: tile button %.1f x %.1f CSS px, image cover + translateY(-13px), Customize bar %dpx (Custom Pack: no lift/bar, live wordmark 13%% + label 86%%)" % (
            vp, T.TILE[vp]["w"], T.TILE[vp]["h"], T.TILE[vp]["bar"]), fill="black", font=F(16, True))
        sec = Image.new("RGB", (W, 40 + sum(r.height for r in rows)), "white")
        sec.paste(head, (0, 0)); y = 40
        for r in rows:
            sec.paste(r, (0, y)); y += r.height
        sections.append(sec)
    W = max(s.width for s in sections)
    title = Image.new("RGB", (W, 60), "white")
    dt = ImageDraw.Draw(title)
    dt.text((4, 6), "Celeste pack-hero QC - simulated clx-pack tiles (kit fit_to_site crop -> widget tile) vs True Classic's own tiles", fill="black", font=F(20, True))
    dt.text((4, 34), "TC standard: group 83-89% wide (shirts) / 71% (pants), 60-67% tall, ends ~5px above the bar at 390 (~14px at 1440). Verdict colours: green SHIP, amber SHIP-WITH-NOTE, red REGENERATE.", fill=(60, 60, 60), font=F(14))
    sheet = Image.new("RGB", (W, 60 + sum(s.height for s in sections) + 20), "white")
    sheet.paste(title, (0, 0)); y = 60
    for s in sections:
        sheet.paste(s, (0, y)); y += s.height + 10
    p = os.path.join(HERE, "tiles_sheet.png")
    sheet.save(p, optimize=True)
    return p, sheet.size


CUSTOM_BOXES = {"Black": (470, 560, 700, 650), "Mood Indigo": (470, 725, 700, 800), "Hot Fudge": (470, 835, 700, 905), "light": (470, 940, 700, 1015)}


def custom_layers(file, product):
    lab = L.srgb_to_lab(L.load_rgb(os.path.join(L.DL, file)))
    light = "Almond Milk" if product == "ultrasculpt" else "Blue Flower Gray"
    out = []
    for nm in (light, "Hot Fudge", "Mood Indigo", "Black"):               # bottom -> top, as the job lists them
        x0, y0, x1, y1 = CUSTOM_BOXES["light" if nm == light else nm]
        col, _ = R.robust_colour(lab[y0:y1, x0:x1].reshape(-1, 3))
        rr = M["refs"][product][Q.slug(nm)]
        prim = rr.get("front") or rr.get("ghost")
        out.append({"expected": nm, "hex": Q.hexs(col), "photo_hex": prim["hex"], "dE": float(L.de2000(col, prim["lab"]))})
    return out


def contact():
    order = [f for _, _, ours in ROWS for f in ours if not f.startswith("BUILD:")]
    meas = {r["file"]: r for r in M["renders"]}
    IW, IH = 400, 600
    SWH = 118
    cols = 5
    cells = []
    for f in order:
        r = meas[f]; v = VERD[f]["verdict"]
        cell = Image.new("RGB", (IW, IH + SWH + 46), "white")
        im = Image.open(os.path.join(L.DL, f)).convert("RGB").resize((IW, IH), Image.LANCZOS)
        cell.paste(im, (0, 0))
        d = ImageDraw.Draw(cell)
        # kit crop band (fit_to_site) as faint ticks on the left edge
        top = r["fit_to_site"]["crop_top"] * IH / 1536; bot = (r["fit_to_site"]["crop_top"] + 1188) * IH / 1536
        for yy in (top, bot):
            d.line([(0, yy), (14, yy)], fill=(200, 0, 0), width=2); d.line([(IW - 14, yy), (IW, yy)], fill=(200, 0, 0), width=2)
        legs = r.get("leggings")
        if legs:
            items = [{"expected": e["expected"], "hex": e["hex"], "photo_hex": e["photo_hex"], "dE": e["vs_photo"]["dE00"],
                      "sw": e.get("vs_swatch", {}).get("dE00") if e.get("vs_swatch") else None} for e in legs]
            lead = "back -> front"
        else:
            items = [dict(x, sw=None) for x in custom_layers(f, r["product"])]
            lead = "bottom -> top"
        n = len(items); sw = (IW - 8) // n
        y0 = IH + 4
        d.text((2, y0), "Celeste photo", fill=(80, 80, 80), font=F(11))
        d.text((2, y0 + 30), "render", fill=(80, 80, 80), font=F(11))
        for k, it in enumerate(items):
            x = 4 + k * sw
            d.rectangle([x + 70 * 0, y0 + 13, x + sw - 4, y0 + 29], fill=it["photo_hex"])
            d.rectangle([x, y0 + 43, x + sw - 4, y0 + 59], fill=it["hex"])
            d.text((x, y0 + 61), it["expected"][:13], fill="black", font=F(11))
            d.text((x, y0 + 75), "dE %.1f" % it["dE"], fill="black", font=F(11))
            if it["sw"] is not None:
                d.text((x, y0 + 88), "sw %.1f" % it["sw"], fill=(90, 90, 90), font=F(11))
        d.text((2, IH + SWH - 12), "%s  (%s)" % (short(f), lead), fill="black", font=F(13, True))
        d.text((2, IH + SWH + 6), v, fill=VCOL[v], font=F(14, True))
        cells.append(cell)
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (IW + 16) + 16, 56 + rows * (IH + SWH + 46 + 16)), "white")
    d = ImageDraw.Draw(sheet)
    d.text((16, 8), "Celeste pack heroes - full renders (1024x1536 shown at 400x600), expected Celeste photo colour vs measured render colour per legging", fill="black", font=F(18, True))
    d.text((16, 32), "dE = CIEDE2000 vs the Celeste photo (/ sw = vs the store swatch). Red ticks = kit fit_to_site crop (2414:2800).", fill=(70, 70, 70), font=F(14))
    for i, c in enumerate(cells):
        sheet.paste(c, (16 + (i % cols) * (IW + 16), 56 + (i // cols) * (IH + SWH + 46 + 16)))
    p = os.path.join(HERE, "contact.png")
    sheet.save(p, optimize=True)
    return p, sheet.size


if __name__ == "__main__":
    print(tiles_sheet())
    print(contact())
