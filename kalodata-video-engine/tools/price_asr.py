"""
price_asr.py - word-timed transcripts for the price study (GPU, faster-whisper).

Writes one <video_id>.json per video into --out, holding every word with its start/end time.
Resumable: a video whose JSON already exists is skipped, so a crash or reboot loses one clip.

Run with the video-edit venv (it has faster-whisper + the CUDA libraries):
  C:/Users/keita/.venvs/video-edit/Scripts/python.exe price_asr.py \
      --manifest <MANIFEST.json> --videos <dir> --out <asr dir> [--top 700] [--model medium]

Traps this handles (each one cost a run before):
- This PyAV build rejects faster-whisper's own decoder (`metadata_errors` TypeError), so audio is
  decoded with ffmpeg to 16 kHz mono float32 and passed in as an array.
- ctranslate2 cannot find cublas64_12.dll unless torch's lib dir is on the DLL path.
- Silero VAD returns ZERO segments on clips with loud music over the voice. Zero segments on a
  file with real audio is a failure, not silence: re-run with vad_filter=False before concluding
  the clip says nothing.
- No initial_prompt. Biasing Whisper toward prices would make it hallucinate the very thing the
  study measures.
"""
import argparse, json, os, subprocess, sys, time

TORCH_LIB = r"C:/Users/keita/.venvs/video-edit/Lib/site-packages/torch/lib"
if os.path.isdir(TORCH_LIB):
    os.add_dll_directory(TORCH_LIB)

import numpy as np  # noqa: E402

SR = 16000


def load_audio(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True, timeout=600)
    return np.frombuffer(r.stdout, np.float32)


def run(model, audio, vad, beam=1, task="transcribe"):
    segs, info = model.transcribe(audio, word_timestamps=True, vad_filter=vad, beam_size=beam,
                                  condition_on_previous_text=False, task=task)
    out = []
    for s in segs:
        out.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                    "no_speech_prob": round(float(s.no_speech_prob or 0), 3),
                    "words": [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2),
                               "p": round(float(w.probability), 3)} for w in (s.words or [])]})
    return out, info


def foreign(path):
    """True when a transcript has words in a language the price rules do not read."""
    if not os.path.exists(path):
        return False
    d = json.load(open(path, encoding="utf-8"))
    return bool(d.get("segments")) and d.get("language") not in ("en", "es")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--videos", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=int, default=700)
    ap.add_argument("--model", default="medium")
    ap.add_argument("--beam", type=int, default=1, help="1 = greedy; medium greedy is ~3.7x realtime on the GTX 1650")
    ap.add_argument("--no-vad", action="store_true",
                    help="transcribe every second (second-opinion pass: nothing VAD drops is lost)")
    ap.add_argument("--translate-from", nargs="+", metavar="ASR_DIR",
                    help="translate to English, only the videos whose transcript in any of these dirs is neither "
                         "English nor Spanish: the price rules know only those two. Use --model large-v3 (turbo "
                         "cannot translate) and --no-vad")
    a = ap.parse_args()

    rows = [r for r in json.load(open(a.manifest, encoding="utf-8")) if r.get("have")][:a.top]
    if a.translate_from:
        rows = [r for r in rows if any(foreign(os.path.join(d, "%s.json" % r["id"])) for d in a.translate_from)]
    task = "translate" if a.translate_from else "transcribe"
    os.makedirs(a.out, exist_ok=True)
    todo = [r for r in rows if not os.path.exists(os.path.join(a.out, "%s.json" % r["id"]))]
    print("asr: %d videos, %d to do, model=%s" % (len(rows), len(todo), a.model), flush=True)

    import torch  # noqa: F401  (loads the CUDA runtime the DLL path points at)
    from faster_whisper import WhisperModel
    model = WhisperModel(a.model, device="cuda", compute_type="int8_float16")

    t0 = time.time()
    done_secs = 0.0
    for i, r in enumerate(todo, 1):
        vid = str(r["id"])
        path = os.path.join(a.videos, vid + ".mp4")
        audio = load_audio(path)
        dur = len(audio) / SR
        rms = float(np.sqrt(np.mean(audio ** 2))) if len(audio) else 0.0
        segs, info = run(model, audio, vad=not a.no_vad, beam=a.beam, task=task) if dur > 0.3 else ([], None)
        retried = False
        if not segs and rms > 0.01 and not a.no_vad:          # music over voice: VAD found nothing, audio is not silent
            segs, info = run(model, audio, vad=False, beam=a.beam, task=task)
            retried = True
        rec = {"id": vid, "rank": r["rank"], "audio_seconds": round(dur, 2), "rms": round(rms, 4),
               "language": getattr(info, "language", None),
               "language_prob": round(float(getattr(info, "language_probability", 0) or 0), 3),
               "vad_retry": retried, "vad": not a.no_vad, "model": a.model, "task": task,
               "segments": segs}
        tmp = os.path.join(a.out, vid + ".json.part")
        json.dump(rec, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, os.path.join(a.out, vid + ".json"))
        done_secs += dur
        if i % 10 == 0 or i == len(todo):
            el = time.time() - t0
            print("[%6.0fs] %d/%d  %.1fx realtime  eta %.0f min" % (
                el, i, len(todo), done_secs / max(el, 1e-6),
                (el / i) * (len(todo) - i) / 60), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
