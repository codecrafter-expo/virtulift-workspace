"""
Orchestrator — script.json -> finished video.

  python build.py ../projects/demo/script.json            # dry run: cost + timing only
  python build.py ../projects/demo/script.json --confirm  # actually build

Stages: voiceover (the only paid step) -> scene frames -> clips -> concat ->
captions -> mux. Re-running is cheap: the voiceover is content-hash cached, so
only changed art re-renders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# scenes.py picks its art library at import time from FACELESS_THEME, so a
# script's own "theme" has to reach the environment before that import happens.
_s = next((a for a in sys.argv[1:] if a.endswith(".json")), None)
if _s and Path(_s).exists():
    _t = json.loads(Path(_s).read_text(encoding="utf-8")).get("theme")
    if _t:
        os.environ.setdefault("FACELESS_THEME", _t)

import assemble
import voice
import voice_edge
from render import Renderer
from scenes import THEME

ENGINES = {"elevenlabs": voice, "edge": voice_edge}

ROOT = Path(__file__).parent.parent

# eleven_turbo_v2_5 bills 0.5 credits/char; Creator plan is 100k credits for $22.
USD_PER_CHAR = 0.5 * (22.0 / 100_000)


def estimate(beats: list[dict]) -> dict:
    chars = sum(len(b["say"]) for b in beats)
    words = sum(len(b["say"].split()) for b in beats)
    return {"beats": len(beats), "chars": chars, "words": words,
            "est_runtime_s": round(words / 169 * 60, 1),   # 169 wpm, measured from the genre
            "est_usd": round(chars * USD_PER_CHAR, 2)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--confirm", action="store_true", help="authorise the paid TTS step")
    ap.add_argument("--out", default=None)
    ap.add_argument("--fps", type=int, default=THEME["motion"]["fps"])
    ap.add_argument("--clean", action="store_true", help="discard cached frames first")
    ap.add_argument("--engine", choices=sorted(ENGINES), default=None,
                    help="TTS backend (default: whatever the script says, else edge)")
    args = ap.parse_args()

    spath = Path(args.script).resolve()
    doc = json.loads(spath.read_text(encoding="utf-8"))
    beats = doc["beats"]
    engine_name = args.engine or doc.get("engine", "edge")
    engine = ENGINES[engine_name]

    missing = [i for i, b in enumerate(beats) if not b.get("say") or not b.get("scene")]
    if missing:
        print(f"ERROR: beats missing 'say' or 'scene': {missing[:10]}")
        return 2

    est = estimate(beats)
    cost = est["est_usd"] if engine_name == "elevenlabs" else 0.0
    print(f"\n  {doc.get('title', spath.stem)}")
    print(f"  {est['beats']} beats · {est['words']:,} words · {est['chars']:,} chars")
    print(f"  estimated runtime ~{est['est_runtime_s']/60:.1f} min")
    print(f"  voice engine: {engine_name} · estimated cost ${cost:.2f}\n")

    if not args.confirm:
        print("  DRY RUN — nothing rendered, nothing spent.")
        print("  Re-run with --confirm to build.\n")
        return 0

    work = ROOT / "out" / f"{spath.parent.name}_{engine_name}"
    frames_root = work / "frames"
    if args.clean:
        # Clips are derived from frames, so clearing frames without clearing
        # clips leaves stale clips that the existence check below happily
        # reuses — the re-rendered art never reaches the output.
        for p in (frames_root, work / "clips"):
            if p.exists():
                shutil.rmtree(p)
        (work / "silent.mp4").unlink(missing_ok=True)
    work.mkdir(parents=True, exist_ok=True)

    t0 = time.time()

    # 1. voiceover — the only step that can cost money; content-hash cached
    vkey = "voice" if engine_name == "elevenlabs" else "voice_edge"
    kw = {}
    if engine_name == "edge":
        # Delivery pace. The genre sits near 169 wpm; default TTS runs faster.
        kw["rate"] = doc.get("rate", "+0%")
        kw["pitch"] = doc.get("pitch", "+0Hz")
    vo = engine.synthesize(beats, work, voice_id=doc.get(vkey, engine.DEFAULT_VOICE), **kw)
    timings = vo["beats"]

    # 2. scene frames
    print(f"[render] {len(beats)} scenes @ {args.fps}fps")
    r = Renderer()
    total_frames = 0
    frame_dirs: list[Path] = []
    try:
        for i, b in enumerate(beats):
            # Key the cache on the scene's content, not just its index. Editing a
            # beat's art must re-render it; a bare b0007/ would be reused happily
            # and the fix would never reach the video.
            sig = hashlib.sha1(json.dumps(b["scene"], sort_keys=True,
                                          ensure_ascii=False).encode()).hexdigest()[:8]
            d = frames_root / f"b{i:04d}_{sig}"
            if d.exists() and any(d.glob("f*.png")):
                total_frames += len(list(d.glob("f*.png")))
                frame_dirs.append(d)
                continue
            frame_dirs.append(d)
            total_frames += r.scene_frames(b["scene"], d, fps=args.fps)
            if (i + 1) % 20 == 0:
                print(f"[render]   {i+1}/{len(beats)}")
    finally:
        r.close()
    print(f"[render] {total_frames:,} frames")

    # 3. per-scene clips
    clips_dir = work / "clips"
    clips_dir.mkdir(exist_ok=True)
    clips = []
    for i, b in enumerate(beats):
        dur = max(0.4, timings[i]["end"] - timings[i]["start"])
        # Key the cache on the beat's duration. Editing a script changes the
        # voiceover timing, which must re-cut the clip even without --clean;
        # a bare c0000.mp4 would silently survive and desync the whole video.
        c = clips_dir / f"c{i:04d}_{dur:.2f}_{frame_dirs[i].name.split('_')[-1]}.mp4"
        if not c.exists():
            assemble.scene_clip(frame_dirs[i], c, dur, args.fps)
        clips.append(c)
    print(f"[clips] {len(clips)} scene clips")

    # 4. concat + captions + mux
    silent = work / "silent.mp4"
    assemble.concat(clips, silent, work)

    # Some formats burn captions, some are art-only. The theme decides.
    if THEME.get("caption", {}).get("enabled", True):
        caps = assemble.build_captions(vo["chars"], vo["times"], work / "captions.ass", vo["duration"])
    else:
        caps = None
        print("[caption] disabled by theme — art-only format")

    out = Path(args.out) if args.out else ROOT / "out" / f"{spath.parent.name}.mp4"
    music = doc.get("music")
    assemble.finish(silent, vo["audio"], caps, out,
                    music=Path(music) if music else None)

    print(f"\n  DONE  {out}")
    print(f"  {vo['duration']:.1f}s · built in {time.time()-t0:.0f}s\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
