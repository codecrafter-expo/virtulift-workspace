"""
Stage 2 - source the visuals from Pexels (Pexels License: free for commercial
use, attribution not required but recorded here anyway).

One clip per scene, de-duplicated across the whole film, preferring footage that
is at least as long as the scene so nothing has to loop visibly.

Output: assets/clips/*.mp4|jpg, out/sources.json, out/CREDITS.md
"""
from __future__ import annotations

import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).parent
CLIPS = ROOT / "assets" / "clips"
OUT = ROOT / "out"
API = "https://api.pexels.com"


def api_key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("PEXELS_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("PEXELS_API_KEY missing from .env")


KEY = api_key()
HDRS = {"Authorization": KEY}


# Queries built from the literal metaphor in a line ("padlock", "hourglass")
# come back people-free and read as generic stock. Every beat gets a person in
# frame; an object-only shot is a fallback, not a first choice.
PEOPLE = ("person", "people", "woman", "man", "doctor", "female", "male",
          "girl", "boy", "hands", "face", "portrait", "patient", "crowd",
          "couple", "nurse", "scientist", "adult")

ORIENTATION = "portrait"


def has_people_term(q: str) -> bool:
    low = q.lower()
    return any(p in low for p in PEOPLE)


def search_videos(query: str, per_page: int = 20) -> list[dict]:
    r = requests.get(f"{API}/videos/search", headers=HDRS, timeout=45,
                     params={"query": query, "per_page": per_page,
                             "orientation": ORIENTATION, "size": "medium"})
    if r.status_code != 200:
        print(f"    ! videos '{query}' -> HTTP {r.status_code}")
        return []
    return r.json().get("videos", [])


def search_photos(query: str, per_page: int = 20) -> list[dict]:
    r = requests.get(f"{API}/v1/search", headers=HDRS, timeout=45,
                     params={"query": query, "per_page": per_page,
                             "orientation": ORIENTATION, "size": "large"})
    if r.status_code != 200:
        return []
    return r.json().get("photos", [])


def best_file(video: dict) -> dict | None:
    """Smallest file that still covers 1080x1920, else the largest available."""
    files = [f for f in video.get("video_files", [])
             if f.get("width") and f.get("height") and f.get("link")]
    if not files:
        return None
    ok = [f for f in files if f["width"] >= 1080 and f["height"] >= 1920]
    if ok:
        return min(ok, key=lambda f: f["width"] * f["height"])
    return max(files, key=lambda f: f["width"] * f["height"])


def pick(candidates: list[dict], need: float, used: set[int]) -> dict | None:
    """Prefer unused footage that is long enough; break ties on shortest excess."""
    scored = []
    for v in candidates:
        if v["id"] in used or not best_file(v):
            continue
        d = v.get("duration") or 0
        # long enough is worth far more than anything else
        covers = 1 if d >= need + 0.5 else 0
        excess = abs(d - need)
        scored.append((covers, -excess, v))
    if not scored:
        return None
    scored.sort(key=lambda s: (s[0], s[1]), reverse=True)
    return scored[0][2]


def simplify(query: str) -> str:
    """Fallback: shorten the topic but never drop the person out of the frame."""
    words = query.split()
    head = " ".join(words[:2])
    if has_people_term(head):
        return head
    person = next((w for w in words if any(p in w.lower() for p in PEOPLE)),
                  "person")
    return f"{head} {person}"


def download(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 40_000:
        return True
    try:
        with requests.get(url, stream=True, timeout=180) as r:
            r.raise_for_status()
            tmp = dest.with_suffix(dest.suffix + ".part")
            with open(tmp, "wb") as fh:
                for chunk in r.iter_content(1 << 18):
                    fh.write(chunk)
            tmp.replace(dest)
        return True
    except Exception as e:                                   # noqa: BLE001
        print(f"    ! download failed {dest.name}: {e}")
        dest.with_suffix(dest.suffix + ".part").unlink(missing_ok=True)
        return False


def main():
    CLIPS.mkdir(parents=True, exist_ok=True)
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    scenes = tl["scenes"]

    used: set[int] = set()
    plan: list[dict] = []

    for sc in scenes:
        need = sc["dur"]
        q = sc["query"]
        vids = search_videos(q)
        chosen = pick(vids, need, used)
        if chosen is None:
            vids = search_videos(simplify(q))
            chosen = pick(vids, need, used)

        if chosen is not None:
            f = best_file(chosen)
            used.add(chosen["id"])
            plan.append({**sc, "media": "video", "pexels_id": chosen["id"],
                         "author": chosen["user"]["name"],
                         "author_url": chosen["user"]["url"],
                         "page": chosen["url"],
                         "src_dur": chosen.get("duration") or 0,
                         "w": f["width"], "h": f["height"],
                         "url": f["link"],
                         "file": str(CLIPS / f"v{chosen['id']}.mp4")})
        else:
            photos = [p for p in search_photos(q) if p["id"] not in used] \
                     or [p for p in search_photos(simplify(q)) if p["id"] not in used]
            if not photos:
                print(f"    !! nothing for '{q}' (scene {sc['index']})")
                plan.append({**sc, "media": "none"})
                continue
            p = photos[0]
            used.add(p["id"])
            plan.append({**sc, "media": "photo", "pexels_id": p["id"],
                         "author": p["photographer"],
                         "author_url": p["photographer_url"],
                         "page": p["url"], "src_dur": 0,
                         "w": p["width"], "h": p["height"],
                         "url": p["src"]["original"],
                         "file": str(CLIPS / f"p{p['id']}.jpg")})

        m = plan[-1]
        tag = m["media"]
        print(f"  [{sc['index']+1:2d}/{len(scenes)}] {need:5.1f}s need | "
              f"{tag:5s} {m.get('src_dur',0):>3}s | {q}")

    # ---- download in parallel ---------------------------------------------
    jobs = [(p["url"], Path(p["file"])) for p in plan if p.get("url")]
    print(f"\ndownloading {len(jobs)} files ...")
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(lambda j: download(*j), jobs))
    print(f"  {sum(results)}/{len(results)} ok")

    for p in plan:
        if p.get("file"):
            p["have"] = Path(p["file"]).exists()

    (OUT / "sources.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")

    # ---- credits -----------------------------------------------------------
    lines = ["# Visual sources",
             "",
             "All footage and stills from **Pexels**, used under the "
             "[Pexels License](https://www.pexels.com/license/) "
             "(free for commercial use; attribution not required, given here anyway).",
             ""]
    seen = set()
    for p in plan:
        pid = p.get("pexels_id")
        if not pid or pid in seen:
            continue
        seen.add(pid)
        lines.append(f"- {p['media']} `{pid}` — {p['author']} — {p['page']}")
    lines += ["", "Narration: Microsoft Edge neural TTS (en-US-AndrewNeural).", ""]
    (OUT / "CREDITS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"credits: {len(seen)} unique sources -> out/CREDITS.md")

    peopled = sum(1 for p in plan if has_people_term(p.get("query", "")))
    print(f"people-biased queries: {peopled}/{len(plan)}  "
          f"(object-only fallbacks: {len(plan) - peopled})")


if __name__ == "__main__":
    main()
