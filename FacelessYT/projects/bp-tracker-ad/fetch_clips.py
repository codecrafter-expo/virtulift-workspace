"""Fetch CC0/Pexels-licensed vertical clips for the BP-tracker ad.

Key is read from atkins-doc/.env at runtime and never printed.
Writes SOURCES.md with per-asset attribution (required by the build checklist
in FacelessYT/MEDICAL_SHORT_FORMAT.md section 5).
"""
import json
import os
import pathlib
import re
import sys

import requests

PROJ = pathlib.Path(__file__).parent
CLIPS = PROJ / "clips"
ENV = pathlib.Path(r"C:\Users\keita\OneDrive\Desktop\atkins-doc\.env")


def load_key():
    for line in ENV.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip().startswith("PEXELS_API_KEY"):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("PEXELS_API_KEY not found in .env")


# slot -> (query, min_seconds)
# Object/hands-first for anything with negative connotation, so no identifiable
# person is ever portrayed as having a condition or a vice.
SLOTS = {
    "hook":      "blood pressure monitor measuring",
    "r1_age":    "senior man portrait smiling",
    "r2_family": "family eating dinner together",
    "r3_salt":   "salt sprinkling food cooking",
    "r4_weight": "fast food burger fries",
    "r5_sitting": "person sitting desk computer working",
    "r6_alcohol": "pouring beer glass bar",
    "r7_smoking": "cigarette smoke ashtray",
    "r8_stress": "traffic jam city rush hour",
    "pivot":     "doctor patient blood pressure cuff arm",
}

KEY = load_key()
HDRS = {"Authorization": KEY}
sources = []

for slot, query in SLOTS.items():
    r = requests.get(
        "https://api.pexels.com/videos/search",
        headers=HDRS,
        params={"query": query, "orientation": "portrait",
                "size": "medium", "per_page": 8},
        timeout=60,
    )
    if r.status_code != 200:
        print(f"[{slot}] HTTP {r.status_code} {r.text[:160]}")
        continue
    vids = r.json().get("videos", [])
    if not vids:
        print(f"[{slot}] NO RESULTS for '{query}'")
        continue

    # prefer >=4s so we can pick a clean 2s window, and tallest available file
    vids.sort(key=lambda v: (v.get("duration", 0) < 4, -v.get("height", 0)))
    v = vids[0]
    files = [f for f in v["video_files"] if f.get("height")]
    files.sort(key=lambda f: abs(f["height"] - 1920))
    src = files[0]

    dest = CLIPS / f"{slot}.mp4"
    with requests.get(src["link"], stream=True, timeout=300) as dl:
        dl.raise_for_status()
        with open(dest, "wb") as fh:
            for chunk in dl.iter_content(1 << 16):
                fh.write(chunk)

    sources.append({
        "slot": slot, "query": query, "pexels_id": v["id"],
        "page": v["url"], "author": v["user"]["name"],
        "author_url": v["user"]["url"],
        "res": f'{src["width"]}x{src["height"]}',
        "duration_s": v.get("duration"),
    })
    print(f"[{slot}] {src['width']}x{src['height']} {v.get('duration')}s  {v['url']}")

(PROJ / "sources.json").write_text(json.dumps(sources, indent=2), encoding="utf-8")

md = ["# Asset sources", "",
      "All video assets licensed under the **Pexels License** "
      "(free for commercial use, no attribution required). "
      "Attribution recorded here voluntarily as claim defence.", ""]
for s in sources:
    md.append(f"- **{s['slot']}** — [Pexels #{s['pexels_id']}]({s['page']}) "
              f"by [{s['author']}]({s['author_url']}) — {s['res']}, {s['duration_s']}s "
              f"— query: `{s['query']}`")
md += ["", "## Generated assets", "",
       "- App UI panel, all captions, end card — rendered in code "
       "(`build_gfx.py`), original work, no third-party license.",
       "- Voiceover — Microsoft edge-tts, synthetic narration.", ""]
(PROJ / "SOURCES.md").write_text("\n".join(md), encoding="utf-8")
print(f"\n{len(sources)}/{len(SLOTS)} clips downloaded")
