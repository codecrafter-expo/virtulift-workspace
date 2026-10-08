"""PIL composites: font comparison sheet + sbs_<state>_<vp>.png (TC left, Celeste right, same scale)."""
import os, glob, sys
from PIL import Image, ImageDraw, ImageFont

SH = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/shots/type"
OUT = r"C:/Users/keita/OneDrive/Desktop/celeste-qty-break/audit/type"
BL = os.path.join(SH, "blocks")


def font(sz):
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def label(img_w, text, sz=28, bg=(12, 10, 9), fg=(255, 255, 255)):
    im = Image.new("RGB", (img_w, sz + 24), bg)
    ImageDraw.Draw(im).text((14, 10), text, font=font(sz), fill=fg)
    return im


def vstack(ims, gap=16, bg=(255, 255, 255)):
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGB", (w, h), bg); y = 0
    for i in ims:
        out.paste(i, (0, y)); y += i.height + gap
    return out


def hstack(ims, gap=24, bg=(245, 245, 245)):
    h = max(i.height for i in ims); w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGB", (w, h), bg); x = 0
    for i in ims:
        out.paste(i, (x, 0)); x += i.width + gap
    return out


def font_sheet():
    cols = [("specimen_tc.png", "TC - Sk-Modernist (live)"), ("specimen_FigO.png", "#1 Figtree + @font-face overrides"),
            ("specimen_C_AlbertSans.png", "#2 Albert Sans"), ("specimen_C_DMSans.png", "#3 DM Sans (current stand-in)")]
    ims = []
    for f, t in cols:
        im = Image.open(os.path.join(SH, f)).convert("RGB")
        ims.append(vstack([label(im.width, t, 26), im], gap=0))
    sheet = hstack(ims)
    sheet.save(os.path.join(OUT, "font_comparison_sheet.png"))
    print("font sheet", sheet.size)


def blocks(prefix):
    import re
    fs = [f for f in glob.glob(os.path.join(BL, prefix + "_*.png")) if re.fullmatch(re.escape(prefix) + r"_\d+\.png", os.path.basename(f))]  # case-exact (Windows glob is not)
    fs = sorted(fs, key=lambda p: int(p.rsplit("_", 1)[1].split(".")[0]))
    return [Image.open(f).convert("RGB") for f in fs]


def sbs(state, vp, tc_prefix, cl_prefix, tc_title, cl_title):
    a, b = blocks(tc_prefix), blocks(cl_prefix)
    if not a or not b:
        print("skip", state, vp, len(a), len(b)); return
    A, B = vstack(a), vstack(b)
    sz = 26 if vp == "m" else 16
    A = vstack([label(max(A.width, 500), tc_title, sz), A], gap=8)
    B = vstack([label(max(B.width, 500), cl_title, sz), B], gap=8)
    out = hstack([A, B], gap=40)
    p = os.path.join(OUT, "sbs_%s_%s.png" % (state, vp)); out.save(p)
    print(p, out.size)


if __name__ == "__main__":
    font_sheet()
    for vp, px in (("m", "390px @2x"), ("d", "1440px")):
        sbs("singles", vp, "tc1_default_%s" % vp, "us_single_%s" % vp, "TC Singles (tc1) %s" % px, "Celeste Singles (us) %s" % px)
        sbs("3pack", vp, "tc3_default_%s" % vp, "us_t3_%s" % vp, "TC 3-Pack (tc3) %s" % px, "Celeste 3-Pack (us) %s" % px)
        sbs("6pack", vp, "tc6_default_%s" % vp, "us_t6_%s" % vp, "TC 6-Pack (tc6) %s" % px, "Celeste 6-Pack (us) %s" % px)
        sbs("bundle-M", vp, "tc3_customize_M_%s" % vp, "us_t3_customize_M_%s" % vp, "TC Customize, size M %s" % px, "Celeste Customize, size M %s" % px)
        sbs("popup-edit-M", vp, "tc3_popup_edit_M_%s" % vp, "us_popup_edit_M_%s" % vp, "TC popup (edit) %s" % px, "Celeste popup (edit) %s" % px)
