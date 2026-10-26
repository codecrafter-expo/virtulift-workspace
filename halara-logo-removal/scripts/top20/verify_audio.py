"""Re-transcribe the delivered files around each muted window and confirm the
word is gone. A mute that reports success is not evidence; the check is whether
a fresh pass over the OUTPUT still hears the brand."""
import os, sys, json, subprocess, re, difflib, wave
import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "work")
OUT = sys.argv[1]
SKEL = re.compile(r"^h?[aeiou]*l+[aeiou]*r+[aeiou]*('?s)?$", re.I)
FUZZ = ["halara", "hilara", "alara", "halar", "hilar"]


def is_brand(tok):
    t = re.sub(r"[^a-z]", "", tok.lower())
    if len(t) < 4: return False
    if SKEL.match(t): return True
    return max(difflib.SequenceMatcher(None, t, g).ratio() for g in FUZZ) >= 0.80


tr = json.load(open(os.path.join(W, "transcripts_v2.json"), encoding="utf-8"))
files = {f.split("_")[1]: os.path.join(OUT, f) for f in os.listdir(OUT) if f.endswith(".mp4")}
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
tmp = os.path.join(W, "vchk.wav")
bad = []
for vid, rec in sorted(tr.items()):
    hits = [h for h in rec["brand_hits"] if h.get("start") is not None]
    if not hits or vid not in files: continue
    for h in hits:
        a, b = max(0, h["start"]-2.5), h["end"]+2.5
        subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}",
                        "-i",files[vid],"-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",tmp],
                       check=True)
        wv = wave.open(tmp); arr = np.frombuffer(wv.readframes(wv.getnframes()),np.int16).astype(np.float32)/32768
        segs,_ = m.transcribe(arr, vad_filter=False, language="en", beam_size=5)
        txt = " ".join(s.text for s in segs).strip()
        hot = [t for t in re.findall(r"[A-Za-z']+", txt) if is_brand(t)]
        status = "STILL PRESENT " + str(hot) if hot else "clean"
        if hot: bad.append((vid, h["start"], hot))
        print(f"{vid} @{h['start']:.2f} ({h['word']}) -> {status}\n    heard: {txt[:110]}", flush=True)
print("\nwindows still carrying the brand:", len(bad))
for b in bad: print("  ", b)
