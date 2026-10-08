"""True Classic's DETAILS callout and fabric card, for the pack page's gallery (slot 3 and the last slot).

    python tools/callout_overlay.py details <front-details-base.png> <out.jpg>
    python tools/callout_overlay.py fabric  <fabric-photo.png>       <out.jpg>

Both render the words in a headless browser over the photo, with the widget's own font (Figtree, TC's Sk-Modernist
stand-in), on the store's photo shape (1024 x 1188 = 2414:2800). Every phrase is from the product's own copy
(descriptionHtml / custom.pdp_series_blocks / custom.pdp_materials_text, checked 2026-10-06); no outcome claims.

details  TC's "classic-crew-black--DETAILS": bold Title Case labels sitting on thin grey leader lines that end in a
         short tick at the label and run into the garment. The ghost legging (phase 3 P3-CAL-01) is scaled to 95%
         and centred so labels fit on both sides; the feature points are measured on that image (see POINTS).
fabric   TC's "4000_BLACK" fabric card: white line icons + white labels over the fabric, the composition below.
         The icons are drawn here (own artwork, not TC's).
"""
import base64, io, os, sys, asyncio
import numpy as np
from PIL import Image

W, H = 1024, 1188
FONT = "@font-face{font-family:'Pk Sans';font-weight:300 900;src:url(https://fonts.gstatic.com/s/figtree/v9/_Xms-HUzqDCFdgfMm4S9DQ.woff2) format('woff2')}"

# P3-CAL-01 (1024 x 1536): the garment spans x 188-515, y 252-1223; feature points in that image's pixels
SCALE = 0.95
POINTS = {
    "waist": (440, 330),     # front waistband, right half
    "pocket": (206, 505),    # the visible side pocket, left outer thigh
    "seam": (366, 445),      # smooth centre front just below the V seam
    "gusset": (362, 600),    # where the legs part
}
LABELS = [   # (text with <br>, point, side)
    ("Triple-Layer<br>High-Rise Waistband", "waist", "right"),
    ("No Front Seam", "seam", "right"),
    ("Double-Layered<br>Gusset", "gusset", "right"),
    ("Two Side<br>Pockets", "pocket", "left"),
]
FABRIC_ROWS = [("stretch", "Four-Way Stretch"), ("wick", "Sweat-Wicking"), ("air", "Breathable")]
COMPOSITION = ("68% Nylon", "32% Elastane")


def bg_of(a):
    return tuple(int(v) for v in np.median(np.concatenate([a[:12].reshape(-1, 3), a[-12:].reshape(-1, 3), a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)]), 0))


def b64(im):
    buf = io.BytesIO(); im.save(buf, "PNG"); return base64.b64encode(buf.getvalue()).decode()


def details(base):
    a = np.asarray(base.convert("RGB")).astype(int)
    bg = bg_of(a)
    m = np.abs(a - np.array(bg)).sum(-1) > 45
    ys, xs = np.where(m)
    gx0, gx1, gy0, gy1 = xs.min(), xs.max(), ys.min(), ys.max()
    crop = base.convert("RGB").crop((gx0 - 8, gy0 - 8, gx1 + 9, gy1 + 9))
    crop = crop.resize((round(crop.width * SCALE), round(crop.height * SCALE)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), bg)
    ox = round((W - crop.width) / 2); oy = round((H - crop.height) / 2) - 10
    canvas.paste(crop, (ox, oy))
    P = {k: (ox + (x - gx0 + 8) * SCALE, oy + (y - gy0 + 8) * SCALE) for k, (x, y) in POINTS.items()}
    g_left, g_right = ox + 8 * SCALE, ox + crop.width - 8 * SCALE
    parts, lines = [], []
    for text, key, side in LABELS:
        px, py = P[key]
        nlines = text.count("<br>") + 1
        if side == "right":
            end = W - 46                         # the tick + the label's right edge
            lines.append((px, py, end, py)); lines.append((end, py, end, py - 14))
            parts.append('<div class="l r" style="right:%dpx;bottom:%dpx">%s</div>' % (W - end, H - py + 18, text))
        else:
            end = 46
            lines.append((end, py, px, py)); lines.append((end, py, end, py - 14))
            parts.append('<div class="l" style="left:%dpx;bottom:%dpx">%s</div>' % (end, H - py + 18, text))
    svg = "".join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % l for l in lines)
    page = """<!doctype html><html><head><meta charset="utf-8"><style>%s
html,body{margin:0;width:%dpx;height:%dpx;overflow:hidden}.c{position:relative;width:%dpx;height:%dpx}.c img{position:absolute;inset:0}
svg{position:absolute;inset:0}svg line{stroke:#5f5f5f;stroke-width:2;stroke-linecap:square}
.l{position:absolute;font:700 30px/1.2 'Pk Sans',sans-serif;letter-spacing:-.2px;color:#0c0a09;white-space:nowrap}.r{text-align:right}
</style></head><body><div class="c"><img src="data:image/png;base64,%s"><svg width="%d" height="%d">%s</svg>%s</div></body></html>""" % (
        FONT, W, H, W, H, b64(canvas), W, H, svg, "".join(parts))
    return page


ICONS = {   # own line art, 96 x 96, white stroke
    "stretch": '<path d="M48 30v-20m0 0-8 8m8-8 8 8M48 66v20m0 0-8-8m8 8 8-8M30 48H10m0 0 8-8m-8 8 8 8M66 48h20m0 0-8-8m8 8-8 8"/><rect x="34" y="34" width="28" height="28" rx="3"/>',
    "wick": '<path d="M40 22c-9 13-15 22-15 30a15 15 0 0 0 30 0c0-8-6-17-15-30z"/><path d="M72 76V36m0 0-9 9m9-9 9 9"/>',
    "air": '<path d="M16 72h64"/><path d="M30 60c-6-8 6-14 0-22s6-14 0-20M48 60c-6-8 6-14 0-22s6-14 0-20M66 60c-6-8 6-14 0-22s6-14 0-20"/>',
}


def fabric(photo):
    im = photo.convert("RGB")
    th = round(im.width / (W / H))
    top = max(0, (im.height - th) // 2)
    im = im.crop((0, top, im.width, top + th)).resize((W, H), Image.LANCZOS) if im.width != W else im.crop((0, top, W, top + th))
    rows = "".join('<div class="row"><svg viewBox="0 0 96 96">%s</svg><b>%s</b></div>' % (ICONS[k], t) for k, t in FABRIC_ROWS)
    page = """<!doctype html><html><head><meta charset="utf-8"><style>%s
html,body{margin:0;width:%dpx;height:%dpx;overflow:hidden}.c{position:relative;width:%dpx;height:%dpx}.c img{position:absolute;inset:0}
.col{position:absolute;left:0;right:0;top:150px;display:flex;flex-direction:column;align-items:center;gap:58px;color:#fff;text-shadow:0 1px 10px rgba(0,0,0,.35)}
.row{display:flex;flex-direction:column;align-items:center;gap:20px}
.row svg{width:96px;height:96px;fill:none;stroke:#fff;stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 1px 6px rgba(0,0,0,.35))}
.row b{font:700 34px/1.15 'Pk Sans',sans-serif;letter-spacing:-.2px}
.comp{position:absolute;left:0;right:0;bottom:150px;text-align:center;color:#fff;font:700 38px/1.3 'Pk Sans',sans-serif;letter-spacing:.2px;text-shadow:0 1px 10px rgba(0,0,0,.35)}
</style></head><body><div class="c"><img src="data:image/png;base64,%s"><div class="col">%s</div><div class="comp">%s<br>%s</div></div></body></html>""" % (
        FONT, W, H, W, H, b64(im), rows, COMPOSITION[0], COMPOSITION[1])
    return page


async def render(page_html, out_png):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True)
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        await pg.set_content(page_html, wait_until="networkidle")
        await pg.evaluate("() => document.fonts.ready")
        if not await pg.evaluate("() => [...document.fonts].some(f => f.status === 'loaded')"):
            raise SystemExit("the web font did not load")
        await pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        await b.close()


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    mode, src, out = sys.argv[1:4]
    page = details(Image.open(src)) if mode == "details" else fabric(Image.open(src))
    png = os.path.splitext(out)[0] + ".png"
    asyncio.run(render(page, png))
    Image.open(png).convert("RGB").save(out, "JPEG", quality=88, progressive=True, optimize=True, subsampling="4:2:0")
    print("%s -> %s (%d KB)" % (mode, out, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
