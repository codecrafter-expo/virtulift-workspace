"""Pack-tile derivatives for the Celeste clx-pack widget: outputs/final/ -> outputs/tiles/, plus a tile-size preview.

Run from the kit root, after fit_to_site.py:
  python tools/make_tiles.py                      # 24 JPEGs into outputs/tiles/
  python tools/make_tiles.py --sheet <png path>   # also the preview sheet at real tile size (2x)

Packs (22): outputs/final/<name>.png (fit_to_site's crop) downscaled to 600 x 696 (your 2414:2800 shape), JPEG q86,
progressive, optimised, 4:2:0, sRGB (untagged like the sources - the web default).
Custom Pack (2): the widget lays a LIVE wordmark over the photo at 13% height and the bold "Custom Pack" label at 86%
(True Classic bakes both into its picture). fit_to_site's 17% pack headroom would put the bag under the wordmark, so
these two are re-cropped from outputs/raw/ instead - a pure crop of the same pixels, no resampling before the 600 px
downscale - with the top of the bag at 22.5% (where TC's sits), which leaves the bag ending at ~75%.
Names: clx-pack-<us|sc>-<3pack|6pack>-<slug>.jpg and clx-pack-<us|sc>-custom.jpg. Never upscales.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit_to_site import background, garment_box, RATIO  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = os.path.join(ROOT, "outputs", "tiles")
W = 600
H = round(W / RATIO)          # 696
QUALITY = 86
MAX_BYTES = 120 * 1024
CUSTOM_TOP = 0.225            # top of the bag in the Custom Pack tile (TC: ~22%)
PROD = {"ultrasculpt": "us", "scrunch": "sc"}

# the live tile, measured on the dev theme at 390 px (audit/heroimg/measure_tiles.json)
TILE_W, TILE_H = 81.75, 102.19          # .clx-pk__tile (4:5)
BTN_W, BTN_H = 76.84, 97.08             # .clx-pk__tile-btn (94% x 95%), the box the photo covers (0.79)
LIFT, BAR, RADIUS = 13, 25, 5           # translateY(-13px) on packs only; Customize bar 25px; radius 5px
S = 2                                   # device pixel ratio of the preview
FONTS = "C:/Windows/Fonts/"


def tile_name(job):
    rest = os.path.splitext(os.path.basename(job["output"]))[0].split("-", 2)[2]   # 3pack-top-seller | custom-pack
    p = PROD[job["product"]]
    return "clx-pack-%s-custom.jpg" % p if rest == "custom-pack" else "clx-pack-%s-%s.jpg" % (p, rest)


def custom_crop(raw):
    w, h = raw.size
    th = round(w / RATIO)
    box = garment_box(raw, background(raw))
    top = max(0, min(box[1] - round(th * CUSTOM_TOP), h - th))
    return raw.crop((0, top, w, top + th)), ((box[1] - top) / th, (box[3] - top) / th)


def save_jpeg(im, path):
    im = im.convert("RGB")
    if im.width < W:
        raise SystemExit("%s is %d px wide - refusing to upscale to %d" % (path, im.width, W))
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    q = QUALITY
    while True:
        im.save(path, "JPEG", quality=q, progressive=True, optimize=True, subsampling="4:2:0")
        if os.path.getsize(path) <= MAX_BYTES or q <= 75:
            return q, os.path.getsize(path)
        q -= 2


def font(name, px):
    try:
        return ImageFont.truetype(FONTS + name, round(px * S))
    except OSError:
        return ImageFont.load_default()


def spaced(d, xy_centre, text, fnt, fill, tracking=0.0):
    """Draw text centred on xy_centre (x, y = middle of the cap height), with letter-spacing in px."""
    widths = [d.textlength(c, font=fnt) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = xy_centre[0] - total / 2
    for c, cw in zip(text, widths):
        d.text((x, xy_centre[1]), c, font=fnt, fill=fill, anchor="lm")
        x += cw + tracking


def tile(src, custom):
    """One tile as the widget draws it: cover into the button, packs lifted 13px under a 25px Customize bar;
    the Custom Pack photo unlifted, no bar, live wordmark at 13% and label at 86%."""
    cw, ch = round(TILE_W * S), round(TILE_H * S)
    bw, bh = round(BTN_W * S), round(BTN_H * S)
    cell = Image.new("RGB", (cw, ch), "white")
    btn = Image.new("RGB", (bw, bh), "#dfe1df")                      # --clx-img
    sc = max(bw / src.width, bh / src.height)                        # object-fit: cover
    im = src.resize((round(src.width * sc), round(src.height * sc)), Image.LANCZOS)
    btn.paste(im, ((bw - im.width) // 2, (bh - im.height) // 2 - (0 if custom else LIFT * S)))
    d = ImageDraw.Draw(btn)
    if custom:
        spaced(d, (bw / 2, bh * 0.13), "CELESTE L\u2019AMOUR", font("segoeuib.ttf", 6), "#2b2b2b", 0.05 * 6 * S)
        spaced(d, (bw / 2, bh * 0.86), "Custom Pack", font("segoeuib.ttf", 0.10 * BTN_W), "#0c0a09")
    else:
        top = bh - BAR * S
        d.rectangle((0, top, bw - 1, bh - 1), fill="white", outline="#e6e7e9", width=S)
        d.line((S, top, bw - 1 - S, top), fill="white", width=S)     # no top border
        f_txt, f_ico = font("segoeuib.ttf", 12), font("seguisym.ttf", 14)
        tw, iw, gap = d.textlength("Customize", font=f_txt), d.textlength("\u270E", font=f_ico), 3 * S
        x0 = (bw - (iw + gap + tw)) / 2
        d.text((x0, top + BAR * S / 2), "\u270E", font=f_ico, fill="black", anchor="lm")
        d.text((x0 + iw + gap, top + BAR * S / 2), "Customize", font=f_txt, fill="black", anchor="lm")
    mask = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), RADIUS * S, fill=255)
    cell.paste(btn, ((cw - bw) // 2, (ch - bh) // 2), mask)
    return cell


def sheet(rows, path):
    cw, ch = round(TILE_W * S), round(TILE_H * S)
    gap, cap, lab, pad = 2 * S, 26, 230, 24
    cols = max(len(r[1]) for r in rows)
    out = Image.new("RGB", (pad * 2 + lab + cols * (cw + gap), pad * 2 + 44 + len(rows) * (ch + cap + 22)), "white")
    d = ImageDraw.Draw(out)
    d.text((pad, pad), "clx-pack tile derivatives at real tile size (390 px viewport, DPR 2): tile %.2f x %.2f, "
           "photo box %.2f x %.2f cover, packs lifted %dpx under a %dpx Customize bar" % (TILE_W, TILE_H, BTN_W, BTN_H, LIFT, BAR),
           font=font("segoeui.ttf", 8), fill="#333")
    y = pad + 44
    for title, items in rows:
        d.text((pad, y + ch / 2), title, font=font("segoeuib.ttf", 9), fill="#111", anchor="lm")
        for i, (name, im, custom) in enumerate(items):
            x = pad + lab + i * (cw + gap)
            out.paste(tile(im, custom), (x, y))
            d.text((x + cw / 2, y + ch + 4), name.replace("clx-pack-", "").replace(".jpg", ""),
                   font=font("segoeui.ttf", 6.5), fill="#555", anchor="mt")
        y += ch + cap + 22
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return out.size


def main():
    jobs = [j for j in json.load(open(os.path.join(ROOT, "jobs.json"), encoding="utf-8"))["jobs"] if j.get("phase") == 1]
    os.makedirs(TILES, exist_ok=True)
    made, total = {}, 0
    for j in jobs:
        name = tile_name(j)
        custom = name.endswith("-custom.jpg")
        if custom:
            src, (gt, gb) = custom_crop(Image.open(os.path.join(ROOT, j["output"])).convert("RGB"))
            note = "re-cropped from raw: bag %.1f%%-%.1f%% of the height" % (gt * 100, gb * 100)
        else:
            src = Image.open(os.path.join(ROOT, j["final"])).convert("RGB")
            note = "from final %dx%d" % src.size
        q, size = save_jpeg(src, os.path.join(TILES, name))
        made[name] = (j, custom)
        total += size
        print("%-40s %dx%d  q%d  %6.1f KB  %s" % (name, W, H, q, size / 1024, note))
    print("\n%d files, %.1f KB total, largest %.1f KB (limit %d KB) -> %s" % (
        len(made), total / 1024, max(os.path.getsize(os.path.join(TILES, n)) for n in made) / 1024, MAX_BYTES // 1024, TILES))
    if "--sheet" in sys.argv:
        path = sys.argv[sys.argv.index("--sheet") + 1]
        rows = []
        for p, pk in (("us", "UltraSculpt"), ("sc", "Sculpt Scrunch")):
            for tier in ("3pack", "6pack"):
                packs = [n for n in made if n.startswith("clx-pack-%s-%s-" % (p, tier))]          # kit job order
                order = packs[:1] + ["clx-pack-%s-custom.jpg" % p] + packs[1:]                    # TC's grid order
                rows.append(("%s %s-Pack" % (pk, tier[0]),
                             [(n, Image.open(os.path.join(TILES, n)).convert("RGB"), n.endswith("-custom.jpg")) for n in order]))
        print("preview sheet %dx%d -> %s" % (sheet(rows, path) + (path,)))


if __name__ == "__main__":
    main()
