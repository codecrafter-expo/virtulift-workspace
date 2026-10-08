"""Stamp the real logo at a FIXED size per shot type, not scaled to ChatGPT's glyph.

Consistent visual size across every back view:
  back-full     -> logo height = 2.6% of image height   (whole body in frame, garment small)
  back-closeup  -> logo height = 5.4% of image height   (waist fills the frame, garment large)
The old glyph is inpainted using the locator's bbox; the new stamp is centred on
that bbox's centre so placement is unchanged, only size is normalised.
"""
import json, shutil
from pathlib import Path
from PIL import Image
import composite_logo as C

ROOT = Path(__file__).resolve().parent
SIZE = {"back-full": 0.026, "back-closeup": 0.054}

def load_boxes():
    out = {}
    for f in sorted(ROOT.glob("BBOX_RESULT_*.json")):
        for r in json.loads(f.read_text(encoding="utf-8")):
            if r.get("mark"):
                p = Path(r["path"]); p = p if p.is_absolute() else ROOT / p
                out[p.name] = r
    return out

def stamp_fixed(path, box, shot_type, src_backup):
    """Restore from the pre-composite original, inpaint the old glyph, stamp at fixed size."""
    im = Image.open(src_backup).convert("RGB")
    W, H = im.size
    im = C.inpaint(im, box["x"], box["y"], box["w"], box["h"])
    frac = SIZE.get(shot_type, 0.026)
    target_h = int(H * frac)
    # build a square-ish target box centred where the old mark was
    cx = box["x"] + box["w"] // 2; cy = box["y"] + box["h"] // 2
    tw = int(target_h * 0.9); th = target_h
    nb = {"x": cx - tw // 2, "y": cy - th // 2, "w": tw, "h": th}
    im = C.stamp(im, nb["x"], nb["y"], nb["w"], nb["h"], scale=1.0)
    im.save(path)
    return target_h

if __name__ == "__main__":
    import sys
    classify = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")) if len(sys.argv) > 1 else None
    print("module ready; call with STAGE1 classification json to run")
