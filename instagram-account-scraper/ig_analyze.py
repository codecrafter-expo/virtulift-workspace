"""Turn downloaded reels into something readable: contact sheets + transcripts.

Three passes, each resumable and safe to re-run:

  frames      9 stills per video (hook frame first, then evenly spaced) plus a
              3x3 contact sheet -- one image that shows pacing, cuts, faces,
              b-roll and on-screen text position at a glance.
  audio       16 kHz mono wav per video, which is all WhisperX wants.
  transcribe  one WhisperX process over every wav at once, so the model loads
              once instead of 100 times. --no_align: segment timings are
              enough here and phoneme alignment doubles the runtime.
  bundle      merge posts.json + transcripts into analysis_input.json, the
              single file a reviewer (or a model) reads per video.

    python ig_analyze.py frames     --account thebranding.ai
    python ig_analyze.py audio      --account thebranding.ai
    python ig_analyze.py transcribe --account thebranding.ai --model small
    python ig_analyze.py bundle     --account thebranding.ai
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = Path(r"C:\Users\keita\.venvs\video-edit\Scripts\python.exe")  # WhisperX + CUDA
HOOK_AT = 0.25          # seconds: the frame that has to stop the scroll
SHEET_COLS, SHEET_ROWS = 3, 3


def account_dir(account):
    # Handles ending in .ai would match the repo's **/*.ai deny rule; see ig_scrape.py.
    return ROOT / "data" / account.replace(".", "_")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def duration_of(path):
    res = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", str(path)])
    try:
        return float(res.stdout.strip())
    except ValueError:
        return 0.0


def video_files(account):
    return sorted((account_dir(account) / "videos").glob("*.mp4"))


def shortcode_of(path):
    return path.stem.split("_", 1)[1]


def cmd_frames(args):
    adir = account_dir(args.account)
    n = SHEET_COLS * SHEET_ROWS
    made = 0
    for path in video_files(args.account):
        sc = shortcode_of(path)
        fdir, sheet = adir / "frames" / sc, adir / "sheets" / f"{path.stem}.jpg"
        if sheet.exists() and not args.force:
            continue
        dur = duration_of(path)
        if dur <= 0:
            print(f"  {sc} SKIP (no duration)", flush=True)
            continue
        fdir.mkdir(parents=True, exist_ok=True)
        sheet.parent.mkdir(parents=True, exist_ok=True)

        # Hook frame, then n-1 stills spread over the body of the video.
        stamps = [HOOK_AT] + [dur * (i + 0.5) / (n - 1) for i in range(n - 1)]
        for i, t in enumerate(stamps, 1):
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path),
                 "-frames:v", "1", "-vf", f"scale={args.tile}:-2",
                 "-q:v", "3", str(fdir / f"f{i:02d}.jpg")])
        res = run(["ffmpeg", "-y", "-v", "error", "-framerate", "1",
                   "-i", str(fdir / "f%02d.jpg"),
                   "-vf", f"tile={SHEET_COLS}x{SHEET_ROWS}",
                   "-frames:v", "1", "-q:v", "3", str(sheet)])
        ok = sheet.exists()
        made += ok
        print(f"  {sc} {'sheet' if ok else 'FAILED'} dur={dur:.1f}s"
              f"{'' if ok else ' :: ' + res.stderr.strip()[:90]}", flush=True)
    print(f"\n{made} contact sheets -> {adir/'sheets'}")


def cmd_audio(args):
    adir = account_dir(args.account)
    out = adir / "audio"
    out.mkdir(parents=True, exist_ok=True)
    done = 0
    for path in video_files(args.account):
        wav = out / f"{shortcode_of(path)}.wav"
        if wav.exists() and wav.stat().st_size > 1000 and not args.force:
            done += 1
            continue
        res = run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-vn",
                   "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
        ok = wav.exists() and wav.stat().st_size > 1000
        done += ok
        print(f"  {wav.name} {'ok' if ok else 'FAILED ' + res.stderr.strip()[:80]}", flush=True)
    print(f"\n{done} wav files -> {out}")


def cmd_transcribe(args):
    adir = account_dir(args.account)
    tdir = adir / "transcripts"
    tdir.mkdir(parents=True, exist_ok=True)
    wavs = sorted((adir / "audio").glob("*.wav"))
    todo = [w for w in wavs if not (tdir / f"{w.stem}.json").exists() or args.force]
    if not todo:
        print(f"all {len(wavs)} transcripts present")
        return
    if not VENV_PY.exists():
        sys.exit(f"missing WhisperX interpreter: {VENV_PY}")

    print(f"transcribing {len(todo)}/{len(wavs)} on {args.model} ...", flush=True)
    cmd = [str(VENV_PY), "-m", "whisperx",
           "--model", args.model, "--language", "en", "--no_align",
           "--vad_method", "silero", "--compute_type", args.compute_type,
           "--batch_size", str(args.batch_size),
           "--output_format", "json", "--output_dir", str(tdir),
           "--print_progress", "True"] + [str(w) for w in todo]
    res = subprocess.run(cmd, text=True)
    got = len(list(tdir.glob("*.json")))
    print(f"\n{got} transcripts -> {tdir} (exit {res.returncode})")


def cmd_bundle(args):
    """One record per video: metrics + caption + transcript + asset paths."""
    adir = account_dir(args.account)
    data = json.loads((adir / "posts.json").read_text(encoding="utf-8"))
    by_sc = {p["shortcode"]: p for p in data["posts"]}
    records = []

    for path in video_files(args.account):
        sc = shortcode_of(path)
        post = dict(by_sc.get(sc, {"shortcode": sc}))
        post.pop("video_url", None)      # signed + expired, noise in a bundle
        post.pop("poster_url", None)

        tpath = adir / "transcripts" / f"{sc}.json"
        if tpath.exists():
            tr = json.loads(tpath.read_text(encoding="utf-8"))
            segs = [{"start": round(s.get("start", 0), 2),
                     "end": round(s.get("end", 0), 2),
                     "text": (s.get("text") or "").strip()}
                    for s in tr.get("segments", [])]
            post["transcript_segments"] = segs
            post["transcript"] = " ".join(s["text"] for s in segs).strip()
            post["word_count"] = len(post["transcript"].split())
            dur = (post.get("media") or {}).get("duration_s") or 0
            post["words_per_min"] = round(post["word_count"] / dur * 60, 1) if dur else None
            post["hook_line"] = segs[0]["text"] if segs else None
        else:
            post["transcript"] = None

        post["sheet"] = f"sheets/{path.stem}.jpg"
        post["frames_dir"] = f"frames/{sc}"
        records.append(post)

    records.sort(key=lambda r: r.get("grid_rank") or 999)
    out = adir / "analysis_input.json"
    out.write_text(json.dumps({"account": args.account, "videos": len(records),
                               "records": records}, indent=2), encoding="utf-8")
    withtr = sum(1 for r in records if r.get("transcript"))
    print(f"bundled {len(records)} videos ({withtr} with transcript) -> {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["frames", "audio", "transcribe", "bundle"])
    ap.add_argument("--account", required=True)
    ap.add_argument("--tile", type=int, default=400, help="contact-sheet tile width in px")
    ap.add_argument("--model", default="small", help="WhisperX model size")
    ap.add_argument("--compute_type", default="float16")
    ap.add_argument("--batch_size", type=int, default=4, help="keep low on 4 GB VRAM")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    {"frames": cmd_frames, "audio": cmd_audio,
     "transcribe": cmd_transcribe, "bundle": cmd_bundle}[args.command](args)


if __name__ == "__main__":
    main()
