"""
Re-burn captions onto an already-rendered video.

Captions are applied at the final mux stage, so changing caption style or
position never requires re-rendering the scene frames — it reuses the cached
`silent.mp4` and the cached voiceover. Minutes instead of an hour.

    python remux.py itch spider1_bite ...
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("FACELESS_THEME", "theme_stick.json")
sys.path.insert(0, str(Path(__file__).parent))

import assemble
import voice_edge

ROOT = Path(__file__).parent.parent


def remux(name: str) -> None:
    work = ROOT / "out" / f"{name}_edge"
    silent = work / "silent.mp4"
    script = ROOT / "projects" / name / "script.json"
    if not silent.exists():
        print(f"  {name}: no silent.mp4 — needs a full build first")
        return
    doc = json.loads(script.read_text(encoding="utf-8"))
    vo = voice_edge.synthesize(doc["beats"], work,
                               voice_id=doc.get("voice_edge", voice_edge.DEFAULT_VOICE),
                               rate=doc.get("rate", "+0%"))
    caps = assemble.build_captions(vo["chars"], vo["times"], work / "captions.ass",
                                   vo["duration"])
    assemble.finish(silent, vo["audio"], caps, ROOT / "out" / f"{name}.mp4",
                    music=Path(doc["music"]) if doc.get("music") else None)
    print(f"  {name}: re-muxed")


if __name__ == "__main__":
    for n in sys.argv[1:]:
        remux(n)
