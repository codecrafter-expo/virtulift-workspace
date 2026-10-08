"""Round-2 numbers: TC vs Celeste per state and viewport, from audit/data/r2visual/<site>_<vp>.json.
Prints side-by-side metrics and writes audit/data/r2visual/summary_<vp>.json. Also the tier-card ink bands (PIL).

    python r2v_analyze.py m [us|sc]
"""
import json, os, sys, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(AUDIT, "data", "r2visual")
SHOTS = os.path.join(AUDIT, "shots", "r2visual")
VP = sys.argv[1] if len(sys.argv) > 1 else "m"
CL = sys.argv[2] if len(sys.argv) > 2 else "us"
DPR = 1 if VP == "d" else 2


def load(site):
    p = os.path.join(DATA, "%s_%s.json" % (site, VP))
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


D = {s: load(s) for s in ("tc1", "tc3", "tc6", CL)}


def st(site, state):
    d = D.get(site)
    return (d or {}).get("states", {}).get(state) or {}


def g(s, sect, key, i=0):
    v = (s.get(sect) or {}).get(key) if isinstance(s.get(sect), dict) else None
    if isinstance(v, list):
        v = v[i] if len(v) > i else None
    return v


def r(v):
    return v["r"] if v else None


def f(v, *props):
    if not v:
        return None
    return " / ".join(str(v.get(p)) for p in props)


ROWS = []


def row(label, tcv, clv, note=""):
    ROWS.append((label, tcv, clv, note))


def px(s):
    try:
        return float(str(s).replace("px", ""))
    except Exception:
        return None


def tiers(tcs, state):
    t, c = st(tcs, state), st(CL, state)
    if not t or not c:
        return
    for k in ("qtyLine",):
        row(state + " " + k + " fs/fw/lh/ls/color", f(g(t, "top", k), "fontSize", "fontWeight", "lineHeight", "letterSpacing", "color"), f(g(c, "top", k), "fontSize", "fontWeight", "lineHeight", "letterSpacing", "color"))
    for i in range(3):
        a, b = g(t, "top", "tier", i), g(c, "top", "tier", i)
        row("%s tier[%d] rect wxh" % (state, i), a and "%sx%s %s" % (a["r"][2], a["r"][3], a["t"]), b and "%sx%s %s" % (b["r"][2], b["r"][3], b["t"]))
        row("%s tier[%d] fs/fw/pad/border/radius/outline" % (state, i), f(a, "fontSize", "fontWeight", "paddingTop", "borderTopColor", "borderRadius", "outlineWidth", "outlineColor"), f(b, "fontSize", "fontWeight", "paddingTop", "borderTopColor", "borderRadius", "outlineWidth", "outlineColor"))
    for i in range(3):
        a, b = g(t, "top", "tierSmall", i), g(c, "top", "tierSmall", i)
        row("%s tier small[%d] fs/fw/color" % (state, i), f(a, "fontSize", "fontWeight", "color", "t"), f(b, "fontSize", "fontWeight", "color", "t"))
    row(state + " selected small weight (T-01)", f(g(t, "top", "tierSelSmall"), "fontWeight"), f(g(c, "top", "tierSelSmall"), "fontWeight"))
    a, b = g(t, "top", "badge"), g(c, "top", "badge")
    row(state + " badge rect / fs", a and "%s %s" % (a["r"], a["fontSize"]), b and "%s %s" % (b["r"], b["fontSize"]))
    if t.get("gap") or c.get("gap"):
        row(state + " gap above Quantity (T-02)", (t.get("gap") or {}).get("gapBlock"), (c.get("gap") or {}).get("gapBlock"), "block-to-block")
    # quantity label -> tiers row
    for s_, lab in ((t, "tc"), (c, "cl")):
        pass
    a1, a2 = g(t, "top", "qtyLine"), g(t, "top", "tierRow")
    b1, b2 = g(c, "top", "qtyLine"), g(c, "top", "tierRow")
    if a1 and a2 and b1 and b2:
        row(state + " Quantity line -> tier row gap", round(a2["r"][1] - a1["r"][1] - a1["r"][3], 1), round(b2["r"][1] - b1["r"][1] - b1["r"][3], 1))
    a1, a2 = g(t, "top", "tierRow"), g(t, "top", "heading")
    b1, b2 = g(c, "top", "tierRow"), g(c, "top", "heading")
    if a1 and a2 and b1 and b2:
        row(state + " tier row -> Colors heading gap", round(a2["r"][1] - a1["r"][1] - a1["r"][3], 1), round(b2["r"][1] - b1["r"][1] - b1["r"][3], 1))
    sing_t = [x for x in (g(t, "top", "tier", i) for i in range(3)) if x and x["t"].startswith("Singles")]
    sing_c = [x for x in (g(c, "top", "tier", i) for i in range(3)) if x and x["t"].startswith("Singles")]
    row(state + " Singles translate attr (T-10)", sing_t[0].get("translate") if sing_t else None, sing_c[0].get("translate") if sing_c else None)


def tiles(tcs, state):
    t, c = st(tcs, state), st(CL, state)
    if not t or not c:
        return
    for k in ("heading", "headStrong", "toggle"):
        row("%s %s text / fs/fw/ls/uo" % (state, k), f(g(t, "top", k), "t", "fontSize", "fontWeight", "letterSpacing", "textUnderlineOffset"), f(g(c, "top", k), "t", "fontSize", "fontWeight", "letterSpacing", "textUnderlineOffset"))
    for s_, lab in ((t, "tc"), (c, "cl")):
        pass
    def gap(s):
        a, b = g(s, "top", "headStrong"), g(s, "top", "toggle")
        return round(b["r"][0] - (a["r"][0] + a["r"][2]), 1) if a and b else None
    row(state + " strong -> toggle gap (T-05)", gap(t), gap(c))
    a, b = g(t, "top", "grid"), g(c, "top", "grid")
    row(state + " tile grid rect / columns", a and "%s | %s" % (a["r"], a["gridTemplateColumns"]), b and "%s | %s" % (b["r"], b["gridTemplateColumns"]))
    def n_vis(s, k):
        v = (s.get("top") or {}).get(k)
        return len(v) if isinstance(v, list) else None
    row(state + " visible tile wrappers (incl. custom)", n_vis(t, "tileWrap"), n_vis(c, "tileWrap"))
    a, b = g(t, "top", "tileWrap"), g(c, "top", "tileWrap")
    row(state + " tile wrapper wxh", a and a["r"][2:], b and b["r"][2:])
    a, b = g(t, "top", "tileBtn"), g(c, "top", "tileBtn")
    row(state + " tile button wxh / radius / outline", a and "%s %s %s %s" % (a["r"][2:], a["borderRadius"], a["outlineWidth"], a["outlineColor"]), b and "%s %s %s %s" % (b["r"][2:], b["borderRadius"], b["outlineWidth"], b["outlineColor"]))
    a, b = g(t, "top", "edit"), g(c, "top", "edit")
    row(state + " Customize bar h / fs / pad (T-04)", a and "%s %s %s %s" % (a["r"][3], a["fontSize"], a["paddingTop"], a["paddingLeft"]), b and "%s %s %s %s" % (b["r"][3], b["fontSize"], b["paddingTop"], b["paddingLeft"]))
    a, b = g(t, "top", "editIcon"), g(c, "top", "editIcon")
    row(state + " Customize icon fs / box", a and "%s %s %s" % (a["fontSize"], a["r"][2:], a["t"]), b and "%s %s %s" % (b["fontSize"], b["r"][2:], b["t"]))
    a, b = g(t, "top", "pill"), g(c, "top", "pill")
    row(state + " Top Seller pill wxh / fs / text (T-06)", a and "%s %s %r" % (a["r"][2:], a["fontSize"], a["t"]), b and "%s %s %r" % (b["r"][2:], b["fontSize"], b["t"]))
    a, b = g(t, "top", "plus"), g(c, "top", "plus")
    row(state + " + bar wxh", a and a["r"][2:], b and b["r"][2:])
    a, b = g(t, "top", "byoBtn"), g(c, "top", "byoBtn")
    row(state + " Custom Pack ground (T-07)", a and (a["backgroundColor"] + " " + a["backgroundImage"][:70]), b and (b["backgroundColor"] + " " + b["backgroundImage"][:70]))
    b2 = g(c, "top", "customLabel")
    if b and b2:
        row(state + " Custom Pack label fs/fw/color, % of tile width (T-08)", "TC baked: ~58%, bold, near-black", "%s %s %s %.0f%%" % (b2["fontSize"], b2["fontWeight"], b2["color"], 100 * b2["r"][2] / b["r"][2]))
    for k in ("edit", "toggle", "plus", "byoBtn"):
        a, b = g(t, "top", k), g(c, "top", k)
        row(state + " tap-highlight " + k + " (T-11)", a and a["tap"], b and b["tap"])


def swatches(tcs, state):
    t, c = st(tcs, state), st(CL, state)
    if not t or not c:
        return
    for k in ("heading", "headStrong"):
        row("%s %s" % (state, k), f(g(t, "top", k), "t", "fontSize", "fontWeight", "letterSpacing"), f(g(c, "top", k), "t", "fontSize", "fontWeight", "letterSpacing"))
    a, b = (t.get("top") or {}).get("sw"), (c.get("top") or {}).get("sw")
    row(state + " swatches visible / size", a and "%d %s" % (len(a), a[0]["r"][2:]), b and "%d %s" % (len(b), b[0]["r"][2:]))
    row(state + " swatch title attr (T-13)", a and a[0].get("title"), b and b[0].get("title"))
    a, b = g(t, "top", "swMore"), g(c, "top", "swMore")
    row(state + " More pill rect / fs / colours", a and "%s %s %s %s" % (a["r"][2:], a["fontSize"], a["backgroundColor"], a["color"]), b and "%s %s %s %s" % (b["r"][2:], b["fontSize"], b["backgroundColor"], b["color"]))


def bundle(tcs, state):
    t, c = st(tcs, state), st(CL, state)
    if not t or not c:
        return
    for k in ("bHead", "bTitle", "bCta", "bCount"):
        row("%s %s rect / fs/fw/lh/color" % (state, k), f(g(t, "bundle", k), "r", "fontSize", "fontWeight", "lineHeight", "color"), f(g(c, "bundle", k), "r", "fontSize", "fontWeight", "lineHeight", "color"))
    a, b = g(t, "bundle", "bArrowSvg"), g(c, "bundle", "bArrowSvg")
    row(state + " cta arrow svg box / transform (F15)", a and "%s %s" % (a["r"][2:], a["transform"]), b and "%s %s" % (b["r"][2:], b["transform"]))
    a, b = g(t, "bundle", "slots"), g(c, "bundle", "slots")
    row(state + " slots grid wxh / cols / gap (F20)", a and "%s | %s | %s" % (a["r"][2:], a["gridTemplateColumns"], a["gap"]), b and "%s | %s | %s" % (b["r"][2:], b["gridTemplateColumns"], b["gap"]))
    a, b = (t.get("bundle") or {}).get("slot"), (c.get("bundle") or {}).get("slot")
    row(state + " slot count / first wxh / last wxh", a and "%d %s %s" % (len(a), a[0]["r"][2:], a[-1]["r"][2:]), b and "%d %s %s" % (len(b), b[0]["r"][2:], b[-1]["r"][2:]))
    if a and b:
        row(state + " slot heights (all)", [x["r"][3] for x in a], [x["r"][3] for x in b])
    for k in ("slotFilled", "slotEmpty"):
        a, b = g(t, "bundle", k), g(c, "bundle", k)
        row("%s %s border / bg / radius" % (state, k), f(a, "borderTopWidth", "borderTopStyle", "borderTopColor", "backgroundColor", "borderRadius"), f(b, "borderTopWidth", "borderTopStyle", "borderTopColor", "backgroundColor", "borderRadius"))
    a, b = g(t, "bundle", "slotText"), g(c, "bundle", "slotText")
    row(state + " slot text fs/fw/pad (F17)", f(a, "fontSize", "fontWeight", "lineHeight", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "t"), f(b, "fontSize", "fontWeight", "lineHeight", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft", "t"))
    a, b = g(t, "bundle", "slotImg"), g(c, "bundle", "slotImg")
    row(state + " slot img wxh / object-position (F18)", a and "%s %s %s" % (a["r"][2:], a["objectPosition"], a["objectFit"]), b and "%s %s %s" % (b["r"][2:], b["objectPosition"], b["objectFit"]))
    a, b = g(t, "bundle", "slotPlus"), g(c, "bundle", "slotPlus")
    row(state + " empty-slot + fs/color", f(a, "fontSize", "color"), f(b, "fontSize", "color"))
    def gaps(s):
        gr, bu, pr = g(s, "bundle", "grid"), g(s, "bundle", "bundle"), g(s, "bundle", "price")
        o = []
        if gr and bu:
            o.append(round(bu["r"][1] - gr["r"][1] - gr["r"][3], 1))
        if bu and pr:
            o.append(round(pr["r"][1] - bu["r"][1] - bu["r"][3], 1))
        return o
    row(state + " tiles->bundle, bundle->price gaps", gaps(t), gaps(c))


def popup(tcs, state):
    t, c = st(tcs, state), st(CL, state)
    if not t or not c:
        return
    a, b = g(t, "popup", "panel"), g(c, "popup", "panel")
    row(state + " panel rect / radius", a and "%s %s" % (a["r"], a["borderRadius"]), b and "%s %s" % (b["r"], b["borderRadius"]))
    a, b = g(t, "popup", "close"), g(c, "popup", "close")
    pa, pb = g(t, "popup", "panel"), g(c, "popup", "panel")
    if a and b and pa and pb:
        row(state + " close: right/top inset from panel, size", (round(pa["r"][0] + pa["r"][2] - a["r"][0] - a["r"][2], 1), round(a["r"][1] - pa["r"][1], 1), a["r"][2:]),
            (round(pb["r"][0] + pb["r"][2] - b["r"][0] - b["r"][2], 1), round(b["r"][1] - pb["r"][1], 1), b["r"][2:]))
    a, b = g(t, "popup", "closeSvg"), g(c, "popup", "closeSvg")
    row(state + " close svg box / stroke (F14)", a and "%s %s %s" % (a["r"][2:], a["strokeWidth"], a["stroke"]), b and "%s %s %s" % (b["r"][2:], b["strokeWidth"], b["stroke"]))
    ga, gb = t.get("gal") or {}, c.get("gal") or {}
    row(state + " gallery: n / strip / first slides / gap (F08)", "%s %s %s gap %s" % (ga.get("n"), ga.get("strip"), (ga.get("slides") or [])[:2], ga.get("gap")), "%s %s %s gap %s" % (gb.get("n"), gb.get("strip"), (gb.get("slides") or [])[:2], gb.get("gap")))
    row(state + " progress rect (F09)", ga.get("prog"), gb.get("prog"))
    a, b = g(t, "popup", "slide"), g(c, "popup", "slide")
    row(state + " slide bg / radius (F12)", a and "%s %s %s" % (a["backgroundColor"], a["backgroundImage"][:50], a["borderRadius"]), b and "%s %s %s" % (b["backgroundColor"], b["backgroundImage"][:50], b["borderRadius"]))
    a, b = (t.get("popup") or {}).get("arrow"), (c.get("popup") or {}).get("arrow")
    row(state + " arrows (F10)", a and [(x["r"], x["borderRadius"], x["backgroundColor"], x["borderTopColor"]) for x in a], b and [(x["r"], x["borderRadius"], x["backgroundColor"], x["borderTopColor"]) for x in b])
    a1, a2 = g(t, "popup", "optHead"), g(t, "popup", "sizeRow")
    b1, b2 = g(c, "popup", "optHead"), g(c, "popup", "sizeRow")
    row(state + " Size head h -> buttons gap (F04)", a1 and a2 and (a1["r"][3], round(a2["r"][1] - a1["r"][1] - a1["r"][3], 1)), b1 and b2 and (b1["r"][3], round(b2["r"][1] - b1["r"][1] - b1["r"][3], 1)))
    for k in ("sizeLabel", "sizeStrong", "guide", "colorHead", "colorStrong"):
        a, b = g(t, "popup", k), g(c, "popup", k)
        row("%s %s text/fs/fw/lh/ls/h" % (state, k), a and "%r %s %s %s %s h%s" % (a["t"], a["fontSize"], a["fontWeight"], a["lineHeight"], a["letterSpacing"], a["r"][3]), b and "%r %s %s %s %s h%s" % (b["t"], b["fontSize"], b["fontWeight"], b["lineHeight"], b["letterSpacing"], b["r"][3]))
    a, b = g(t, "popup", "guide"), g(c, "popup", "guide")
    row(state + " Size Guide top/position/nowrap (F05)", f(a, "position", "top", "whiteSpace", "textDecorationLine"), f(b, "position", "top", "whiteSpace", "textDecorationLine"))
    a, b = g(t, "popup", "chip"), g(c, "popup", "chip")
    row(state + " size chip wxh / lh / fw (TY-11)", a and "%s %s %s" % (a["r"][2:], a["lineHeight"], a["fontWeight"]), b and "%s %s %s" % (b["r"][2:], b["lineHeight"], b["fontWeight"]))
    a1, a2 = g(t, "popup", "sizeRow"), g(t, "popup", "colorHead")
    b1, b2 = g(c, "popup", "sizeRow"), g(c, "popup", "colorHead")
    row(state + " size buttons -> Color head gap", a1 and a2 and round(a2["r"][1] - a1["r"][1] - a1["r"][3], 1), b1 and b2 and round(b2["r"][1] - b1["r"][1] - b1["r"][3], 1))
    a1, a2 = g(t, "popup", "colorHead"), g(t, "popup", "pSwRow")
    b1, b2 = g(c, "popup", "colorHead"), g(c, "popup", "pSwRow")
    row(state + " Color head -> swatches gap", a1 and a2 and round(a2["r"][1] - a1["r"][1] - a1["r"][3], 1), b1 and b2 and round(b2["r"][1] - b1["r"][1] - b1["r"][3], 1))
    a1, a2 = g(t, "popup", "gallery"), g(t, "popup", "optHead")
    b1, b2 = g(c, "popup", "gallery"), g(c, "popup", "lenHead") or g(c, "popup", "optHead")
    row(state + " gallery -> first option head gap", a1 and a2 and round(a2["r"][1] - a1["r"][1] - a1["r"][3], 1), b1 and b2 and round(b2["r"][1] - b1["r"][1] - b1["r"][3], 1))
    a, b = g(t, "popup", "footer"), g(c, "popup", "footer")
    row(state + " footer h", a and a["r"][3], b and b["r"][3])
    a, b = g(t, "popup", "confirm"), g(c, "popup", "confirm")
    row(state + " CTA text / h / lh / tt / opacity (F01/F02)", a and "%r %s %s %s %s" % (a["t"], a["r"][3], a["lineHeight"], a["textTransform"], a["opacity"]), b and "%r %s %s %s %s" % (b["t"], b["r"][3], b["lineHeight"], b["textTransform"], b["opacity"]))
    a, b = g(t, "popup", "body"), g(c, "popup", "body")
    row(state + " body padding / scroll", a and "%s %s %s" % (a["paddingTop"], a["paddingLeft"], ga.get("bodyScroll")), b and "%s %s %s" % (b["paddingTop"], b["paddingLeft"], gb.get("bodyScroll")))


def tn_compare(tcs, state, roots):
    t, c = st(tcs, state), st(CL, state)
    for k in roots:
        a = ((t.get("tn") or {}).get(k) or []) if isinstance(t.get("tn"), dict) else []
        b = ((c.get("tn") or {}).get(k) or []) if isinstance(c.get("tn"), dict) else []
        bm = {x["txt"].lower(): x for x in b}
        for x in a:
            y = bm.get(x["txt"].lower())
            if y:
                d = round(100 * (y["w"] - x["w"]) / x["w"], 1) if x["w"] else None
                ROWS.append(("TEXT %s %-22s" % (k, x["txt"][:22]), "%s %s %s %s ls%s" % (x["w"], x["fs"], x["fw"], x["lh"], x["ls"]), "%s %s %s %s ls%s" % (y["w"], y["fs"], y["fw"], y["lh"], y["ls"]), "dW %s%%" % d))


def ink(prefix_tc, site_tc, state):
    """Ink bands (rows with dark, non-green pixels) inside each tier card, CSS px from the card top."""
    out = {}
    for site in (site_tc, CL):
        res = []
        for i in range(3):
            p = os.path.join(SHOTS, "%s_%s" % (site, VP), "%s-tier%d.png" % (state, i))
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert("RGB")
            W, Hh = im.size
            m = 2 * DPR
            rows = []
            px_ = im.load()
            for y in range(m, Hh - m):
                n = 0
                for x in range(m, W - m):
                    r_, g_, b_ = px_[x, y]
                    lum = 0.299 * r_ + 0.587 * g_ + 0.114 * b_
                    green = g_ > r_ + 35 and g_ > b_ + 35
                    if lum < 170 and not green:
                        n += 1
                rows.append(n > 0)
            bands, start = [], None
            for y, on in enumerate(rows):
                if on and start is None:
                    start = y
                if not on and start is not None:
                    bands.append([round((start + m) / DPR, 1), round((y + m) / DPR, 1)])
                    start = None
            if start is not None:
                bands.append([round((start + m) / DPR, 1), round((len(rows) + m) / DPR, 1)])
            res.append(bands)
        out[site] = res
    return out


def main():
    tiers("tc1", "singles"); tiers("tc3", "3pack"); tiers("tc6", "6pack")
    swatches("tc1", "singles"); swatches("tc1", "singles-more")
    tiles("tc3", "3pack"); tiles("tc6", "6pack"); tiles("tc3", "3pack-colors-open"); tiles("tc6", "6pack-colors-open")
    tiles("tc3", "3pack-plus"); tiles("tc6", "6pack-plus")
    for s in ("3pack-customize", "3pack-custompack", "3pack-customize-M", "6pack-customize", "6pack-custompack", "6pack-customize-M"):
        bundle("tc3" if s.startswith("3") else "tc6", s)
    for s in ("3pack-popup-edit-nosize", "3pack-popup-add-nosize", "3pack-popup-add-size", "3pack-popup-edit-size", "6pack-popup-edit-size", "6pack-popup-add-nosize"):
        popup("tc3" if s.startswith("3") else "tc6", s)
    tn_compare("tc3", "3pack", ["tiers", "colorsHead", "edit", "pill"])
    tn_compare("tc3", "3pack-customize-M", ["bHead", "slotText"])
    tn_compare("tc3", "3pack-popup-edit-nosize", ["pSizeHead", "pColorHead", "pConfirm", "pChips"])
    tn_compare("tc3", "3pack-popup-add-size", ["pConfirm"])
    inks = {s: ink(None, tcs, s) for s, tcs in (("singles", "tc1"), ("3pack", "tc3"), ("6pack", "tc6"))}
    w = max(len(x[0]) for x in ROWS) if ROWS else 40
    for lab, a, b, note in ROWS:
        print("%-*s | TC %s\n%-*s | CL %s %s" % (w, lab, a, w, "", b, ("  <" + note + ">") if note else ""))
    print("INK bands (CSS px from card top) per tier card [6-Pack, 3-Pack, Singles]:")
    for s, v in inks.items():
        print(" ", s, json.dumps(v))
    extra = {}
    for s in D:
        if D[s]:
            extra[s] = {k: D[s].get(k) for k in ("mono3", "lines6", "collapse_after_swap", "collapse_after_swap2", "progress", "gallery", "pending", "firstState", "errors")}
            extra[s]["animFrames"] = {k: {kk: vv for kk, vv in v.items() if kk != "frames"} for k, v in (D[s].get("animFrames") or {}).items()}
    print(json.dumps(extra, indent=1, ensure_ascii=False)[:6000])
    out = os.path.join(DATA, "summary_%s_%s.json" % (VP, CL))
    json.dump({"rows": ROWS, "ink": inks, "extra": extra}, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("saved", out)


if __name__ == "__main__":
    main()
