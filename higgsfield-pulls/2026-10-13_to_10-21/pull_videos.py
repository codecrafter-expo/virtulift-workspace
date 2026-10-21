"""Pull Higgsfield video renders for the tracked windows into one reviewable folder.

Windows are local (America/New_York, EDT in October 2026). Add a date to WINDOW and
re-run; already-downloaded files are kept.
"""
import datetime
import hashlib
import json
import re
import subprocess
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIDEOS = HERE / "videos"
JOBS = HERE / "video_jobs.json"
EDT = datetime.timezone(datetime.timedelta(hours=-4))  # EDT, in effect Oct 2026

WINDOW = {
    "2026-10-13": "13-14 Oct",
    "2026-10-14": "13-14 Oct",
    "2026-10-20": "20-21 Oct",
    "2026-10-21": "20-21 Oct",
}
SESSION_ORDER = ["20-21 Oct", "13-14 Oct"]

# job id prefix -> (role, production, note). Resolved from the production ledgers,
# not guessed from duration.
LABELS = {
    "2414c18c": ("final", "siim-land-2026-10-20/final20",
                 "Source-faithful 20s talking UGC; shipped as celeste-superfoods-style-20s.mp4"),
    "b06d17e7": ("final", "celeste 2026-10-21-selfie-story",
                 "30s native 1080p selfie story (main render)"),
    "cdb83a65": ("final-component", "celeste 2026-10-21-selfie-story",
                 "4s phone-placement bridge; replaced the defective table transition"),
    "d33a2aff": ("final", "celeste 2026-10-21-leggings-reveal",
                 "Revision 2 narration render; stage = pending voice selection"),
    "649aa4bb": ("draft", "siim-land-2026-10-20", "15s draft batch"),
    "3bfeb0b9": ("draft", "siim-land-2026-10-20", "15s draft batch"),
    "2f3d7897": ("draft", "siim-land-2026-10-20", "15s draft batch"),
    "db644928": ("draft", "siim-land-2026-10-20", "15s draft batch (blocked)"),
}
ROLE_RANK = {"final": 0, "final-component": 1, "draft": 2, "unlinked": 3}

# Ordered concept rules, matched against the full prompt. First hit wins, so the
# specific patterns sit above the general ones.
CONCEPTS = [
    ('C01 "Comment Reply" — 3-part sequence', r"SEGMENT \d+ OF 3"),
    ("Unboxing — ivory rigid box", r"packaging only|rigid apparel box"),
    ("Multi-look wardrobe run", r"GYM SET|CITY STREET"),
    ("Home-look outfit change", r"HOME LOOK"),
    ("Pilates look", r"PILATES LOOK"),
    ("Model + legging", r"=\s*GIRL"),
    ("Face-reference test", r"WOMAN FACE|=\s*WOMAN\b"),
    ("Product-only garment film", r"=\s*GARMENT|=\s*LEGGING"),
    ("Full-length single-shot attempt", r"REF.?A \((person|character)\)"),
    ("Frame-join bridge", r"joining the supplied exact start and end frames"),
    ("Talking-presenter UGC", r"talking-presenter|phone-camera UGC|spoken English"),
    ("Staged direct-response spot", r"direct-response product video|REFERENCE ROLES"),
    ("Model turnaround",
     r"defines ONE adult female model|defines ONLY the fictional adult woman|exact identity"),
    ("Product advertisement", r"product advertisement"),
]


def concept_of(prompt):
    for name, pattern in CONCEPTS:
        if re.search(pattern, prompt, re.IGNORECASE):
            return name
    return "Uncategorised"


def probe(path):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,duration",
             "-show_entries", "format=duration",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=120,
        ).stdout
        d = json.loads(out)
        st = (d.get("streams") or [{}])[0]
        dur = st.get("duration") or d.get("format", {}).get("duration")
        return {
            "width": st.get("width"),
            "height": st.get("height"),
            "duration_seconds": round(float(dur), 2) if dur else None,
        }
    except Exception as exc:  # noqa: BLE001 - probe is best-effort metadata
        return {"probe_error": str(exc)[:120]}


def main():
    jobs = json.loads(JOBS.read_text(encoding="utf-8"))
    VIDEOS.mkdir(parents=True, exist_ok=True)

    records = []
    for job in jobs:
        created = datetime.datetime.fromisoformat(
            job["created_at"].replace("Z", "+00:00")
        ).astimezone(EDT)
        day = created.strftime("%Y-%m-%d")
        if day not in WINDOW:
            continue

        short = job["id"][:8]
        role, production, note = LABELS.get(
            short, ("unlinked", None, "Not referenced by any tracked production")
        )
        params = job.get("params", {})
        prompt = " ".join((params.get("prompt") or "").split())
        refs = sum(1 for m in (params.get("medias") or []) if m.get("role") == "image")
        rec = {
            "job_id": job["id"],
            "short_id": short,
            "session": WINDOW[day],
            "created_local": created.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "created_utc": job["created_at"],
            "status": job["status"],
            "model": job.get("display_name"),
            "job_type": job.get("job_type"),
            "role": role,
            "concept": concept_of(prompt),
            "reference_images": refs,
            "production": production,
            "note": note,
            "requested_duration": params.get("duration"),
            "aspect_ratio": params.get("aspect_ratio"),
            "prompt_excerpt": prompt[:300],
            "result_url": job.get("result_url"),
            "file": None,
        }

        if job["status"] == "completed" and job.get("result_url"):
            name = f"{created:%m%d_%H%M}_{role}_{short}.mp4"
            out = VIDEOS / name
            legacy = VIDEOS / f"{created:%H%M}_{role}_{short}.mp4"
            if legacy.exists() and not out.exists():
                legacy.rename(out)  # name scheme gained a date once the window widened
            if not out.exists() or out.stat().st_size == 0:
                print(f"downloading {name} ...", flush=True)
                req = urllib.request.Request(
                    job["result_url"], headers={"User-Agent": "higgsfield-pull/1.0"}
                )
                with urllib.request.urlopen(req, timeout=300) as resp, open(out, "wb") as fh:
                    while chunk := resp.read(1 << 20):
                        fh.write(chunk)
            else:
                print(f"have {name}", flush=True)
            data = out.read_bytes()
            rec["file"] = name
            rec["bytes"] = len(data)
            rec["sha256"] = hashlib.sha256(data).hexdigest()
            rec.update(probe(out))
        records.append(rec)

    records.sort(key=lambda r: (ROLE_RANK[r["role"]], r["created_local"]))
    downloaded = [r for r in records if r["file"]]
    by_session = {}
    for s in SESSION_ORDER:
        rows = [r for r in records if r["session"] == s]
        by_session[s] = {
            "jobs": len(rows),
            "videos": sum(1 for r in rows if r["file"]),
            "blocked": sum(1 for r in rows if r["status"] == "nsfw"),
        }

    manifest = {
        "pulled_at": datetime.datetime.now(EDT).strftime("%Y-%m-%d %H:%M:%S %Z"),
        "account": "mory.keita@virtulift.net",
        "source": "higgsfield generate list --video --size 100 --json (CLI 1.2.2)",
        "window_local": "13-14 and 20-21 October 2026, America/New_York (EDT)",
        "session_order": SESSION_ORDER,
        "coverage_note": (
            "The CLI caps a page at 100 jobs and offers no offset flag. The single page is "
            "strictly descending and reaches back to 2026-01-12, so it covers these windows in "
            "full. No video job exists on 2026-10-20 local; the 20-21 Oct set all falls on the "
            "21st between 00:59 and 03:52. Nothing was rendered on 15-19 October."
        ),
        "totals": {
            "jobs_in_window": len(records),
            "completed_with_video": len(downloaded),
            "blocked_nsfw": sum(1 for r in records if r["status"] == "nsfw"),
            "failed": sum(1 for r in records if r["status"] == "failed"),
            "production_finals": sum(1 for r in records if r["role"].startswith("final")),
            "bytes_downloaded": sum(r.get("bytes", 0) for r in downloaded),
        },
        "by_session": by_session,
        "videos": records,
    }
    (HERE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\n{len(downloaded)} files, {manifest['totals']['bytes_downloaded'] / 1e6:.1f} MB")
    for s, v in by_session.items():
        print(f"  {s}: {v['videos']} videos of {v['jobs']} jobs")


if __name__ == "__main__":
    main()
