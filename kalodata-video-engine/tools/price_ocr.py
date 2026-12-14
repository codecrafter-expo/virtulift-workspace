"""
price_ocr.py - on-screen text for the price study (RapidOCR / PP-OCRv4 on the GPU).

Stores EVERY text box per sampled frame, not just prices, so the price rules can be changed and
re-run without re-OCRing anything. Resumable per video.

Two modes:
  scan   - every video at --fps (default 1). Anything that stays on screen >= 1/fps seconds is seen.
  dense  - only inside time windows given by --windows (json {video_id: [[t0, t1], ...]}) at
           --fps (default 4). Used to get exact on/off times around scan hits, and to catch fast
           word-by-word captions around every SPOKEN price (they flash for well under a second).

Runs in its own venv, C:/Users/keita/.venvs/ocr-gpu (onnxruntime-gpu 1.22 = CUDA 12, which matches
the CUDA 12 DLLs torch ships in the video-edit venv; the default PyPI build is CUDA 13 and will not
load them). The video-edit venv stays untouched.

  C:/Users/keita/.venvs/ocr-gpu/Scripts/python.exe -I price_ocr.py scan \
      --manifest <MANIFEST.json> --videos <dir> --out <ocr dir> [--top 700] [--fps 1]
  ... price_ocr.py dense --manifest ... --videos ... --out <ocr_dense dir> --windows <w.json> --fps 4

Speed notes (GTX 1650 4 GB, sharing the card with Whisper): ~2.6 frames/s. Frames that are
near-identical to the last OCR'd frame (a held product shot) reuse its result.
"""
import argparse, json, os, sys, time

TORCH_LIB = r"C:/Users/keita/.venvs/video-edit/Lib/site-packages/torch/lib"
if os.path.isdir(TORCH_LIB):
    os.add_dll_directory(TORCH_LIB)
import onnxruntime as ort  # noqa: E402
if os.path.isdir(TORCH_LIB):
    ort.preload_dlls(directory=TORCH_LIB)

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from rapidocr_onnxruntime.utils import infer_engine as IE  # noqa: E402

# RapidOCR hard-codes cudnn_conv_algo_search=EXHAUSTIVE, which re-benchmarks every conv for every
# new input shape - and recognition crops change shape constantly.
_orig_ep = IE.OrtInferSession._get_ep_list


def _ep(self):
    lst = _orig_ep(self)
    for name, opts in lst:
        if name == "CUDAExecutionProvider":
            opts["cudnn_conv_algo_search"] = "HEURISTIC"
    return lst


IE.OrtInferSession._get_ep_list = _ep
from rapidocr_onnxruntime import RapidOCR  # noqa: E402

SAME_FRAME_MAD = 1.5     # mean abs diff (0-255) on a 64x114 grey thumb; below this = same picture


def thumb(frame):
    return cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (64, 114), interpolation=cv2.INTER_AREA)


def ocr_video(engine, path, fps, windows=None, offset=0.0, reuse=True):
    """-> list of {t, reused, items:[[x0,y0,x1,y1,text,conf]]} for each sampled frame."""
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = 1.0 / fps
    next_t = windows[0][0] if windows else offset
    wi = 0
    frames, prev_thumb, prev_items = [], None, None
    idx = -1
    while True:
        if not cap.grab():
            break
        idx += 1
        t = idx / src_fps
        if windows:
            while wi < len(windows) and t > windows[wi][1]:
                wi += 1
                if wi < len(windows):
                    next_t = max(next_t, windows[wi][0])
            if wi >= len(windows):
                break
            if t < windows[wi][0]:
                continue
        if t + 1e-6 < next_t:
            continue
        next_t = t + step
        ok, frame = cap.retrieve()
        if not ok or frame is None:
            continue
        th = thumb(frame)
        if reuse and prev_thumb is not None and float(np.mean(cv2.absdiff(th, prev_thumb))) < SAME_FRAME_MAD:
            frames.append({"t": round(t, 3), "reused": True, "items": prev_items})
            continue
        try:
            res, _ = engine(frame, use_cls=False)
        except Exception as e:  # one bad frame must not kill a 2-hour run
            res = None
            print("  ocr error %s t=%.2f %s" % (os.path.basename(path), t, e), flush=True)
        items = []
        for quad, text, conf in (res or []):
            xs = [p[0] for p in quad]
            ys = [p[1] for p in quad]
            items.append([int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)), text, round(float(conf), 3)])
        frames.append({"t": round(t, 3), "reused": False, "items": items})
        prev_thumb, prev_items = th, items
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    cap.release()
    return frames, w, h, src_fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["scan", "dense"])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--videos", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=int, default=700)
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--windows", default=None)
    ap.add_argument("--det-side", type=int, default=960)
    ap.add_argument("--offset", type=float, default=0.0,
                    help="scan: first sample time. 0.5 with --fps 1 samples the half-seconds a default scan skips")
    ap.add_argument("--no-reuse", action="store_true", help="OCR every sampled frame, even near-identical ones")
    ap.add_argument("--shard", default=None, help="k/n: this worker takes every n-th video from k (two workers: 0/2, 1/2)")
    a = ap.parse_args()
    fps = a.fps or (1.0 if a.mode == "scan" else 4.0)

    rows = [r for r in json.load(open(a.manifest, encoding="utf-8")) if r.get("have")][:a.top]
    wins = {}
    if a.mode == "dense":
        wins = json.load(open(a.windows, encoding="utf-8"))
        rows = [r for r in rows if str(r["id"]) in wins]
    os.makedirs(a.out, exist_ok=True)
    todo = [r for r in rows if not os.path.exists(os.path.join(a.out, "%s.json" % r["id"]))]
    if a.shard:
        k, n = (int(x) for x in a.shard.split("/"))
        todo = todo[k::n]
    print("ocr %s: %d videos, %d to do, %.1f fps" % (a.mode, len(rows), len(todo), fps), flush=True)

    engine = RapidOCR(det_use_cuda=True, rec_use_cuda=True, det_limit_type="max",
                      det_limit_side_len=a.det_side)
    t0 = time.time()
    nfr = 0
    for i, r in enumerate(todo, 1):
        vid = str(r["id"])
        if os.path.exists(os.path.join(a.out, vid + ".json")):
            continue                                   # another worker finished it meanwhile
        w = None
        if a.mode == "dense":
            w = sorted([float(x), float(y)] for x, y in wins[vid])
        frames, W, H, sfps = ocr_video(engine, os.path.join(a.videos, vid + ".mp4"), fps, w,
                                       offset=a.offset, reuse=not a.no_reuse)
        nfr += sum(1 for f in frames if not f["reused"])
        rec = {"id": vid, "rank": r["rank"], "mode": a.mode, "fps": fps, "offset": a.offset,
               "det_side": a.det_side, "reuse": not a.no_reuse, "width": W, "height": H,
               "src_fps": round(sfps, 3), "windows": w, "frames": frames}
        tmp = os.path.join(a.out, vid + ".json.part")
        json.dump(rec, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, os.path.join(a.out, vid + ".json"))
        if i % 10 == 0 or i == len(todo):
            el = time.time() - t0
            print("[%6.0fs] %d/%d  %.2f ocr-frames/s  eta %.0f min" % (
                el, i, len(todo), nfr / max(el, 1e-6), (el / i) * (len(todo) - i) / 60), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
