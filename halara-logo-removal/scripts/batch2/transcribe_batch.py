"""Transcribe and word-align a batch, then flag every spoken brand mention.

Two phases on purpose. The 4GB card cannot hold large-v3 and the alignment model
at once, so all transcription happens first, the model is freed, and alignment
runs over the saved segments. That also makes a re-run cheap: alignment alone is
about a minute for a batch that takes an hour to transcribe.

Matching is phonetic. WhisperX hears this brand as "Hilara" far more often than
"Halara" - 11 of 16 mentions in the first batch - so a literal string match
reports most videos clean. Match the consonant skeleton instead.

Zero segments on a file that has audio is a FAILURE, not a quiet video: Pyannote
VAD rejects clips with loud music over the voice. Those are retried through
faster-whisper with the VAD off before being believed.

Usage: transcribe_batch.py BATCH.json OUT.json
"""
import os, sys, json, gc, re, subprocess, time, difflib, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos")
W = os.path.join(HERE, "work")
A = os.path.join(W, "audio")
os.makedirs(A, exist_ok=True)

SKEL = re.compile(r"^h?[aeiou]*l+[aeiou]*r+[aeiou]*('?s)?$", re.I)
FUZZ = ["halara", "hilara", "alara", "halar", "hilar"]


def is_brand(tok):
    t = re.sub(r"[^a-z]", "", tok.lower())
    if len(t) < 4:
        return False
    if SKEL.match(t):
        return True
    return max(difflib.SequenceMatcher(None, t, g).ratio() for g in FUZZ) >= 0.80


batch = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
have = [r for r in batch if os.path.exists(os.path.join(VID, str(r["vid"]) + ".mp4"))]
print("videos present: %d of %d" % (len(have), len(batch)), flush=True)

for r in have:
    vid = str(r["vid"])
    wav = os.path.join(A, vid + ".wav")
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i",
                        os.path.join(VID, vid + ".mp4"), "-vn", "-ac", "1",
                        "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)

SEG = os.path.join(W, "batch2_segments.json")
segs_all = json.load(open(SEG, encoding="utf-8")) if os.path.exists(SEG) else {}

import whisperx, torch
dev = "cuda" if torch.cuda.is_available() else "cpu"

todo = [r for r in have if str(r["vid"]) not in segs_all]
if todo:
    model = whisperx.load_model("large-v3", dev,
                                compute_type="float16" if dev == "cuda" else "int8")
    for r in todo:
        vid = str(r["vid"])
        t0 = time.time()
        audio = whisperx.load_audio(os.path.join(A, vid + ".wav"))
        res = model.transcribe(audio, batch_size=8)
        segs = [{"start": s.get("start"), "end": s.get("end"),
                 "text": (s.get("text") or "").strip()}
                for s in res["segments"] if (s.get("text") or "").strip()]
        segs_all[vid] = {"lang": res.get("language", "en"), "segments": segs,
                         "secs": round(time.time() - t0, 1)}
        json.dump(segs_all, open(SEG, "w", encoding="utf-8"), ensure_ascii=False)
        print("  transcribed #%-3s %s segs=%d (%.0fs)"
              % (r["rank"], vid, len(segs), time.time() - t0), flush=True)
    del model
    gc.collect()
    if dev == "cuda":
        torch.cuda.empty_cache()

# any clip that came back with nothing gets a second chance with the VAD off
empties = [r for r in have if not segs_all.get(str(r["vid"]), {}).get("segments")]
if empties:
    print("retrying %d empty transcript(s) without VAD" % len(empties), flush=True)
    from faster_whisper import WhisperModel
    fw = WhisperModel("large-v3", device="cpu", compute_type="int8")
    for r in empties:
        vid = str(r["vid"])
        wv = wave.open(os.path.join(A, vid + ".wav"))
        arr = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(np.float32) / 32768
        got, _ = fw.transcribe(arr, vad_filter=False, language="en", beam_size=5)
        segs = [{"start": s.start, "end": s.end, "text": s.text.strip()}
                for s in got if s.text.strip()]
        segs_all[vid] = {"lang": "en", "segments": segs, "note": "no-vad"}
        print("  no-vad #%-3s %s segs=%d" % (r["rank"], vid, len(segs)), flush=True)
    json.dump(segs_all, open(SEG, "w", encoding="utf-8"), ensure_ascii=False)
    del fw
    gc.collect()

AM = {}


def align_model(d):
    if d not in AM:
        AM[d] = whisperx.load_align_model(language_code="en", device=d)
    return AM[d]


out = {}
for r in have:
    vid = str(r["vid"])
    rec = segs_all.get(vid, {})
    segs_in = rec.get("segments") or []
    note = rec.get("note", "")
    if not segs_in:
        out[vid] = {"rank": r["rank"], "ok": False, "note": "no speech found",
                    "segments": [], "brand_hits": []}
        print("  #%-3s %s NO SPEECH" % (r["rank"], vid), flush=True)
        continue
    audio = whisperx.load_audio(os.path.join(A, vid + ".wav"))
    try:
        am, meta = align_model(dev)
        res = whisperx.align(segs_in, am, meta, audio, dev, return_char_alignments=False)
    except Exception as e:
        am, meta = align_model("cpu")
        res = whisperx.align(segs_in, am, meta, audio, "cpu", return_char_alignments=False)
        note = (note + " cpu-align").strip()

    segs, hits = [], []
    for s in res["segments"]:
        ws = [{"w": x.get("word", ""), "start": x.get("start"), "end": x.get("end")}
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
    out[vid] = {"rank": r["rank"], "ok": True, "note": note,
                "segments": segs, "brand_hits": hits}
    print("  #%-3s %s words=%d mentions=%d %s"
          % (r["rank"], vid, sum(len(s["words"]) for s in segs), len(hits), note), flush=True)
    for hh in hits:
        t = "%.2f-%.2f" % (hh["start"], hh["end"]) if hh["start"] is not None else "NO-TIMING"
        print("       [%s] %r | %s" % (t, hh["word"], hh["seg"][:76]), flush=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
spoken = [v["rank"] for v in out.values() if v["brand_hits"]]
print("\nDONE. %d of %d carry a spoken mention: ranks %s"
      % (len(spoken), len(out), sorted(spoken)))
