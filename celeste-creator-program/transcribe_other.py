"""Transcribe the 'Other Creatives' clips so the brief can quote them verbatim."""
import pathlib, subprocess, tempfile, json
from faster_whisper import WhisperModel

SRC = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\Making Creatives\Videos\Other Creatives")
OUT = pathlib.Path(__file__).parent / "other_creatives_transcripts.json"

model = WhisperModel("small", device="cpu", compute_type="int8")
results = {}

for mp4 in sorted(SRC.glob("*.mp4")):
    with tempfile.TemporaryDirectory() as td:
        wav = pathlib.Path(td) / "a.wav"
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", str(mp4),
             "-ac", "1", "-ar", "16000", str(wav)],
            check=True,
        )
        segments, info = model.transcribe(str(wav), vad_filter=True)
        segs = [
            {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
            for s in segments
        ]
    results[mp4.name] = {"lang": info.language, "dur": round(info.duration, 1), "segments": segs}
    print(f"\n===== {mp4.name}  ({info.language}, {info.duration:.0f}s) =====")
    for s in segs:
        print(f"[{s['start']:6.2f}-{s['end']:6.2f}] {s['text']}")

OUT.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"\nwrote {OUT}")
