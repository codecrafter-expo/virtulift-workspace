"""Render every graphic overlay for the BP-tracker ad.

All output is original work rendered in code — no third-party image assets, no
Apple device IP. Caption geometry is scaled 1.5x from the measurements taken off
the reference ad at 720x1280.
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFont

PROJ = pathlib.Path(__file__).parent
GFX = PROJ / "gfx"
DEMO = GFX / "demo"
for d in (GFX, DEMO):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
FONTS = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\FacelessYT\style\fonts")

# measured off the reference: #FD4C4C bar, 80% width, top edge 9.5% down
RED = (253, 76, 76, 255)
MINT = (126, 232, 198, 255)
WHITE = (255, 255, 255, 255)


def font(name, size, weight):
    f = ImageFont.truetype(str(FONTS / name), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:                                    # noqa: BLE001
        pass
    return f


def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


# ---------------------------------------------------------------- red-bar caption
def red_bar(lines, out, top=183):
    """Hook / pivot style: white text on stacked #FD4C4C bars."""
    img = new()
    d = ImageDraw.Draw(img)
    f = font("Fredoka.ttf", 66, "Bold")
    pad_x, pad_y, gap = 26, 12, 6
    y = top
    for ln in lines:
        tw = text_w(d, ln, f)
        bw = tw + pad_x * 2
        x0 = (W - bw) // 2
        asc, desc = f.getmetrics()
        bh = asc + desc + pad_y * 2
        d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=14, fill=RED)
        d.text((x0 + pad_x, y + pad_y), ln, font=f, fill=WHITE)
        y += bh + gap
    img.save(out)


# ------------------------------------------------------------- outlined caption
def outlined(lines, out, baseline_from_bottom=261, size=112):
    """Risk-card style: heavy white text, thick black stroke."""
    img = new()
    d = ImageDraw.Draw(img)
    f = font("Fredoka.ttf", size, "Bold")
    asc, desc = f.getmetrics()
    lh = asc + desc + 8
    y = H - baseline_from_bottom - lh * len(lines) + desc
    for ln in lines:
        tw = text_w(d, ln, f)
        d.text(((W - tw) // 2, y), ln, font=f, fill=WHITE,
               stroke_width=13, stroke_fill=(0, 0, 0, 255))
        y += lh
    img.save(out)


# --------------------------------------------------------- crossed-out symptoms
def symptom_card(out):
    """The 'enemy' beat: hunting for symptoms, struck through."""
    img = new()
    d = ImageDraw.Draw(img)
    cw, ch = 760, 640
    x0, y0 = (W - cw) // 2, 620
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=34,
                        fill=(255, 255, 255, 240))
    ft = font("Fredoka.ttf", 46, "Bold")
    fi = font("Nunito.ttf", 42, "SemiBold")
    d.text((x0 + 44, y0 + 36), "LOOKING FOR:", font=ft, fill=(40, 44, 52, 255))
    items = ["Headache", "Dizziness", "Blurred vision",
             "Rapid heartbeat", "Nosebleeds"]
    y = y0 + 118
    for it in items:
        d.ellipse([x0 + 50, y + 14, x0 + 74, y + 38], outline=(150, 155, 165, 255), width=4)
        d.text((x0 + 96, y + 4), it, font=fi, fill=(60, 65, 75, 255))
        y += 88
    # heavy red X across the whole card
    for off in (-14, 0, 14):
        d.line([x0 + 46 + off, y0 + 40, x0 + cw - 46 + off, y0 + ch - 40],
               fill=RED, width=20)
        d.line([x0 + cw - 46 + off, y0 + 40, x0 + 46 + off, y0 + ch - 40],
               fill=RED, width=20)
    img.save(out)


# ------------------------------------------------------------------- app mockup
READINGS = [(138, 88), (132, 84), (141, 90), (129, 82),
            (136, 86), (134, 85), (131, 83)]
DAYS = ["M", "T", "W", "T", "F", "S", "S"]


def phone_frame(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=62, fill=(18, 20, 24, 255))
    d.rounded_rectangle([x + 10, y + 10, x + w - 10, y + h - 10],
                        radius=54, fill=(14, 17, 22, 255))


def demo_frame(progress, out):
    """progress 0..1 -> readout settles, then the 7-day chart draws in."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pw, ph = 660, 1180
    px, py = (W - pw) // 2, 300
    phone_frame(d, px, py, pw, ph)
    sx, sy, sw = px + 10, py + 10, pw - 20

    f_h = font("Fredoka.ttf", 40, "Bold")
    f_lbl = font("Nunito.ttf", 30, "Bold")
    f_big = font("Fredoka.ttf", 128, "Bold")
    f_unit = font("Nunito.ttf", 28, "SemiBold")
    f_day = font("Nunito.ttf", 26, "Bold")

    d.text((sx + 44, sy + 46), "BP Log", font=f_h, fill=WHITE)
    d.text((sx + 44, sy + 100), "Today", font=f_lbl, fill=(150, 158, 172, 255))

    # readout card — counts up over the first 25% then holds
    cx0, cy0, cw, ch = sx + 34, sy + 150, sw - 68, 330
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=30,
                        fill=(21, 25, 32, 255))
    settle = min(1.0, progress / 0.25)
    eased = 1 - (1 - settle) ** 3
    sysv = int(90 + (128 - 90) * eased)
    diav = int(60 + (82 - 60) * eased)
    pulse = int(55 + (74 - 55) * eased)

    d.text((cx0 + 40, cy0 + 30), "SYS", font=f_unit, fill=(150, 158, 172, 255))
    d.text((cx0 + 40, cy0 + 62), str(sysv), font=f_big, fill=MINT)
    d.text((cx0 + 260, cy0 + 30), "DIA", font=f_unit, fill=(150, 158, 172, 255))
    d.text((cx0 + 260, cy0 + 62), str(diav), font=f_big, fill=MINT)
    d.text((cx0 + 40, cy0 + 232), f"PULSE  {pulse} bpm", font=f_lbl,
           fill=(150, 158, 172, 255))
    d.text((cx0 + cw - 132, cy0 + 236), "mmHg", font=f_unit,
           fill=(110, 118, 132, 255))

    # 7-day trend — draws in over the back 70%
    gx0, gy0 = sx + 34, cy0 + ch + 56
    gw, gh = sw - 68, 360
    d.rounded_rectangle([gx0, gy0, gx0 + gw, gy0 + gh], radius=30,
                        fill=(21, 25, 32, 255))
    d.text((gx0 + 34, gy0 + 26), "Last 7 days", font=f_lbl,
           fill=(150, 158, 172, 255))

    plot_x0, plot_x1 = gx0 + 48, gx0 + gw - 48
    plot_y0, plot_y1 = gy0 + 86, gy0 + gh - 74
    lo, hi = 120, 148
    pts = []
    for i, (s, _) in enumerate(READINGS):
        fx = plot_x0 + (plot_x1 - plot_x0) * i / (len(READINGS) - 1)
        fy = plot_y1 - (plot_y1 - plot_y0) * (s - lo) / (hi - lo)
        pts.append((fx, fy))

    for gy in range(4):
        yy = plot_y0 + (plot_y1 - plot_y0) * gy / 3
        d.line([plot_x0, yy, plot_x1, yy], fill=(40, 46, 56, 255), width=2)

    reveal = max(0.0, min(1.0, (progress - 0.25) / 0.7))
    shown = reveal * (len(pts) - 1)
    full = int(math.floor(shown))
    if reveal > 0:
        path = pts[:full + 1]
        if full < len(pts) - 1:
            frac = shown - full
            ax, ay = pts[full]
            bx, by = pts[full + 1]
            path = path + [(ax + (bx - ax) * frac, ay + (by - ay) * frac)]
        if len(path) > 1:
            d.line(path, fill=MINT, width=7, joint="curve")
        for i, (fx, fy) in enumerate(pts[:full + 1]):
            d.ellipse([fx - 11, fy - 11, fx + 11, fy + 11], fill=MINT)
            d.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(21, 25, 32, 255))

    for i, dlbl in enumerate(DAYS):
        fx = plot_x0 + (plot_x1 - plot_x0) * i / (len(DAYS) - 1)
        col = (150, 158, 172, 255) if i <= full and reveal > 0 else (70, 76, 88, 255)
        tw = text_w(d, dlbl, f_day)
        d.text((fx - tw / 2, plot_y1 + 26), dlbl, font=f_day, fill=col)

    img.save(out)


# ----------------------------------------------------------------------- endcard
def endcard(out):
    img = new()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(10, 12, 16, 232))
    f1 = font("Fredoka.ttf", 104, "Bold")
    f2 = font("Nunito.ttf", 44, "SemiBold")
    for i, ln in enumerate(["Know your", "number."]):
        tw = text_w(d, ln, f1)
        d.text(((W - tw) // 2, 760 + i * 128), ln, font=f1, fill=WHITE)
    sub = "One reading a day. Show your doctor the trend."
    tw = text_w(d, sub, f2)
    d.text(((W - tw) // 2, 1044), sub, font=f2, fill=(170, 178, 192, 255))
    img.save(out)


CAPS_RED = {
    "hook": ["4 in 10 people with", "high blood pressure", "don't know it"],
    "pivot1": ["You won't feel", "a single one"],
    "pivot2": ["It has NO symptoms"],
}
CAPS_OUT = {
    "intro": ["What raises your risk"],
    "r1_age": ["Being over 45"],
    "r2_family": ["Family history"],
    "r3_salt": ["Too much salt"],
    "r4_weight": ["Extra weight"],
    "r5_sitting": ["Sitting all day"],
    "r6_alcohol": ["Heavy drinking"],
    "r7_smoking": ["Smoking"],
    "r8_stress": ["Constant stress"],
    "demo1": ["Use a real cuff"],
    "demo2": ["Log every reading"],
    "demo3": ["Show your doctor", "the trend"],
}

for k, v in CAPS_RED.items():
    red_bar(v, GFX / f"cap_{k}.png")
for k, v in CAPS_OUT.items():
    outlined(v, GFX / f"cap_{k}.png", size=104 if len(v[0]) > 15 else 116)

symptom_card(GFX / "symptoms_x.png")
endcard(GFX / "endcard.png")

FPS, SECS = 12, 12.0
n = int(FPS * SECS)
for i in range(n):
    demo_frame(i / (n - 1), DEMO / f"frame_{i:04d}.png")

print(f"captions: {len(CAPS_RED) + len(CAPS_OUT)}   demo frames: {n}   -> {GFX}")
