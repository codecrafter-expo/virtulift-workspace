"""Side-by-side composites for the tiers audit: TC left, Celeste right, same scale, labelled."""
import json, os
from PIL import Image, ImageDraw, ImageFont

AUD = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SH = os.path.join(AUD, "shots", "tiers")
DATA = os.path.join(AUD, "data", "tiers")
OUT = os.path.join(AUD, "tiers")


def font(px, bold=False):
    for f in (("segoeuib.ttf" if bold else "segoeui.ttf"), ("arialbd.ttf" if bold else "arial.ttf")):
        p = os.path.join("C:/Windows/Fonts", f)
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def load(name):
    p = os.path.join(SH, name + ".png")
    return Image.open(p).convert("RGB") if os.path.exists(p) else None


def panels(items, scale, title=None, gap=None, out=None):
    """items: list of (label, Image). Same scale: images are never resized relative to each other."""
    gap = gap or int(24 * scale)
    hdr = int(30 * scale)
    tfont, lfont = font(int(15 * scale), True), font(int(13 * scale), True)
    th = int(34 * scale) if title else 0
    W = sum(im.width for _, im in items) + gap * (len(items) + 1)
    Hh = max(im.height for _, im in items) + hdr + th + gap
    canvas = Image.new("RGB", (W, Hh), "white")
    d = ImageDraw.Draw(canvas)
    if title:
        d.text((gap, int(8 * scale)), title, fill=(20, 20, 20), font=tfont)
    x = gap
    for label, im in items:
        col = (165, 30, 30) if label.startswith("TC") else (30, 70, 150)
        d.rectangle([x, th, x + im.width, th + hdr - int(6 * scale)], fill=col)
        d.text((x + int(6 * scale), th + int(4 * scale)), label, fill="white", font=lfont)
        canvas.paste(im, (x, th + hdr))
        d.rectangle([x - 1, th + hdr - 1, x + im.width, th + hdr + im.height], outline=(200, 200, 200))
        x += im.width + gap
    path = os.path.join(OUT, out)
    canvas.save(path)
    return path


def state_sets():
    made = []
    for vp, sc in (("m", 2), ("d", 1), ("m375", 2)):
        for st, tc in (("t1", "tc1"), ("t3", "tc3"), ("t6", "tc6")):
            a = load("tc_%s_%s" % (tc, vp))
            if a is None:
                continue
            items = [("TC %s (%s selected)" % (tc, {"t1": "Singles", "t3": "3-Pack", "t6": "6-Pack"}[st]), a)]
            for site in ("us", "sc"):
                b = load("cl_%s_%s_%s" % (site, vp, st))
                if b is not None:
                    items.append(("Celeste %s - %s selected" % (site.upper(), {"t1": "Singles", "t3": "3-Pack", "t6": "6-Pack"}[st]), b))
            if len(items) > 1:
                made.append(panels(items, sc, "Tiers - %s - viewport %s (TC left, Celeste right, same scale)" % (st, vp), out="sbs_%s_%s.png" % (st, vp)))
    return made


def context(tc_key, cl_key, vp, scale, out):
    """Align both context strips on the 'Quantity:' line and draw guides with the measured gaps."""
    A = json.load(open(os.path.join(DATA, "tc_%s_%s.json" % (tc_key, vp)), encoding="utf-8"))
    site, st = cl_key.split("_")
    B = json.load(open(os.path.join(DATA, "cl_%s_%s_%s.json" % (site, vp, st)), encoding="utf-8"))
    ia, ib = load("tc_%s_%s_context" % (tc_key, vp)), load("cl_%s_%s_%s_context" % (site, vp, st))
    a_top = A["prev"]["rect"]["y"] - 6
    b_top = (B["pickRow"]["y"] - 30 if B.get("pickRow") else B["prev"]["rect"]["y"]) - 6
    ya = {"above": A["prevRow"]["b"], "qty": A["qtyLine"]["rect"]["y"], "tiers": A["buttons"]["rect"]["y"], "tiersb": A["buttons"]["rect"]["b"], "next": A["nextHead"]["rect"]["y"]}
    yb = {"above": B["prev"]["rect"]["b"], "qty": B["qtyLine"]["rect"]["y"], "tiers": B["buttons"]["rect"]["y"], "tiersb": B["buttons"]["rect"]["b"], "next": B["colorsLabel"]["rect"]["y"]}
    pa = {k: (v - a_top) * scale for k, v in ya.items()}
    pb = {k: (v - b_top) * scale for k, v in yb.items()}
    # crop Celeste so its "above" guide sits ~60px (css) above the Quantity line, like TC's strip
    crop_b = max(0, int(pb["above"] - 60 * scale))
    ib = ib.crop((0, crop_b, ib.width, ib.height))
    pb = {k: v - crop_b for k, v in pb.items()}
    crop_a = max(0, int(pa["above"] - 60 * scale))
    ia = ia.crop((0, crop_a, ia.width, ia.height))
    pa = {k: v - crop_a for k, v in pa.items()}
    # pad tops so the Quantity lines align
    off = int(pa["qty"] - pb["qty"])
    if off > 0:
        nb = Image.new("RGB", (ib.width, ib.height + off), "white"); nb.paste(ib, (0, off)); ib = nb; pb = {k: v + off for k, v in pb.items()}
    elif off < 0:
        na = Image.new("RGB", (ia.width, ia.height - off), "white"); na.paste(ia, (0, -off)); ia = na; pa = {k: v - off for k, v in pa.items()}
    lab = font(int(11 * scale), True)
    for im, p, y in ((ia, pa, ya), (ib, pb, yb)):
        d = ImageDraw.Draw(im)
        for k, colr in (("above", (220, 0, 120)), ("qty", (0, 140, 220)), ("tiers", (0, 160, 80)), ("tiersb", (0, 160, 80)), ("next", (230, 120, 0))):
            yy = int(p[k])
            d.line([(0, yy), (im.width, yy)], fill=colr, width=max(1, int(scale)))
        d.text((im.width - int(150 * scale), int(p["above"]) + 2), "gap %.0fpx" % (y["qty"] - y["above"]), fill=(220, 0, 120), font=lab)
        d.text((im.width - int(150 * scale), int(p["tiersb"]) + 2), "gap %.0fpx" % (y["next"] - y["tiersb"]), fill=(230, 120, 0), font=lab)
    return panels([("TC %s - block above -> Quantity -> Colors" % tc_key, ia), ("Celeste %s %s" % (site.upper(), st), ib)], scale,
                  "Vertical spacing, viewport %s: pink = last picker row bottom, blue = Quantity line top, green = tier row, orange = Colors heading" % vp, out=out)


def zoom_selected():
    """3x crops of the selected card: TC bold sub-line vs Celeste regular."""
    rows = []
    for tc, st, site, idx in (("tc3", "t3", "us", 1), ("tc6", "t6", "us", 0), ("tc1", "t1", "sc", 2)):
        A = json.load(open(os.path.join(DATA, "tc_%s_m.json" % tc), encoding="utf-8"))
        B = json.load(open(os.path.join(DATA, "cl_%s_m_%s.json" % (site, st)), encoding="utf-8"))
        ia, ib = load("tc_%s_m" % tc), load("cl_%s_m_%s" % (site, st))
        crops = []
        for D, im, pad in ((A, ia, 8), (B, ib, 8)):
            base = D["pps"]["rect"] if "pps" in D else D["qty"]["rect"]
            r = D["tiers"][idx]["label"]["rect"]
            x0, y0 = (r["x"] - base["x"] + pad - 4) * 2, (r["y"] - base["y"] + pad - 14) * 2
            c = im.crop((int(x0), int(y0), int(x0 + (r["w"] + 8) * 2), int(y0 + (r["h"] + 18) * 2)))
            crops.append(c.resize((c.width * 2, c.height * 2), Image.LANCZOS))
        rows.append(crops)
    W = max(r[0].width for r in rows) + max(r[1].width for r in rows) + 90
    Hh = sum(max(r[0].height, r[1].height) for r in rows) + 70 + 30 * len(rows)
    canvas = Image.new("RGB", (W, Hh), "white"); d = ImageDraw.Draw(canvas)
    d.text((20, 10), "Selected card, 4x (390px viewport): TC's sub-line inherits the 700 weight; Celeste forces 400", fill=(20, 20, 20), font=font(22, True))
    y = 60
    for (a, b), lbl in zip(rows, ("3-Pack selected", "6-Pack selected", "Singles selected")):
        d.text((20, y), "TC - " + lbl, fill=(165, 30, 30), font=font(18, True)); d.text((a.width + 60, y), "Celeste - " + lbl, fill=(30, 70, 150), font=font(18, True))
        canvas.paste(a, (20, y + 26)); canvas.paste(b, (a.width + 60, y + 26))
        y += max(a.height, b.height) + 40
    p = os.path.join(OUT, "sbs_selected_zoom_m.png"); canvas.save(p); return p


def interaction():
    items = []
    for lbl, name in (("TC hover (mouse over 6-Pack, held)", "tc_tc3_d_active6"), ("TC keyboard focus (Tab -> checked radio)", "tc_tc3_d_focus")):
        im = load(name)
        if im: items.append((lbl, im))
    for lbl, name in (("Celeste hover 3-Pack", "cl_us_d_hover3"), ("Celeste keyboard focus", "cl_us_d_focus")):
        im = load(name)
        if im: items.append((lbl, im))
    # stack vertically: two rows (TC row, Celeste row)
    sc = 1
    tfont, lfont = font(15, True), font(13, True)
    W = max(im.width for _, im in items) * 2 + 72
    rowsH = [max(items[0][1].height, items[1][1].height), max(items[2][1].height, items[3][1].height)]
    Hh = sum(rowsH) + 2 * 36 + 60
    canvas = Image.new("RGB", (W, Hh), "white"); d = ImageDraw.Draw(canvas)
    d.text((24, 8), "Interaction states, desktop 1440 (same scale)", fill=(20, 20, 20), font=tfont)
    y = 40
    for r in range(2):
        x = 24
        for lbl, im in items[2 * r: 2 * r + 2]:
            col = (165, 30, 30) if lbl.startswith("TC") else (30, 70, 150)
            d.text((x, y), lbl, fill=col, font=lfont)
            canvas.paste(im, (x, y + 20)); x += im.width + 24
        y += rowsH[r] + 36
    p = os.path.join(OUT, "sbs_interaction_d.png"); canvas.save(p)
    # loading (TC only - Celeste has nothing to load)
    ld = load("tc_tc1_m_loading0")
    cl = load("cl_us_m_t3")
    if ld and cl:
        panels([("TC: 3-Pack tapped from Singles - loading (fetch held)", ld), ("Celeste: same tap - switches instantly (final state)", cl)], 2,
               "Tier tap feedback, 390px", out="sbs_loading_m.png")
    return p


if __name__ == "__main__":
    for p in state_sets():
        print(p)
    print(context("tc3", "us_t3", "m", 2, "sbs_context_t3_m.png"))
    print(context("tc1", "us_t1", "d", 1, "sbs_context_t1_d.png"))
    print(context("tc6", "sc_t6", "m", 2, "sbs_context_t6_m_sc.png"))
    print(zoom_selected())
    print(interaction())
