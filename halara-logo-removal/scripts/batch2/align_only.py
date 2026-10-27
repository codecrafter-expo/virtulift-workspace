"""Word-level timings for every spoken brand mention, without re-transcribing.

transcribe20.py already produced correct segment text for 18 of the 20; what it
threw away was the word array from the alignment step. Alignment can be re-run
on its own against the saved segments in a fraction of the transcription time,
so only the two videos that returned no segments at all need the full model.
"""
import os, json, glob, re, subprocess, time, difflib, gc
import whisperx, torch

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos"); W = os.path.join(HERE, "work")
A = os.path.join(W, "audio")

SKEL = re.compile(r"^h?[aeiou]*l+[aeiou]*r+[aeiou]*('?s)?$", re.I)
FUZZ = ["halara", "hilara", "alara", "halar", "hilar"]


def is_brand(tok):
    t = re.sub(r"[^a-z]", "", tok.lower())
    if len(t) < 4:
        return False
    if SKEL.match(t):
        return True
    return max(difflib.SequenceMatcher(None, t, g).ratio() for g in FUZZ) >= 0.80


dev = "cuda" if torch.cuda.is_available() else "cpu"
old = json.load(open(os.path.join(W, "transcripts.json"), encoding="utf-8"))
AM = {}


def align_model(d):
    if d not in AM:
        AM[d] = whisperx.load_align_model(language_code="en", device=d)
    return AM[d]


def run_align(segs, audio):
    """Align on the GPU, fall back to CPU for the clips it cannot fit.

    The 4GB card runs out on the long clips and cuDNN reports it as "unable to
    find an engine" rather than as an allocation failure, so catch broadly.
    """
    try:
        am, meta = align_model(dev)
        return whisperx.align(segs, am, meta, audio, dev, return_char_alignments=False), ""
    except Exception as e:
        am, meta = align_model("cpu")
        return whisperx.align(segs, am, meta, audio, "cpu",
                              return_char_alignments=False), "cpu-fallback:" + type(e).__name__


print("align ready on", dev, flush=True)

big = None
out = json.load(open(os.path.join(W,"transcripts_v2.json"),encoding="utf-8")) if os.path.exists(os.path.join(W,"transcripts_v2.json")) else {}
for vid, rec in sorted(old.items()):
    if vid in out: continue
    wav = os.path.join(A, vid + ".wav")
    audio = whisperx.load_audio(wav)
    t0 = time.time()
    segs_in = [s for s in rec["segments"] if (s.get("text") or "").strip()]
    note = ""
    if not segs_in:
        pre = os.path.join(W, "retrans_" + vid + ".json")
        if os.path.exists(pre):
            segs_in = json.load(open(pre, encoding="utf-8"))
            note = "re-transcribed"
        else:
            print(f"{vid} SKIPPED - no segments and no retrans_{vid}.json", flush=True)
            continue
    res, fb = run_align(segs_in, audio)
    note = (note + " " + fb).strip()

    segs, hits = [], []
    for s in res["segments"]:
        ws = [{"w": x.get("word",""), "start": x.get("start"), "end": x.get("end")}
              for x in (s.get("words") or [])]
        segs.append({"start": s.get("start"), "end": s.get("end"),
                     "text": (s.get("text") or "").strip(), "words": ws})
        for x in ws:
            if is_brand(x["w"]) and x["start"] is not None:
                hits.append({"word": x["w"], "start": x["start"], "end": x["end"],
                             "seg": (s.get("text") or "").strip()})
        for tok in re.findall(r"[A-Za-z']+", s.get("text") or ""):
            if is_brand(tok) and not any(is_brand(x["w"]) for x in ws):
                hits.append({"word": tok, "start": None, "end": None,
                             "seg_start": s.get("start"), "seg_end": s.get("end"),
                             "seg": (s.get("text") or "").strip()})
    out[vid] = {"ok": bool(segs), "note": note, "segments": segs, "brand_hits": hits,
                "secs": round(time.time()-t0, 1)}
    print(f"{vid} segs={len(segs)} words={sum(len(s['words']) for s in segs)} "
          f"mentions={len(hits)} {note} ({out[vid]['secs']}s)", flush=True)
    for h in hits:
        t = f"{h['start']:.2f}-{h['end']:.2f}" if h["start"] is not None else "NO-TIMING"
        print(f"    [{t}] {h['word']!r} | {h['seg'][:78]}", flush=True)
    json.dump(out, open(os.path.join(W, "transcripts_v2.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    gc.collect()
    if dev == "cuda":
        torch.cuda.empty_cache()

tot = sum(len(v["brand_hits"]) for v in out.values())
print(f"\nDONE. {sum(1 for v in out.values() if v['brand_hits'])}/{len(out)} videos "
      f"carry a spoken mention; {tot} mentions total.")
