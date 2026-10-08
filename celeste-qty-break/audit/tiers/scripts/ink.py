"""Ink (pixel) bounds of the tier text inside each card: is the text block placed the same on both sites?"""
import json, os, sys
from PIL import Image
AUD = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SH, DATA = os.path.join(AUD, "shots", "tiers"), os.path.join(AUD, "data", "tiers")

def ink_rows(img, box, thresh=170):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    px = img.load(); rows = []
    for y in range(y0, y1):
        dark = 0
        for x in range(x0, x1):
            r, g, b = px[x, y][:3]
            if min(r, g, b) < thresh or (r > 120 and g < 80 and b < 80):  # dark text, or the red sub-line
                dark += 1
        rows.append(dark)
    return rows

def bands(rows):
    out, on = [], None
    for i, v in enumerate(rows):
        if v and on is None: on = i
        if not v and on is not None: out.append((on, i)); on = None
    if on is not None: out.append((on, len(rows)))
    return out

def analyse(shot, data, container_key, dpr):
    D = json.load(open(os.path.join(DATA, data), encoding="utf-8"))
    img = Image.open(os.path.join(SH, shot)).convert("RGB")
    base = D[container_key]["rect"]
    res = []
    for t in D["tiers"]:
        r = t["label"]["rect"]
        # interior, skipping 3px of border/outline on every side and the badge zone at the top
        x0 = (r["x"] - base["x"] + 8 + 4) * dpr; x1 = (r["x"] - base["x"] + 8 + r["w"] - 4) * dpr
        y0 = (r["y"] - base["y"] + 8 + 3) * dpr; y1 = (r["y"] - base["y"] + 8 + r["h"] - 3) * dpr
        if t.get("badge"):
            y0 = max(y0, (t["badge"]["rect"]["b"] - base["y"] + 8 + 0.5) * dpr)
        rows = ink_rows(img, (x0, y0, x1, y1))
        b = [(a + y0, z + y0) for a, z in bands(rows)]
        # merge bands closer than 2 css px (glyph parts)
        m = []
        for a, z in b:
            if m and a - m[-1][1] < 2 * dpr: m[-1] = (m[-1][0], z)
            else: m.append((a, z))
        card_top = (r["y"] - base["y"] + 8) * dpr
        css = [(round((a - card_top) / dpr, 1), round((z - card_top) / dpr, 1)) for a, z in m]
        res.append({"tier": t["name"]["text"], "checked": t["checked"], "ink_bands_from_card_top_css": css})
    return res

pairs = [("tc_tc3_m.png", "tc_tc3_m.json", "pps", "cl_us_m_t3.png", "cl_us_m_t3.json", "qty", 2),
         ("tc_tc6_m.png", "tc_tc6_m.json", "pps", "cl_sc_m_t6.png", "cl_sc_m_t6.json", "qty", 2),
         ("tc_tc1_d.png", "tc_tc1_d.json", "pps", "cl_us_d_t1.png", "cl_us_d_t1.json", "qty", 1)]
out = []
for a, ad, ak, b, bd, bk, dpr in pairs:
    A, B = analyse(a, ad, ak, dpr), analyse(b, bd, bk, dpr)
    out.append({"tc": a, "cl": b, "TC": A, "CL": B})
    print("=====", a, "vs", b)
    for x, y in zip(A, B):
        print("  %-8s chk=%-5s TC %s | CL %s" % (x["tier"], x["checked"], x["ink_bands_from_card_top_css"], y["ink_bands_from_card_top_css"]))
json.dump(out, open(os.path.join(DATA, "ink_bands.json"), "w"), indent=1)
