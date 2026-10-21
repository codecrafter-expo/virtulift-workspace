"""Transcribe a folder of wavs with WhisperX, writing each result as it lands.

The WhisperX CLI, handed 100 files in one invocation, ran for ten minutes on a
busy GPU without writing anything -- no way to tell progress from a stall. This
driver uses the Python API instead: load the model once, then transcribe and
write one file at a time, flushing a progress line after each. Resumable, since
it skips wavs that already have a transcript.

    <venv-python> transcribe_batch.py --account thebranding.ai --model small
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", required=True)
    ap.add_argument("--model", default="small")
    ap.add_argument("--batch_size", type=int, default=4)
    ap.add_argument("--compute_type", default="float16")
    ap.add_argument("--device", default="cuda")
    args = ap.parse_args()

    adir = ROOT / "data" / args.account.replace(".", "_")  # see ig_scrape.py
    tdir = adir / "transcripts"
    tdir.mkdir(parents=True, exist_ok=True)
    wavs = sorted((adir / "audio").glob("*.wav"))
    todo = [w for w in wavs if not (tdir / f"{w.stem}.json").exists()]
    print(f"{len(todo)} of {len(wavs)} wavs to transcribe", flush=True)
    if not todo:
        return

    import whisperx  # noqa: E402  (slow import, keep it after the early exit)

    t0 = time.time()
    model = whisperx.load_model(args.model, args.device, compute_type=args.compute_type,
                                language="en", vad_method="silero")
    print(f"model loaded in {time.time()-t0:.0f}s", flush=True)

    for i, wav in enumerate(todo, 1):
        start = time.time()
        try:
            audio = whisperx.load_audio(str(wav))
            result = model.transcribe(audio, batch_size=args.batch_size, language="en")
            segments = [{"start": round(float(s.get("start", 0)), 2),
                         "end": round(float(s.get("end", 0)), 2),
                         "text": (s.get("text") or "").strip()}
                        for s in result.get("segments", [])]
            (tdir / f"{wav.stem}.json").write_text(
                json.dumps({"language": result.get("language", "en"),
                            "segments": segments}, indent=1), encoding="utf-8")
            words = sum(len(s["text"].split()) for s in segments)
            print(f"  [{i}/{len(todo)}] {wav.stem} {time.time()-start:.0f}s "
                  f"{len(segments)} seg {words} words", flush=True)
        except Exception as exc:  # keep going; one bad file should not end the run
            print(f"  [{i}/{len(todo)}] {wav.stem} FAILED {exc}", flush=True)

    print(f"done in {(time.time()-t0)/60:.1f} min", flush=True)


if __name__ == "__main__":
    sys.exit(main())
