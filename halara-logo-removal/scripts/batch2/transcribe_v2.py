"""Re-transcribe all 20 and locate every spoken brand mention to the WORD.

Fixes three defects in transcribe20.py, each of which let a spoken mention ship:
  1. The matcher was the literal regex /halara/. Whisper hears the brand as
     "Hilara", "Hilar" and "Hilara's" far more often than "Halara", so eleven
     videos reported zero mentions while plainly naming the brand. Match
     phonetically instead: collapse the token to its consonant skeleton and
     compare, so any vowel reading of H-L-R lands.
  2. The segment serializer dropped the `words` array that whisperx.align had
     just computed. Without word timings the only cut available is the whole
     segment, which is 3-15s wide - enough to destroy the video. Keep them.
  3. Two videos returned zero segments and the run reported that as "no brand
     mentions" rather than as a failure. Zero segments on a file with audio is
     a failure; retry without VAD filtering and flag it either way.
"""
import os, json, glob, gc, re, subprocess, time, difflib
import whisperx, torch

HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, "videos"); W = os.path.join(HERE, "work")
A = os.path.join(W, "audio"); os.makedirs(A, exist_ok=True)

# Consonant skeleton of "halara" with the leading H optional, since ASR often
# drops it. Any vowels, any doubling.
SKEL = re.compile(r"^h?[aeiou]*l+[aeiou]*r+[aeiou]*s?$", re.I)
FUZZ = ["halara", "hilara", "alara", "halar", "hilar"]


def is_brand(tok):
    t = re.sub(r"[^a-z]", "", tok.lower())
    if len(t) < 4:
        return False
    if SKEL.match(t):
        return True
    return max(difflib.SequenceMatcher(None, t, g).ratio() for g in FUZZ) >= 0.80


dev = "cuda" if torch.cuda.is_available() else "cpu"
model = whisperx.load_model("large-v3", dev,
                            compute_type="float16" if dev == "cuda" else "int8")
align_cache = {}
print("device", dev, flush=True)

out = {}
for p in sorted(glob.glob(os.path.join(VID, "*.mp4"))):
    vid = os.path.splitext(os.path.basename(p))[0]
    wav = os.path.join(A, vid + ".wav")
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", p, "-vn", "-ac", "1",
                        "-ar", "16000", "-c:a", "pcm_s16le", wav], check=True)
    t0 = time.time()
    audio = whisperx.load_audio(wav)
    res = model.transcribe(audio, batch_size=8)
    note = ""
    if not res["segments"]:
        # a file with audio and no segments is a failure, not a quiet video
        res = model.transcribe(audio, batch_size=8, chunk_size=10)
        note = "retried-chunk10"
    lang = res.get("language", "en")
    if res["segments"]:
        try:
            if lang not in align_cache:
                align_cache[lang] = whisperx.load_align_model(language_code=lang, device=dev)
            am, meta = align_cache[lang]
            res = whisperx.align(res["segments"], am, meta, audio, dev,
                                 return_char_alignments=False)
        except Exception as e:
            note += " align-failed:" + str(e)[:50]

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
        # a mention in the text with no word timing still has to be reported
        for tok in re.findall(r"[A-Za-z']+", s.get("text") or ""):
            if is_brand(tok) and not any(is_brand(x["w"]) for x in ws):
                hits.append({"word": tok, "start": None, "end": None,
                             "seg_start": s.get("start"), "seg_end": s.get("end"),
                             "seg": (s.get("text") or "").strip()})

    ok = bool(segs)
    out[vid] = {"lang": lang, "ok": ok, "note": note.strip(), "segments": segs,
                "brand_hits": hits, "secs": round(time.time() - t0, 1)}
    flag = "" if ok else "  <<< NO SEGMENTS - FAILED"
    print(f"{vid} segs={len(segs)} words={sum(len(s['words']) for s in segs)} "
          f"mentions={len(hits)} {note}{flag} ({out[vid]['secs']}s)", flush=True)
    for h in hits:
        t = f"{h['start']:.2f}-{h['end']:.2f}" if h["start"] is not None else "NO-TIMING"
        print(f"    [{t}] {h['word']!r} | {h['seg'][:80]}", flush=True)
    gc.collect()

json.dump(out, open(os.path.join(W, "transcripts_v2.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False)
print(f"\nDONE. videos with spoken brand: {sum(1 for v in out.values() if v['brand_hits'])}"
      f" / {len(out)};  failed: {[k for k,v in out.items() if not v['ok']]}")
