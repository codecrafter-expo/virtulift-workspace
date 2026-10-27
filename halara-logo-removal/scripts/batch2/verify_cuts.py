"""Re-transcribe each delivered file around its cut and confirm the brand is gone.

The cut shifts every timestamp after it, so the check reads the OUTPUT on its own
terms rather than trusting the plan: transcribe a window spanning the splice and
look for any phonetic form of the brand in what comes back.
"""
import os, sys, json, subprocess, re, difflib, wave
import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "work")
OUT = sys.argv[1]
SKEL = re.compile(r"^h?[aeiou]*l+[aeiou]*r+[aeiou]*('?s)?$", re.I)
FUZZ = ["halara", "hilara", "alara", "halar", "hilar"]


def is_brand(t):
    t = re.sub(r"[^a-z]", "", t.lower())
    if len(t) < 4: return False
    if SKEL.match(t): return True
    return max(difflib.SequenceMatcher(None, t, g).ratio() for g in FUZZ) >= 0.80


plan = json.load(open(os.path.join(HERE, "plan.json"), encoding="utf-8"))
files = {f.split("_")[1]: (f, os.path.join(OUT, f))
         for f in os.listdir(OUT) if f.endswith("_clean.mp4")}
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
tmp = os.path.join(W, "vc.wav")
bad = []
for vid, e in sorted(plan.items(), key=lambda kv: kv[1].get("rank", 99) if isinstance(kv[1], dict) else 99):
    if not isinstance(e, dict) or not e.get("cuts") or vid not in files: continue
    name, path = files[vid]
    fps = 30.0
    dropped = 0
    for f0, f1 in e["cuts"]:
        start_out = (f0 - dropped) / fps          # where the splice lands in the OUTPUT
        dropped += f1 - f0 + 1
        a, b = max(0, start_out - 3.0), start_out + 3.0
        subprocess.run(["ffmpeg","-y","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",path,
                        "-vn","-ac","1","-ar","16000","-c:a","pcm_s16le",tmp], check=True)
        wv = wave.open(tmp)
        arr = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(np.float32)/32768
        segs, _ = m.transcribe(arr, vad_filter=False, language="en", beam_size=5)
        txt = " ".join(s.text for s in segs).strip()
        hot = [t for t in re.findall(r"[A-Za-z']+", txt) if is_brand(t)]
        if hot: bad.append((name, start_out, hot))
        print(f"{name} splice at {start_out:.2f}s -> {'STILL PRESENT '+str(hot) if hot else 'clean'}")
        print(f"    {txt[:120]}", flush=True)
print("\nsplices still carrying the brand:", len(bad))
for x in bad: print("  ", x)
