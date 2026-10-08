"""
Build every kids episode and deliver it to the loop-stream source folder.

  python build_library.py              # dry run: episode list, frame estimate, time
  python build_library.py --confirm    # build (long; resumable — see below)
  python build_library.py --confirm --only letters   # just one family

RESUMABLE. The voiceover is content-hash cached and clips are cached on
(index, duration), so killing this and re-running picks up where it stopped.
Only episodes whose final mp4 is missing get built.

RUNTIME. Rendering is the bottleneck — roughly 4-5 Playwright screenshots per
second on this machine, and the full library is ~80,000 frames. Budget about
five hours for a cold build. Run it overnight; it costs nothing but time
(edge TTS is free, all art is local SVG).

DELIVERY. Finished episodes are copied to the loop channel's source folder,
where 1_normalize.ps1 picks them up.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
FACELESS = HERE.parent.parent
ENGINE = FACELESS / "engine"
EPISODES = HERE / "episodes"
DELIVER = Path(r"C:\yt-loop-media\source")

FAMILIES = ("count", "colours", "shapes", "animals", "letters")


def episode_dirs(only: str | None) -> list[Path]:
    ds = sorted(d for d in EPISODES.iterdir() if d.is_dir() and (d / "script.json").exists())
    if only:
        ds = [d for d in ds if d.name.startswith(only)]
    return ds


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--confirm", action="store_true", help="actually build")
    ap.add_argument("--only", default=None, help=f"family prefix: {', '.join(FAMILIES)}")
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()

    dirs = episode_dirs(args.only)
    if not dirs:
        print(f"\n  No episodes found in {EPISODES} — run generate.py first.\n")
        return 1

    done = [d for d in dirs if (FACELESS / "out" / f"{d.name}.mp4").exists()]
    todo = [d for d in dirs if d not in done]

    print(f"\n  {len(dirs)} episodes · {len(done)} already built · {len(todo)} to build")
    print(f"  theme: theme_kids.json · voice: edge (free) · cost $0.00")
    if todo:
        print(f"  estimated build time ~{len(todo)*4.4:.0f} min "
              f"({len(todo)*4.4/60:.1f} h) — resumable, safe to interrupt")
    print(f"  delivering to {DELIVER}\n")

    if not args.confirm:
        for d in dirs[:10]:
            mark = "built" if d in done else "  -  "
            print(f"    [{mark}] {d.name}")
        if len(dirs) > 10:
            print(f"    ... and {len(dirs)-10} more")
        print("\n  DRY RUN — nothing built. Re-run with --confirm.\n")
        return 0

    DELIVER.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, FACELESS_THEME="theme_kids.json")
    t0 = time.time()
    built, failed = 0, []

    for i, d in enumerate(dirs, 1):
        out = FACELESS / "out" / f"{d.name}.mp4"
        if not out.exists():
            print(f"  [{i}/{len(dirs)}] building {d.name} ...", flush=True)
            p = subprocess.run(
                [sys.executable, "build.py", str(d / "script.json"), "--confirm",
                 "--fps", str(args.fps)],
                cwd=str(ENGINE), env=env, capture_output=True, text=True)
            if p.returncode != 0 or not out.exists():
                failed.append(d.name)
                tail = "\n".join((p.stderr or p.stdout).strip().splitlines()[-6:])
                print(f"        FAILED\n{tail}\n")
                continue
            built += 1
        else:
            print(f"  [{i}/{len(dirs)}] {d.name} already built", flush=True)

        dest = DELIVER / f"{d.name}.mp4"
        if not dest.exists() or dest.stat().st_size != out.stat().st_size:
            shutil.copy2(out, dest)

    mins = (time.time() - t0) / 60
    delivered = list(DELIVER.glob("*.mp4"))
    print(f"\n  built {built} · failed {len(failed)} · {mins:.1f} min")
    if failed:
        print("  failed episodes:")
        for f in failed:
            print(f"    - {f}")
    print(f"  {len(delivered)} episodes in {DELIVER}\n")
    print("  Next, from the loop-stream project:")
    print("    .\\1_normalize.ps1")
    print("    .\\2_build_playlist.ps1 -Shuffle")
    print("    .\\3_stream.ps1\n")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
