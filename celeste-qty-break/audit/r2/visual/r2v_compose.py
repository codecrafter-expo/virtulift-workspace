"""Side-by-side composites for round 2: TC left, Celeste right (UltraSculpt, then Sculpt Scrunch when captured).
Same scale: every capture is at its viewport's native device pixels (m / m375 at DPR 2, d at DPR 1), never resized,
except the animation-frame sheets, which are halved on both sides alike.

    python r2v_compose.py            -> audit/r2/visual/sbs_<state>_<vp>.png
"""
import os, sys, glob, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(os.path.dirname(HERE))
SHOTS = os.path.join(AUDIT, "shots", "r2visual")
OUTD = HERE

try:
    FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    FONT_S = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18)
except Exception:
    FONT = FONT_S = ImageFont.load_default()

NAMES = {"tc1": "True Classic (tc1, Singles page)", "tc3": "True Classic (tc3, 3-Pack page)", "tc6": "True Classic (tc6, 6-Pack page)",
         "us": "Celeste UltraSculpt (dev theme)", "sc": "Celeste Sculpt Scrunch (dev theme)"}
VPN = {"m": "390x844 @2x", "m375": "375x812 @2x", "d": "1440x900 @1x"}


def tc_for(state):
    if state.startswith("singles"):
        return "tc1"
    if state.startswith("6pack"):
        return "tc6"
    return "tc3"


def compose(items, out, title, scale=1.0):
    """items: [(path, label)], laid out left to right."""
    imgs = []
    for p, lab in items:
        if p and os.path.exists(p):
            im = Image.open(p).convert("RGB")
            if scale != 1.0:
                im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
            imgs.append((im, lab))
        else:
            imgs.append((None, lab + "  [not captured]"))
    gut, mar, th, lh = 28, 16, 40, 34
    widths = [im.width if im else 300 for im, _ in imgs]
    heights = [im.height if im else 60 for im, _ in imgs]
    W = sum(widths) + gut * (len(imgs) - 1) + 2 * mar
    Hh = th + lh + max(heights) + mar
    cv = Image.new("RGB", (W, Hh), (246, 246, 246))
    d = ImageDraw.Draw(cv)
    d.text((mar, 8), title, fill=(20, 20, 20), font=FONT)
    x = mar
    for (im, lab), w in zip(imgs, widths):
        d.text((x, th + 6), lab, fill=(60, 60, 60), font=FONT_S)
        if im:
            cv.paste(im, (x, th + lh))
            d.rectangle([x - 1, th + lh - 1, x + im.width, th + lh + im.height], outline=(200, 200, 200))
        x += w + gut
    cv.save(out)
    return out


def frames_sheet(state, vp, tc_site, cl_sites, out, title):
    """Rows = seeked frames (t = 0..600ms), columns = TC | Celeste ...; halved on all sides alike."""
    cols = [(tc_site, sorted(glob.glob(os.path.join(SHOTS, "%s_%s" % (tc_site, vp), state + "-f*.png"))))]
    for s in cl_sites:
        cols.append((s, sorted(glob.glob(os.path.join(SHOTS, "%s_%s" % (s, vp), state + "-f*.png")))))
    if not any(c[1] for c in cols):
        return None
    data = {}
    for s, _ in cols:
        p = os.path.join(AUDIT, "data", "r2visual", "%s_%s.json" % (s, vp))
        try:
            data[s] = json.load(open(p, encoding="utf-8")).get("animFrames", {}).get(state, {})
        except Exception:
            data[s] = {}
    sc = 0.5 if vp != "d" else 0.75
    rows = max(len(c[1]) for c in cols)
    ims = [[(Image.open(f).convert("RGB") if f else None) for f in c[1]] for c in cols]
    ims = [[im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS) for im in col] for col in ims]
    colw = [max([im.width for im in col] or [200]) for col in ims]
    rowh = [max([col[r].height for col in ims if r < len(col)] or [50]) for r in range(rows)]
    gut, mar, th, lh = 24, 16, 40, 30
    W = sum(colw) + gut * (len(cols) - 1) + 2 * mar + 90
    Hh = th + lh + sum(rowh) + 10 * rows + mar
    cv = Image.new("RGB", (W, Hh), (246, 246, 246))
    d = ImageDraw.Draw(cv)
    d.text((mar, 8), title, fill=(20, 20, 20), font=FONT)
    x0 = mar + 90
    x = x0
    for (s, _), w in zip(cols, colw):
        d.text((x, th + 4), NAMES.get(s, s), fill=(60, 60, 60), font=FONT_S)
        x += w + gut
    y = th + lh
    for r in range(rows):
        fr = None
        for s, _ in cols:
            f = (data.get(s) or {}).get("frames") or []
            if r < len(f):
                fr = f[r]
                break
        d.text((mar, y + 4), ("t=%sms" % fr["t"]) if fr else "", fill=(20, 20, 20), font=FONT_S)
        x = x0
        for ci, col in enumerate(ims):
            if r < len(col):
                cv.paste(col[r], (x, y))
                f = (data.get(cols[ci][0]) or {}).get("frames") or []
                if r < len(f):
                    d.text((x + 4, y + col[r].height - 22), "op %.2f" % float(f[r]["opacity"]), fill=(200, 0, 0), font=FONT_S)
            x += colw[ci] + gut
        y += rowh[r] + 10
    cv.save(out)
    return out


def main():
    made = []
    for vp in ("m", "m375", "d"):
        states = set()
        for site in ("us", "sc", "tc1", "tc3", "tc6"):
            for f in glob.glob(os.path.join(SHOTS, "%s_%s" % (site, vp), "*.png")):
                b = os.path.basename(f)[:-4]
                if "-f" in b and b.rsplit("-f", 1)[1].isdigit():
                    continue
                if b.endswith("-vp") or "-tier" in b and b.split("-tier")[-1].isdigit():
                    continue
                states.add(b)
        for st in sorted(states):
            tcs = tc_for(st)
            is_popup = "popup" in st
            suffix = "-vp" if (is_popup and vp != "d") else ""
            items = [(os.path.join(SHOTS, "%s_%s" % (tcs, vp), st + suffix + ".png"), NAMES[tcs])]
            for cl in ("us", "sc"):
                p = os.path.join(SHOTS, "%s_%s" % (cl, vp), st + suffix + ".png")
                if os.path.exists(p):
                    items.append((p, NAMES[cl]))
            if len(items) < 2 and not os.path.exists(items[0][0]):
                continue
            out = os.path.join(OUTD, "sbs_%s_%s.png" % (st, vp))
            compose(items, out, "%s  |  %s  |  TC left, Celeste right, same scale" % (st, VPN[vp]))
            made.append(out)
        # animation sheets
        for st, tcs in (("anim-tiers", None), ("3pack-anim-bundle", "tc3"), ("6pack-anim-bundle", "tc6")):
            if tcs is None:
                tcs = next((s for s in ("tc3", "tc6", "tc1") if glob.glob(os.path.join(SHOTS, "%s_%s" % (s, vp), "anim-tiers-f*.png"))), "tc3")
            cl = [s for s in ("us", "sc") if glob.glob(os.path.join(SHOTS, "%s_%s" % (s, vp), st + "-f*.png"))]
            out = os.path.join(OUTD, "sbs_%s_%s.png" % (st, vp))
            r = frames_sheet(st, vp, tcs, cl, out, "%s  |  %s  |  transition paused and seeked; TC left, Celeste right" % (st, VPN[vp]))
            if r:
                made.append(r)
    print("\n".join(os.path.basename(m) for m in made))
    print(len(made), "composites")


if __name__ == "__main__":
    main()
