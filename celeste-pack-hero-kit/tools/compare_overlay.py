"""The pack page's Compare-pop-up picture: True Classic's "Your Tee. Your Length." layout, for 7/8 vs Full Length.

    python tools/compare_overlay.py <base.png> <out.jpg> [--png <out.png>]

<base.png> is a text-free picture of two leggings side by side on flat light grey: LEFT = 7/8 Length, RIGHT = Full
Length (phase 3 P3-LEN-01, or phase 5 P5-LEN-02). Each legging is measured (outline, waistband, both hems), scaled
so the Full Length one is as tall as TC's garments (541 px of 1222), and laid out on TC's 1200 x 1222 canvas at TC's
positions; then the words and the dashed hem lines are drawn in a headless browser with the widget's own fonts,
so nothing is ever misspelled and the numbers are the size chart's:
    headline   "Find Your Length."               DM Serif Display (TC sets its headline in a display serif)
    labels     "7/8 Length" / "25" Inseam"        Figtree 700 / 400 (the widget's stand-in for TC's Sk-Modernist)
               "Full Length" / "2" Longer"         (custom.pdp_size_chart_data: inseam 25" vs 27", every size)
    lines      dashed 16 / 9, 3 px, near-black, at each legging's MEASURED hem (TC's own pattern, measured)
The 7/8 line runs from the 7/8 legging to the edge of the Full Length one; the Full Length line runs under both (TC).
"""
import base64, io, os, sys, asyncio
import numpy as np
from PIL import Image

W, H = 1200, 1222
TOP, FULL_H = 377, 541             # TC: garments from y 377, 541 px tall
CX = (395, 805)                    # legging centres (TC's garments sit at ~370 / ~830; leggings are narrower)
HEADLINE = "Find Your Length."
LABELS = (("7/8 Length", "25” Inseam"), ("Full Length", "2” Longer"))


def measure(im):
    a = np.asarray(im.convert("RGB")).astype(int)
    h, w, _ = a.shape
    border = np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)])
    bg = np.median(border, 0)
    m = np.abs(a - bg).sum(-1) > 45
    cols = m.sum(0)
    gap = [x for x in range(w // 3, 2 * w // 3) if cols[x] == 0]
    if not gap:
        raise SystemExit("the two leggings touch - no empty column between them")
    split = gap[len(gap) // 2]
    out = []
    for x0, x1 in ((0, split), (split, w)):
        ys, xs = np.where(m[:, x0:x1]); xs = xs + x0
        cx = (xs.min() + xs.max()) / 2
        hems = (ys[xs < cx].max(), ys[xs >= cx].max())
        out.append(dict(x0=int(xs.min()), x1=int(xs.max()), top=int(ys.min()), hem=int(max(hems)), hems=[int(v) for v in hems]))
    return tuple(int(v) for v in bg), out


def compose(base):
    bg, (l, r) = measure(base)
    if r["hem"] <= l["hem"]:
        raise SystemExit("the right (Full Length) legging must end lower than the left (7/8) one")
    s = FULL_H / (r["hem"] - r["top"])
    canvas = Image.new("RGB", (W, H), bg)
    placed = []
    for g, cx in zip((l, r), CX):
        pad = 6
        crop = base.crop((g["x0"] - pad, g["top"] - pad, g["x1"] + pad + 1, g["hem"] + pad + 1)).convert("RGB")
        crop = crop.resize((round(crop.width * s), round(crop.height * s)), Image.LANCZOS)
        x = round(cx - crop.width / 2); y = round(TOP - pad * s)
        canvas.paste(crop, (x, y))
        placed.append(dict(x0=x + pad * s, x1=x + crop.width - pad * s, cx=cx, hem=y + crop.height - pad * s))
    return canvas, bg, placed


def html(canvas_png_b64, bg, placed):
    (l, r) = placed
    y1, y2 = round(l["hem"]) + 3, round(r["hem"]) + 3
    lines = (
        '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (round(l["x0"]), y1, round(r["x0"]) - 4, y1) +
        '<line x1="%d" y1="%d" x2="%d" y2="%d"/>' % (round(l["x0"]), y2, round(r["x1"]), y2))
    lab = "".join('<div class="lab" style="left:%dpx"><b>%s</b><span>%s</span></div>' % (p["cx"], a, b) for p, (a, b) in zip(placed, LABELS))
    return """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'Pk Serif';src:url(https://fonts.gstatic.com/s/dmserifdisplay/v17/-nFnOHM81r4j6k0gjAW3mujVU2B2G_Bx0g.woff2) format('woff2')}
@font-face{font-family:'Pk Sans';font-weight:300 900;src:url(https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4S9DQ.woff2) format('woff2')}
html,body{margin:0;width:%dpx;height:%dpx;overflow:hidden;background:rgb%s}
.c{position:relative;width:%dpx;height:%dpx}
.c img{position:absolute;inset:0;width:100%%;height:100%%}
h1{position:absolute;left:0;right:0;top:136px;margin:0;text-align:center;font:400 118px/1 'Pk Serif',serif;letter-spacing:-2.4px;color:#0c0a09}
svg{position:absolute;inset:0}
svg line{stroke:#030303;stroke-width:3;stroke-dasharray:16 9}
.lab{position:absolute;top:966px;transform:translateX(-50%%);text-align:center;color:#0c0a09;white-space:nowrap}
.lab b{display:block;font:700 48px/1.2 'Pk Sans',sans-serif;letter-spacing:-0.2px}
.lab span{display:block;margin-top:8px;font:400 31px/1.2 'Pk Sans',sans-serif}
</style></head><body><div class="c"><img src="data:image/png;base64,%s"><h1>%s</h1>
<svg width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>%s</div></body></html>""" % (
        W, H, str(bg), W, H, canvas_png_b64, HEADLINE, W, H, W, H, lines, lab)


async def render(page_html, out_png):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        await pg.set_content(page_html, wait_until="networkidle")
        await pg.evaluate("() => document.fonts.ready")
        ok = await pg.evaluate("() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family)")
        if not any("Serif" in f for f in ok) or not any("Sans" in f for f in ok):
            raise SystemExit("web fonts did not load: %s" % ok)
        await pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        await b.close()


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    base, out = sys.argv[1], sys.argv[2]
    png = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else os.path.splitext(out)[0] + ".png"
    canvas, bg, placed = compose(Image.open(base))
    buf = io.BytesIO(); canvas.save(buf, "PNG")
    asyncio.run(render(html(base64.b64encode(buf.getvalue()).decode(), bg, placed), png))
    Image.open(png).convert("RGB").save(out, "JPEG", quality=90, progressive=True, optimize=True, subsampling="4:2:0")
    print("bg %s | 7/8 hem y %.0f, Full hem y %.0f (step %.0f px) | -> %s (%d KB) + %s" % (
        bg, placed[0]["hem"], placed[1]["hem"], placed[1]["hem"] - placed[0]["hem"], out, os.path.getsize(out) // 1024, png))


if __name__ == "__main__":
    main()
