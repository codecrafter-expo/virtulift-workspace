"""Side-by-side composites for the behaviour area: TC left, Celeste right, same (native) scale, labelled."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SH = os.path.join(HERE, "..", "shots", "behaviour")


def font(sz):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def sbs(left, right, out, ltxt, rtxt, note=""):
    a = Image.open(os.path.join(SH, left)).convert("RGB")
    b = Image.open(os.path.join(SH, right)).convert("RGB")
    scale = 2 if a.width > 500 or b.width > 500 else 1
    bar = 34 * scale
    gap = 24 * scale
    foot = (30 * scale) if note else 0
    W = a.width + b.width + gap * 3
    H = max(a.height, b.height) + bar + gap * 2 + foot
    im = Image.new("RGB", (W, H), (244, 244, 244))
    d = ImageDraw.Draw(im)
    f = font(15 * scale)
    x1, x2 = gap, gap * 2 + a.width
    d.rectangle([x1, gap, x1 + a.width, gap + bar - 4 * scale], fill=(22, 22, 24))
    d.rectangle([x2, gap, x2 + b.width, gap + bar - 4 * scale], fill=(36, 67, 23))
    d.text((x1 + 8 * scale, gap + 6 * scale), ltxt, fill="white", font=f)
    d.text((x2 + 8 * scale, gap + 6 * scale), rtxt, fill="white", font=f)
    im.paste(a, (x1, gap + bar))
    im.paste(b, (x2, gap + bar))
    if note:
        d.text((gap, H - foot + 4 * scale), note, fill=(60, 60, 60), font=font(13 * scale))
    p = os.path.join(HERE, out)
    im.save(p, optimize=True)
    return p


JOBS = [
    ("tc3_buy_nosize_m.png", "us_buy_nosize_m.png", "sbs_buy_nosize_m.png", "TC 3-Pack, no size: disabled, opacity .5", "Celeste: enabled, opacity 1, 'Select a Size'",
     "B1/B2: TC greys the button and only shakes the size picker on click; Celeste's is live and fires the theme toast."),
    ("tc3_buy_nosize_d.png", "us_buy_nosize_d.png", "sbs_buy_nosize_d.png", "TC no size (d)", "Celeste no size (d)", ""),
    ("tc3_mainsize_mixed_m.png", "us_mainsize_mixed_m.png", "sbs_mainsize_mixed_m.png", "TC slots M,L,M: 'Mixed Sizes', none picked", "Celeste slots M,L,M: picker still on M",
     "S1: TC syncMainSizeFromBundle; Celeste never reflects the bundle back into the size picker."),
    ("tc3_mainsize_mixed_d.png", "us_mainsize_mixed_d.png", "sbs_mainsize_mixed_d.png", "TC 'Mixed Sizes' (d)", "Celeste (d)", ""),
    ("tc6_partial_sizes_m.png", "us_partial_sizes_m.png", "sbs_customize_nosize_m.png", "TC Customize, no size; slot 1 -> L", "Celeste Customize, no size; slot 1 -> L",
     "Both: sizeless slots show colour only (Celeste adds length), count N/N, button disabled."),
    ("tc6_partial_sizes_d.png", "us_partial_sizes_d.png", "sbs_customize_nosize_d.png", "TC (d)", "Celeste (d)", ""),
    ("tc3_popup_edit_m.png", "us_popup_edit_m.png", "sbs_popup_edit_m.png", "TC popup (edit, size M)", "Celeste popup (edit, sizeless slot)",
     "Both: focus on X, body overflow hidden, .34s cubic-bezier(.32,0,.2,1) sheet; neither traps Tab."),
    ("tc3_popup_edit_d.png", "us_popup_edit_d.png", "sbs_popup_edit_d.png", "TC popup (d)", "Celeste popup (d)", ""),
    ("tc6_from3_m.png", "us_6_from3_m.png", "sbs_tier3to6_bundle_m.png", "TC 3 -> 6 with bundle open: 3 kept + 3 empty", "Celeste 3 -> 6: 3 kept + 3 empty", "T3: match."),
    ("tc3_custompack_m.png", "us_custompack_m.png", "sbs_custompack_m.png", "TC Custom Pack (0/3)", "Celeste Custom Pack (0/3)", "C2: match, but TC also scrolls the bundle to the viewport centre."),
    ("tc3_sizeguide_over_popup_m.png", "us_sizeguide_over_popup_m.png", "sbs_sizeguide_over_popup_m.png", "TC Size Guide over popup", "Celeste Size Guide over popup",
     "P6: both open the chart on top; one Escape closes both on both sites."),
    ("tc3_sizeguide_over_popup_d.png", "us_sizeguide_over_popup_d.png", "sbs_sizeguide_over_popup_d.png", "TC (d)", "Celeste (d)", ""),
    ("tc1_size_picker_m.png", "us_nosize_click_m.png", "sbs_nosize_click_m.png", "TC after click: picker shakes .3s, nothing else", "Celeste after click: alert + toast + scroll + focus",
     "B2: different no-size feedback."),
]

if __name__ == "__main__":
    for j in JOBS:
        try:
            print(sbs(*j))
        except Exception as e:
            print("skip", j[2], e)
