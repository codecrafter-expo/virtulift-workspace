import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

CARDS, OUT = sys.argv[1], sys.argv[2]
import json as _json
_T = _json.load(open(sys.argv[3], encoding="utf-8"))
W, H, FPS = 1080, 1920, 24
DUR = _T["board_dur"]
BG, PANEL = (20, 20, 20), (30, 30, 30)
BOLD = "C:/Windows/Fonts/arialbd.ttf"

TIERS = [("GODTIER", (235, 90, 90)), ("GOOD", (235, 150, 70)),
         ("OKAY", (230, 200, 70)), ("MEH", (150, 205, 95)), ("JUNK", (150, 150, 150))]
ROW_TOP, ROW_H, GAP = 300, 252, 12
LABEL_W = 250
CARD = 196

# card -> (tier row, land time in board-video seconds, caption)
ITEMS_BASE = [
 (0,  3.0, "Side pockets that actually fit a phone"),
 (0, 15.0, "No front seam"),
 (0, 27.0, "A tall multi-layer waistband"),
 (1, 41.0, "Four-way stretch - table stakes in 2026"),
 (1, 51.0, "The gusset. Quietly load-bearing"),
 (2, 59.0, "A drawstring on a compression legging"),
 (3, 69.0, "Thick fleece lining - for training"),
 (4, 79.0, '"Compression" with no number'),
 (4, 89.0, "Sizing down for more hold"),
]
ITEMS = [(r, _T["cards"][i], c) for i, (r, _t, c) in enumerate(ITEMS_BASE)]
END_CARD_AT = _T["end_card"]

def row_y(i): return ROW_TOP + i * (ROW_H + GAP)

def base_board():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    f_title = ImageFont.truetype(BOLD, 54)
    d.text((W//2, 150), "LEGGING FEATURES, RANKED", font=f_title, fill=(255,255,255), anchor="mm")
    f_sub = ImageFont.truetype(BOLD, 30)
    d.text((W//2, 212), "PART 1", font=f_sub, fill=(150,150,150), anchor="mm")
    f_lab = ImageFont.truetype(BOLD, 40)
    for i, (name, col) in enumerate(TIERS):
        y = row_y(i)
        d.rectangle([0, y, LABEL_W, y+ROW_H], fill=col)
        d.rectangle([LABEL_W, y, W, y+ROW_H], fill=PANEL)
        d.text((LABEL_W//2, y+ROW_H//2), name, font=f_lab, fill=(25,25,25), anchor="mm")
    return im

def load_cards():
    out = []
    for n in range(1, 10):
        p = os.path.join(CARDS, f"card_{n:02d}.png")
        im = Image.open(p).convert("RGB").resize((CARD, CARD), Image.LANCZOS)
        out.append(im)
    return out

def slot_x(row, idx):
    return LABEL_W + 28 + idx * (CARD + 18)

cards = load_cards()
base = base_board()
f_cap = ImageFont.truetype(BOLD, 42)
f_end = ImageFont.truetype(BOLD, 60)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines[:2]

proc = subprocess.Popen(
    ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
     "-i","-","-an","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p", OUT],
    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

n_frames = int(DUR * FPS)
per_row_count = {}
placed_order = []
for ci, (row, t, _) in enumerate(ITEMS):
    idx = per_row_count.get(row, 0); per_row_count[row] = idx + 1
    placed_order.append((ci, row, idx, t))

for fi in range(n_frames):
    t = fi / FPS
    im = base.copy()
    d = ImageDraw.Draw(im)
    for ci, row, idx, land in placed_order:
        if t < land: continue
        fx, fy = slot_x(row, idx), row_y(row) + (ROW_H - CARD)//2
        p = min(1.0, (t - land) / 0.45)
        e = 1 - (1 - p) ** 3                      # ease-out
        x = int(W + 40 + (fx - (W + 40)) * e)
        im.paste(cards[ci], (x, fy))
    cur = [c for c in ITEMS if t >= c[1]]
    if cur and t < END_CARD_AT:
        cap = cur[-1][2]
        lines = wrap(d, cap, f_cap, W - 120)
        y0 = H - 230
        for li, ln in enumerate(lines):
            d.text((W//2, y0 + li*52), ln, font=f_cap, fill=(255,255,255),
                   anchor="mm", stroke_width=3, stroke_fill=(0,0,0))
    if t >= END_CARD_AT:
        d.rectangle([0, H-300, W, H], fill=(20,20,20))
        d.text((W//2, H-200), "The three Godtier ones", font=f_end, fill=(255,255,255), anchor="mm")
        d.text((W//2, H-130), "are all in this pair.", font=f_end, fill=(255,255,255), anchor="mm")
        d.text((W//2, H-60), "Link below.", font=f_end, fill=(235,150,70), anchor="mm")
    proc.stdin.write(im.tobytes())
    if fi % 480 == 0: print(f"  {t:5.1f}s / {DUR:.0f}s", flush=True)

proc.stdin.close(); proc.wait()
print("board video written:", OUT)
