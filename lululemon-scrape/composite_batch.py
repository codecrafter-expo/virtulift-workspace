"""Apply the real Celeste logo to every image the locators marked.

Reads BBOX_RESULT_*.json, backs up originals, inpaints the old glyph,
stamps brand/celeste-logo.png, and writes a verification contact sheet.
"""
import json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw
import composite_logo as C

ROOT = Path(__file__).resolve().parent
BACKUP = ROOT / "pre_composite_backup"
SHEETS = ROOT / "composite_verify"

def load_boxes():
    out = {}
    for f in sorted(ROOT.glob("BBOX_RESULT_*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  !! {f.name} unreadable: {e}"); continue
        for r in data:
            p = Path(r["path"])
            if not p.is_absolute(): p = ROOT / p
            out[str(p.resolve())] = r
        print(f"  loaded {f.name}: {len(data)} entries")
    return out

def main():
    boxes = load_boxes()
    if not boxes:
        print("no BBOX_RESULT_*.json found yet"); return
    marked = {k: v for k, v in boxes.items() if v.get("mark")}
    plain = len(boxes) - len(marked)
    print(f"\n{len(boxes)} images located: {len(marked)} with a mark, {plain} front views with none")
    BACKUP.mkdir(exist_ok=True); SHEETS.mkdir(exist_ok=True)
    done = fail = skipped = 0
    sheet_items = []
    for path, r in sorted(marked.items()):
        p = Path(path)
        if not p.exists(): print(f"  missing {p.name}"); fail += 1; continue
        w, h = r.get("w", 0), r.get("h", 0)
        if not (10 <= w <= 200 and 10 <= h <= 220):
            print(f"  SKIP {p.name}: implausible box {w}x{h}"); skipped += 1; continue
        rel = p.relative_to(ROOT / "celeste-branded")
        bak = BACKUP / rel
        bak.parent.mkdir(parents=True, exist_ok=True)
        if not bak.exists(): shutil.copy2(p, bak)
        before = Image.open(bak).convert("RGB")
        try:
            C.apply(str(p), r["x"], r["y"], w, h, scale=1.2)
            done += 1
        except Exception as e:
            print(f"  FAIL {p.name}: {str(e)[:120]}"); fail += 1; continue
        after = Image.open(p).convert("RGB")
        pad = 45
        bx = (max(0, r["x"] - pad), max(0, r["y"] - pad),
              min(before.width, r["x"] + w + pad), min(before.height, r["y"] + h + pad))
        sheet_items.append((p.name, before.crop(bx), after.crop(bx)))
    print(f"\ncomposited {done}, skipped {skipped}, failed {fail}")

    # contact sheet: before | after for each fixed image
    if sheet_items:
        cell = 150; cols = 6
        rows = (len(sheet_items) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell * 2 + 20, rows * (cell + 18) + 20), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for i, (name, b, a) in enumerate(sheet_items):
            cx, cy = (i % cols) * cell * 2 + 10, (i // cols) * (cell + 18) + 10
            sheet.paste(b.resize((cell, cell), Image.LANCZOS), (cx, cy))
            sheet.paste(a.resize((cell, cell), Image.LANCZOS), (cx + cell, cy))
            d.text((cx + 2, cy + cell + 2), name[:34], fill=(0, 0, 0))
        out = SHEETS / "before_after.png"
        sheet.save(out)
        print("verification sheet (left=before, right=after):", out)

main()
