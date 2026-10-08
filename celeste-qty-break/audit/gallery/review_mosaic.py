"""Scratchpad-only review mosaic: every unique pack/alternate image with its filename stem, grouped by
filename family, so roles/poses can be classified by eye. Output goes to the scratchpad."""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont
from thumbs import SCRATCH, RAW, key, norm

OUT = os.path.join(os.path.dirname(SCRATCH), "review")
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype("arial.ttf", 11)


def stem(src):
    return norm(src).split("/")[-1].rsplit(".", 1)[0]


def group(st):
    s = st.lower()
    m = re.search(r"large_ecomm_2025_(jun|feb)_(\d+)", s)
    if m:
        return "studio_%s_%s" % (m.group(1), m.group(2))
    if "details" in s:
        return "details"
    if "xxl" in s:
        return "xxl"
    if re.match(r"^(fabric_)?4000_[a-z]+$", s) or s.startswith("fabric_"):
        return "fabric_card"
    return "other"


def main():
    items = {}
    for fn in sorted(os.listdir(RAW)):
        if not fn.endswith(".js.json"):
            continue
        d = json.load(open(os.path.join(RAW, fn), encoding="utf-8"))
        for i, m in enumerate(d.get("media", [])):
            s = m.get("src")
            k = norm(s)
            if k not in items:
                items[k] = {"src": s, "stem": stem(s), "alt": m.get("alt") or "", "first": i == 0, "w": m.get("width"), "h": m.get("height"), "g": "hero" if i == 0 else group(stem(s))}
    groups = {}
    for it in items.values():
        groups.setdefault(it["g"], []).append(it)
    for g, lst in sorted(groups.items()):
        cols = 8
        cw, ch = 150, 230
        rows = (len(lst) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cw, rows * ch + 20), "white")
        dr = ImageDraw.Draw(sheet)
        dr.text((4, 3), "%s (%d)" % (g, len(lst)), fill="black", font=FONT)
        for n, it in enumerate(lst):
            x, y = (n % cols) * cw, 20 + (n // cols) * ch
            try:
                im = Image.open(os.path.join(SCRATCH, key(it["src"]) if os.path.exists(os.path.join(SCRATCH, key(it["src"]))) else key(it["src"]) + ".jpg")).convert("RGB")
                im.thumbnail((144, 180))
                sheet.paste(im, (x + 3, y))
            except Exception as e:
                dr.text((x + 4, y + 40), "ERR", fill="red", font=FONT)
            dr.text((x + 3, y + 182), it["stem"][-26:], fill="black", font=FONT)
            dr.text((x + 3, y + 195), it["alt"][:26], fill="#555", font=FONT)
            dr.text((x + 3, y + 208), "%sx%s" % (it["w"], it["h"]), fill="#555", font=FONT)
        sheet.save(os.path.join(OUT, "review_%s.png" % g))
        print(g, len(lst))


if __name__ == "__main__":
    main()
