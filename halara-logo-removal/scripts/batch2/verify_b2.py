"""Check the rendered files, not the plan that produced them.

A plan that says a mask covers a word is a statement about intent. This reads
the output back: the rendered audio is re-transcribed and searched for the
brand, and the rendered picture is re-read for brand text. Both run on the
delivered file, so a mask that was computed correctly and then applied to the
wrong frames, or a cut that moved a boundary, shows up here and nowhere else.

What it covers, exactly:

  audio    every word of the render, re-transcribed from the rendered audio,
           matched phonetically - so 'hilarious' and 'Alara' count, which is
           what the aligner produced for two of these videos.

  text     every Nth frame of the render, read in both orientations, since the
           packaging in this batch is filmed mirrored.

What it does NOT cover is the printed garment glyph. No reader finds a 20px
butterfly, which is the whole reason the sweep and the review exist; a clean
report here says nothing about that mark, and the report says so rather than
letting a green tick imply more than was measured.

Usage: verify_b2.py RENDER_DIR OUT.json [step]
"""
import os, sys, json, re, glob, subprocess, difflib
import numpy as np, cv2
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 5
ocr = RapidOCR()
BRAND_TXT = re.compile(r"h[i1l]?[ao]l?ara|halar|alara|hilara|hlalara|tlalara|llalara", re.I)
SKEL = re.compile(r"^h?[aeiou]*l+[aeiou]*r+[aeiou]*('?s)?$", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def spoken_hit(w):
    n = re.sub(r"[^a-z]", "", w.lower())
    if len(n) < 4:
        return 0.0
    if SKEL.match(n):
        return 1.0
    return max(difflib.SequenceMatcher(None, n, x).ratio() for x in ("halara", "halaras"))


def check_text(path, step):
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height", "-of", "csv=p=0", path],
                        capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(pr[0]), int(pr[1])
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, bufsize=w * h * 3 * 4)
    n = w * h * 3
    hits, i, seen = [], 0, 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n:
            break
        if i % step == 0:
            f = np.frombuffer(b, np.uint8).reshape(h, w, 3)
            seen += 1
            for tag, img in (("nor", f), ("mir", cv2.flip(f, 1))):
                got, _ = ocr(img)
                for box, txt, conf in (got or []):
                    if BRAND_TXT.search(norm(txt)):
                        xs = [p[0] for p in box]; ys = [p[1] for p in box]
                        if tag == "mir":
                            xs = [w - x for x in xs]
                        hits.append({"frame": i, "orient": tag, "text": txt,
                                     "conf": round(float(conf), 3),
                                     "box": [int(min(xs)), int(min(ys)),
                                             int(max(xs)), int(max(ys))]})
        i += 1
    dec.stdout.close(); dec.kill()
    return hits, seen, i


def check_audio(path):
    import faster_whisper
    wav = os.path.join(HERE, "work", "_vb2.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", wav],
                   check=False)
    if not os.path.exists(wav):
        return [{"error": "no audio extracted"}]
    model = check_audio._m
    segs, _ = model.transcribe(wav, word_timestamps=True, vad_filter=False)
    out = []
    for s in segs:
        for wd in (s.words or []):
            sc = spoken_hit(wd.word)
            if sc >= 0.62:
                out.append({"t": round(wd.start, 2), "word": wd.word, "score": round(sc, 2)})
    return out


def main():
    rdir, outp = sys.argv[1], sys.argv[2]
    import faster_whisper
    check_audio._m = faster_whisper.WhisperModel("large-v3", device="cuda",
                                                 compute_type="float16")
    rep = {}
    for p in sorted(glob.glob(os.path.join(rdir, "*.mp4"))):
        name = os.path.basename(p)
        th, seen, total = check_text(p, STEP)
        ah = check_audio(p)
        rep[name] = {"text_hits": th, "frames_read": seen, "frames_total": total,
                     "step": STEP, "audio_hits": ah,
                     "clean_text": not th, "clean_audio": not ah}
        print("  %-42s  text %-3d (%d/%d frames)  audio %-3d  %s"
              % (name, len(th), seen, total, len(ah),
                 "CLEAN" if not th and not ah else "*** HITS ***"), flush=True)
    # This globs the render folder, so a video that was never written is simply
    # not seen - and "41 file(s); 0 with a hit" would read as a clean batch when
    # three were blocked for having a confirmed mark nobody could locate. Check
    # the folder against the roster instead of against itself.
    batch = json.load(open(os.path.join(HERE, "batch2.json"), encoding="utf-8"))
    present = {os.path.basename(p).split("_")[1]
               for p in glob.glob(os.path.join(rdir, "*.mp4"))
               if len(os.path.basename(p).split("_")) > 1}
    # Two kinds of absent, and they must not share a line. Rank 33 is deleted
    # from TikTok and has no source, so it will be absent forever; folding it in
    # with the blocked ones would make the warning permanent, and a permanent
    # warning is one nobody reads by the third run.
    absent = [(m["rank"], str(m["vid"])) for m in sorted(batch, key=lambda x: x["rank"])
              if str(m["vid"]) not in present]
    nosrc = [(r, v) for r, v in absent
             if not os.path.exists(os.path.join(HERE, "videos", v + ".mp4"))]
    missing = [(r, v) for r, v in absent if (r, v) not in nosrc]

    rep["_covers"] = ("Brand TEXT in the picture and the brand SPOKEN in the audio. "
                      "It does NOT cover the printed garment glyph, which no reader "
                      "detects; that is the sweep's job and a clean result here is "
                      "not evidence about it.")
    rep["_missing"] = [{"rank": r, "vid": v} for r, v in missing]
    rep["_no_source"] = [{"rank": r, "vid": v} for r, v in nosrc]
    json.dump(rep, open(outp, "w"), indent=1)
    bad = [k for k, v in rep.items() if isinstance(v, dict)
           and (v.get("text_hits") or v.get("audio_hits"))]
    print("\n%d file(s); %d with a hit%s"
          % (len(present), len(bad), (": " + ", ".join(bad)) if bad else ""))
    if nosrc:
        print("%d video(s) have no source and can never be rendered (expected): %s"
              % (len(nosrc), ", ".join("#%d" % r for r, _ in nosrc)))
    if missing:
        print("%d of %d renderable video(s) have NO rendered file, so nothing above "
              "says anything about them:" % (len(missing), len(batch) - len(nosrc)))
        for r, v in missing:
            print("   MISSING #%-3d %s" % (r, v))
        print("This report is NOT a clean result for the batch until that is zero.")


if __name__ == "__main__":
    main()
