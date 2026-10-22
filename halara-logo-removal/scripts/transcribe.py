import json, os, sys, gc
import whisperx, torch

SD = os.path.dirname(os.path.abspath(__file__))
device = "cuda" if torch.cuda.is_available() else "cpu"
ctype = "float16" if device == "cuda" else "int8"
print(f"device={device} ctype={ctype}", flush=True)

model = whisperx.load_model("large-v3", device, compute_type=ctype)
out = {}
for name in ["A", "B", "C"]:
    wav = os.path.join(SD, "audio", f"{name}.wav")
    audio = whisperx.load_audio(wav)
    res = model.transcribe(audio, batch_size=8)
    lang = res.get("language", "en")
    try:
        am, meta = whisperx.load_align_model(language_code=lang, device=device)
        res = whisperx.align(res["segments"], am, meta, audio, device, return_char_alignments=False)
        del am
        gc.collect()
    except Exception as e:
        print(f"align failed {name}: {e}", flush=True)
    out[name] = {"language": lang, "segments": res["segments"]}
    print(f"=== {name} ({lang}) ===", flush=True)
    for s in res["segments"]:
        print(f"[{s.get('start',0):7.2f} -> {s.get('end',0):7.2f}] {s.get('text','').strip()}", flush=True)

with open(os.path.join(SD, "transcripts.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("WROTE transcripts.json", flush=True)
