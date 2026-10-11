"""Make outputs/contact-sheet.png: every finished image with its intended colours as swatches
underneath, in back-to-front order - the quickest way to spot a wrong colour, a wrong order, or a
tile whose background tone doesn't match its neighbours.
Run from the kit root:  python tools/contact_sheet.py
Another product's kit keeps its own manifest and its own finals, so point it at them:
                        python tools/contact_sheet.py --jobs plus_jobs.json --out outputs/plus/contact-sheet.png
"""
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _opt(flag, default):
    """--flag <value>, resolved against the kit root. Defaults keep the historic behaviour."""
    if flag not in sys.argv:
        return default
    i = sys.argv.index(flag)
    if i + 1 >= len(sys.argv):
        raise SystemExit("contact_sheet: %s needs a value" % flag)
    v = sys.argv[i + 1]
    return v if os.path.isabs(v) else os.path.join(ROOT, v)


JOBS = _opt("--jobs", os.path.join(ROOT, "jobs.json"))
OUT = _opt("--out", os.path.join(ROOT, "outputs", "contact-sheet.png"))
jobs = json.load(open(JOBS, encoding="utf-8"))
HEX = {}
for p in ("ultrasculpt", "scrunch"):
    base = os.path.join(ROOT, "refs", "celeste", p)
# colour hexes live in the prompts; pull them from the job prompt text
import re
for j in jobs["jobs"]:
    for name, hx in re.findall(r"\d+\. ([^(\n]+?) \((#[0-9A-Fa-f]{6})\)", j["prompt"]):
        HEX[(j["product"], name.strip())] = hx
    for name, hx in re.findall(r"([A-Z][A-Za-z' ]+?) \((#[0-9A-Fa-f]{6})\)", j["prompt"]):
        HEX.setdefault((j["product"], name.strip()), hx)

done = [j for j in jobs["jobs"] if os.path.exists(os.path.join(ROOT, j["final"]))]
if not done:
    raise SystemExit("None of %s's 'final' paths exist yet - run tools/fit_to_site.py first." % os.path.relpath(JOBS, ROOT))
W, H, SW, LBL = 260, 325, 18, 34
cols = 4
rows = (len(done) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * (H + SW + LBL + 10)), "white")
d = ImageDraw.Draw(sheet)
for i, j in enumerate(done):
    x, y = (i % cols) * W, (i // cols) * (H + SW + LBL + 10)
    im = Image.open(os.path.join(ROOT, j["final"])).convert("RGB")
    im.thumbnail((W - 8, H - 8))
    sheet.paste(im, (x + (W - im.width) // 2, y + 4))
    cs = j["colours_back_to_front"]
    sw = min(SW, (W - 16) // max(1, len(cs)))
    for k, c in enumerate(cs):
        hx = HEX.get((j["product"], c), "#cccccc")
        d.rectangle([x + 8 + k * sw, y + H + 2, x + 8 + (k + 1) * sw - 2, y + H + SW], fill=hx, outline="#999999")
    d.text((x + 8, y + H + SW + 6), j["job"] + "  " + j["pack"][:26], fill="black")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
sheet.save(OUT)
print("wrote", OUT, "-", len(done), "images")
