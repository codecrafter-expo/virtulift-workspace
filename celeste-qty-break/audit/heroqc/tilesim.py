"""Widget tile simulation (clx-pack v3): the final image (kit fit_to_site crop, 2414:2800) shown in the tile button.
Button = 94% x 95% of a 4:5 cell (79.7 x 100.6 CSS px at a 390 viewport, 130.9 x 165.4 at 1440), radius 5px,
ground #dfe1df; image object-fit: cover, centred, translateY(-13px); white 'Customize' bar over the bottom 25px (390)
or 27px (1440) with a 1px #e6e7e9 border. Custom Pack tile: cover, no lift, no bar; live wordmark at ~13% and a bold
'Custom Pack' label at ~86% of the height. Rendered at 2x device pixels (4x supersampled)."""
from PIL import Image, ImageDraw, ImageFont

TILE = {"390": {"w": 79.7, "h": 100.6, "bar": 25.0, "fs": 12.0}, "1440": {"w": 130.9, "h": 165.4, "bar": 27.0, "fs": 13.0}}
LIFT = 13.0
DPR = 2
SS = 4
F_BOLD = "C:/Windows/Fonts/arialbd.ttf"
F_SYM = "C:/Windows/Fonts/seguisym.ttf"


def _font(path, px):
    try:
        return ImageFont.truetype(path, max(1, int(round(px))))
    except Exception:
        return ImageFont.load_default()


def render(img, vp, custom=False, live_text=True):
    t = TILE[vp]
    S = DPR * SS
    W, H = int(round(t["w"] * S)), int(round(t["h"] * S))
    canvas = Image.new("RGB", (W, H), "#dfe1df")
    iw, ih = img.size
    s = max(t["w"] / iw, t["h"] / ih)
    dw, dh = iw * s * S, ih * s * S
    ox = (W - dw) / 2
    oy = (H - dh) / 2 - (0 if custom else LIFT * S)
    canvas.paste(img.convert("RGB").resize((int(round(dw)), int(round(dh))), Image.LANCZOS), (int(round(ox)), int(round(oy))))
    d = ImageDraw.Draw(canvas)
    if not custom:
        bar = t["bar"] * S
        d.rectangle([0, H - bar, W, H], fill="white")
        d.rectangle([0, H - bar, S - 1, H], fill="#e6e7e9")
        d.rectangle([W - S, H - bar, W, H], fill="#e6e7e9")
        d.rectangle([0, H - S, W, H], fill="#e6e7e9")
        f_txt = _font(F_BOLD, t["fs"] * S)
        f_ico = _font(F_SYM, 14 * S)
        ico, txt = "\u270e", "Customize"
        wi = d.textlength(ico, font=f_ico)
        wt = d.textlength(txt, font=f_txt)
        gap = 3 * S
        x = (W - (wi + gap + wt)) / 2
        cy = H - bar / 2
        d.text((x, cy), ico, font=f_ico, fill="black", anchor="lm")
        d.text((x + wi + gap, cy), txt, font=f_txt, fill="black", anchor="lm")
    elif live_text:
        fb = _font(F_BOLD, max(6.0, 0.055 * t["w"]) * S)
        brand = "CELESTE L\u2019AMOUR"
        # letter-spacing .05em
        sp = 0.05 * max(6.0, 0.055 * t["w"]) * S
        wb = sum(d.textlength(ch, font=fb) for ch in brand) + sp * (len(brand) - 1)
        x = (W - wb) / 2
        for ch in brand:
            d.text((x, 0.13 * H), ch, font=fb, fill="#2b2b2b", anchor="lm"); x += d.textlength(ch, font=fb) + sp
        fl = _font(F_BOLD, 0.10 * t["w"] * S)
        d.text((W / 2, 0.86 * H), "Custom Pack", font=fl, fill="#0c0a09", anchor="mm")
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=5 * S, fill=255)
    out = Image.new("RGB", (W, H), "white")
    out.paste(canvas, (0, 0), mask)
    return out.resize((int(round(t["w"] * DPR)), int(round(t["h"] * DPR))), Image.LANCZOS)
