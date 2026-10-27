"""Audit one finished render against all four things that must not ship.

The four are different problems with different instruments, and the reason they
live in one tool is that a video is only done when all four are clean. Checking
them separately is how a video gets signed off on one axis and shipped dirty on
another.

  1 garment mark   a printed Halara logo still on the clothing. Found by the
                   top-hat blob detector inside the pose-derived garment ROI,
                   which is calibrated for a 20px glyph on fabric.
  2 watermark      the floating TikTok wordmark and @handle. OCR finds it
                   easily - unlike the glyph this is large high-contrast text.
  3 brand text     the word Halara burned into the picture, read in both
                   orientations because the packaging is filmed mirrored.
  4 blur artefact  a caption mask that left a visible patch, or left the word
                   readable underneath. Measured as residual high-frequency
                   energy inside the mask box against its surroundings.

Candidates are reported, never trusted. The detector cannot tell a logo from a
specular highlight or from the TikTok logo itself - it has reported both in
this project - so every hit carries a frame and a position for a human-
equivalent to look at. A clean report from this tool is a reason to look, not a
reason to ship.

Usage: audit_video.py RANK [--render=DIR] [--step=N]
"""
import os, sys, json, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blobtrack, gsweep

RENDERS = ("C:/Users/keita/OneDrive/Desktop/.claude/worktrees/"
           "remove-halara-videos-934527/halara-logo-removal/renders/batch2")
STEP = 8
BRAND = ("halara", "halar", "alara", "hilara")
WM = ("tiktok", "tik tok")


def load_batch():
    return json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))


def find_render(rank, vid, rdir):
    for f in os.listdir(rdir):
        if f.startswith("%02d_" % rank) and f.endswith(".mp4"):
            return os.path.join(rdir, f)
    return None


def audit(rank, rdir=RENDERS, step=STEP):
    batch = load_batch()
    m = next((x for x in batch if x["rank"] == rank), None)
    if not m:
        return {"rank": rank, "error": "rank not in batch2.json"}
    vid = str(m["vid"])
    path = find_render(rank, vid, rdir)
    if not path:
        return {"rank": rank, "vid": vid, "error": "no render found"}

    plan = json.load(open(os.path.join(HERE, "plan2_final.json"), encoding="utf-8"))
    ent = plan.get(vid) if isinstance(plan.get(vid), dict) else {}
    masks = [mm for mm in (ent.get("masks") or []) if mm.get("box")]

    try:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
    except Exception:
        ocr = None

    # Decode only the sampled frames.
    #
    # This read EVERY frame and used one in `step`. On a 1300-frame video that
    # is 1300 decodes to look at 160, and six of these running at once
    # saturated a 12-core box so completely that tasklist timed out - which
    # read from outside as the agents being stalled when they were starving.
    # An ffmpeg select filter hands back only the wanted frames.
    import blobtrack as _bt
    W, H = None, None
    total = 0
    try:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=nb_frames", "-of",
                            "csv=p=0", path], capture_output=True, text=True)
        total = int((o.stdout or "0").strip() or 0)
    except Exception:
        total = 0
    frames, W, H = _bt.read(path, 0, max(0, total - 1), step)

    # OCR is the most expensive thing here and the watermark only alternates
    # between two corners, so a handful of samples finds it as surely as eighty.
    ocr_at = set(sorted(frames)[:: max(1, len(frames) // 8)][:8]) if frames else set()

    marks, wm, brand, blur = [], [], [], []
    for f in sorted(frames):
        fr = frames[f]
        if True:
            # 1 - garment mark
            r = gsweep.roi(fr)
            if r:
                x0, y0, x1, y1 = r
                g = cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
                for b in blobtrack.blobs(g, x0, y0):
                    if 8 <= b["area"] <= 300 and b["contrast"] > 60 \
                            and max(b["w"], b["h"]) <= 26:
                        marks.append({"f": f, "x": b["x"], "y": b["y"],
                                      "area": b["area"],
                                      "contrast": round(b["contrast"])})
                        break
            # 2 and 3 - text, in both orientations
            if ocr is not None and f in ocr_at:
                for tag, img in (("", fr), ("mirrored", cv2.flip(fr, 1))):
                    res, _ = ocr(img)
                    for item in (res or []):
                        t = str(item[1]).lower().replace(" ", "")
                        if any(n.replace(" ", "") in t for n in WM) or t.startswith("@"):
                            wm.append({"f": f, "text": str(item[1])[:40], "view": tag})
                        if any(n in t for n in BRAND):
                            brand.append({"f": f, "text": str(item[1])[:40], "view": tag})
            # 4 - did a caption mask leave something behind
            for mm in masks:
                if not (int(mm.get("f0", 0)) <= f <= int(mm.get("f1", 10 ** 9))):
                    continue
                bx = [int(v) for v in mm["box"]]
                sub = fr[max(0, bx[1]):bx[3], max(0, bx[0]):bx[2]]
                if sub.size == 0:
                    continue
                gg = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY).astype(np.float32)
                inside = float(np.std(gg - cv2.GaussianBlur(gg, (0, 0), 2.0)))
                oy0, oy1 = max(0, bx[1] - 30), min(fr.shape[0], bx[3] + 30)
                ox0, ox1 = max(0, bx[0] - 30), min(fr.shape[1], bx[2] + 30)
                out = fr[oy0:oy1, ox0:ox1]
                go = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(np.float32)
                around = float(np.std(go - cv2.GaussianBlur(go, (0, 0), 2.0)))
                # A fill that still carries letter edges reads HIGHER than its
                # surroundings; one that is a smooth smear reads much LOWER.
                # Both are defects, so flag either direction.
                if around > 0.5 and (inside > around * 1.35 or inside < around * 0.35):
                    blur.append({"f": f, "box": bx, "inside": round(inside, 1),
                                 "around": round(around, 1),
                                 "kind": "text still visible" if inside > around
                                         else "smeared patch"})

    def thin(rows, n=12):
        return rows[:n]

    return {"rank": rank, "vid": vid, "render": path, "frames": total,
            "step": step,
            "garment_candidates": thin(marks), "n_garment": len(marks),
            "watermark": thin(wm), "n_watermark": len(wm),
            "brand_text": thin(brand), "n_brand": len(brand),
            "blur_artefacts": thin(blur), "n_blur": len(blur),
            "clean": not (marks or wm or brand or blur),
            "note": "candidates are for a human-equivalent to look at; this "
                    "detector has reported highlights and the TikTok logo "
                    "itself as garment marks"}


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    rd = ([x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--render=")]
          or [RENDERS])[0]
    st = int(([x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--step=")]
              or [STEP])[0])
    r = audit(int(a[0]), rd, st)
    print(json.dumps(r, indent=1))
