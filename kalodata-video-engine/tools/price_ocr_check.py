"""price_ocr_check.py - OCR-C: a third on-screen read by a DIFFERENT engine, for videos with no on-screen price.

OCR-A and OCR-B are both RapidOCR, so they share its blind spots: "$10" between two rows of emoji was
read as gibberish and dropped for low confidence, in every frame of both passes. This reads a handful
of frames per video with Windows' built-in OCR (win_ocr.ps1), as is and as a 2x inverted grey copy,
and again with RapidOCR keeping the low-confidence lines it normally throws away.

Writes <media>/ocr3/<id>.json: {"id", "frames": [{"t", "win": [lines], "weak": [[text, conf]]}]}.
Resumable; --shard k/n splits the list. Run with the OCR venv:
  C:/Users/keita/.venvs/ocr-gpu/Scripts/python.exe -I price_ocr_check.py --media <media dir> [--shard 0/3]
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import price_ocr as PO                         # noqa: E402  (sets the CUDA path, patches RapidOCR)
import cv2                                     # noqa: E402
import numpy as np                             # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def sample_times(dur):
    """The hook closely, then the rest of the video: an overlay that sells the price is up for seconds."""
    ts = [0.3, 1.3, 2.6, 4.2] + [dur * f for f in (0.25, 0.4, 0.55, 0.7, 0.85)] + [dur - 0.6]
    out = []
    for t in sorted(t for t in ts if 0 <= t < dur):
        if not out or t - out[-1] >= 0.7:
            out.append(t)
    return out or [0.0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--media", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--chunk", type=int, default=20)
    a = ap.parse_args()
    k, n = (int(x) for x in a.shard.split("/"))
    out = os.path.join(a.media, "ocr3")
    os.makedirs(out, exist_ok=True)
    vids = json.load(open(os.path.join(a.media, "report", "price_study.json"), encoding="utf-8"))
    todo = [v for v in vids if not v["screen_mentions"]]
    print("ocr-c: %d videos with no on-screen price" % len(todo), flush=True)
    todo = [v for v in todo if not os.path.exists(os.path.join(out, v["id"] + ".json"))][k::n]
    print("shard %s: %d to do" % (a.shard, len(todo)), flush=True)
    if not todo:
        return
    engine = PO.RapidOCR(det_use_cuda=True, rec_use_cuda=True, det_limit_type="max", text_score=0.15)
    t0 = time.time()
    for c in range(0, len(todo), a.chunk):
        tmp = tempfile.mkdtemp(prefix="ocrc_")
        try:
            recs, paths = [], {}
            for v in todo[c:c + a.chunk]:
                cap = cv2.VideoCapture(os.path.join(a.media, "videos", v["id"] + ".mp4"))
                rec, prev = {"id": v["id"], "frames": []}, None
                for t in sample_times(float(v["seconds"] or 0)):
                    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
                    ok, f = cap.read()
                    if not ok:
                        continue
                    th = PO.thumb(f)
                    if prev is not None and float(np.mean(cv2.absdiff(th, prev))) < PO.SAME_FRAME_MAD:
                        continue
                    prev = th
                    res, _ = engine(f, use_cls=False)
                    fr = {"t": round(t, 2), "win": [], "weak": [[x[1], round(float(x[2]), 2)] for x in (res or [])]}
                    rec["frames"].append(fr)
                    big = cv2.resize(f, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
                    for tag, img in (("a", f), ("c", 255 - cv2.cvtColor(big, cv2.COLOR_BGR2GRAY))):
                        p = os.path.abspath(os.path.join(tmp, "%s_%d_%s.png" % (v["id"], len(rec["frames"]), tag)))
                        cv2.imwrite(p, img, [cv2.IMWRITE_PNG_COMPRESSION, 1])
                        paths[p.lower()] = fr
                cap.release()
                recs.append(rec)
            lst, res = os.path.join(tmp, "list.txt"), os.path.join(tmp, "out.jsonl")
            open(lst, "w", encoding="utf-8").write("\n".join(paths))
            subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            os.path.join(HERE, "win_ocr.ps1"), "-List", lst, "-Out", res], check=True)
            got = 0
            for line in open(res, encoding="utf-8"):
                d = json.loads(line)
                if "err" in d:
                    raise RuntimeError("Windows OCR failed on %s: %s" % (d["p"], d["err"]))
                ls = d["lines"]
                paths[d["p"].lower()]["win"] += [ls] if isinstance(ls, str) else (ls or [])
                got += 1
            if got != len(paths):
                raise RuntimeError("Windows OCR answered %d of %d images" % (got, len(paths)))
            for rec in recs:
                p = os.path.join(out, rec["id"] + ".json")
                json.dump(rec, open(p + ".part", "w", encoding="utf-8"), ensure_ascii=False)
                os.replace(p + ".part", p)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        done = min(c + a.chunk, len(todo))
        el = time.time() - t0
        print("[%6.0fs] %d/%d  eta %.0f min" % (el, done, len(todo), el / done * (len(todo) - done) / 60), flush=True)


if __name__ == "__main__":
    main()
