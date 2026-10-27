"""Which sources still carry the TikTok watermark, and are they frame-aligned.

Two jobs in one pass, because they answer the same question for the same files.

The watermark is the floating "TikTok" wordmark plus @handle that alternates
between two corners. OCR finds it reliably because it is large, white and
high-contrast - unlike the garment glyph, this is text a reader can actually
read. Three frames spread across the video catch both of its positions.

The second column matters more than it looks. Every cut, caption mask and paint
track in this project is keyed to the CURRENT file's frame numbering. A
re-download that differs in frame count, fps or size silently invalidates all of
it, and the failure is invisible - the render succeeds and paints the wrong
frames. So the file's shape is recorded now, before anything is replaced, and a
replacement is only safe to reuse the existing work on if it matches exactly.
"""
import os, sys, json, subprocess
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
ocr = RapidOCR()
NEEDLES = ("tiktok", "tik tok")


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,nb_frames,r_frame_rate,duration",
                        "-of", "json", p], capture_output=True, text=True).stdout
    try:
        s = json.loads(o)["streams"][0]
        return {"w": s.get("width"), "h": s.get("height"),
                "frames": int(s.get("nb_frames") or 0),
                "fps": s.get("r_frame_rate"), "dur": s.get("duration")}
    except Exception:
        return {}


def has_wm(path, n=3):
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    hits = []
    for i in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(total * (i + 1) / (n + 1)))
        ok, fr = cap.read()
        if not ok:
            continue
        res, _ = ocr(fr)
        for r in (res or []):
            t = str(r[1]).lower().replace(" ", "")
            if any(nd.replace(" ", "") in t for nd in NEEDLES) or t.startswith("@"):
                hits.append(str(r[1]))
    cap.release()
    return hits


if __name__ == "__main__":
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    out = []
    for m in sorted(batch, key=lambda x: x["rank"]):
        v = str(m["vid"])
        p = os.path.join(HERE, "videos", v + ".mp4")
        if not os.path.exists(p):
            continue
        h = has_wm(p)
        pr = probe(p)
        out.append({"rank": m["rank"], "vid": v, "url": m.get("url"),
                    "watermark": bool(h), "texts": h[:3], **pr})
        print("  #%-3d %s  %-5s %sx%s %s frames  %s"
              % (m["rank"], v, "WM" if h else "clean", pr.get("w"), pr.get("h"),
                 pr.get("frames"), (h[:2] if h else "")), flush=True)
    json.dump(out, open(os.path.join(HERE, "work", "wmscan.json"), "w"), indent=1)
    wm = [o for o in out if o["watermark"]]
    print("\n%d of %d source(s) carry the TikTok watermark" % (len(wm), len(out)))
    print("ranks: %s" % ", ".join("#%d" % o["rank"] for o in wm))
