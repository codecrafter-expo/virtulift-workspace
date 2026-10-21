"""Pull Higgsfield video renders for 2026-10-20/21 (local) into one reviewable folder."""
import datetime
import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

SCRATCH = Path(
    r"C:\Users\keita\AppData\Local\Temp\claude"
    r"\C--Users-keita-OneDrive-Desktop--claude-worktrees-higgsfields-final-videos-e3595f"
    r"\3f99ecea-15ac-414a-8122-f7a1e11008cd\scratchpad"
)
DEST = Path(
    r"C:\Users\keita\OneDrive\Desktop\.claude\worktrees"
    r"\higgsfields-final-videos-e3595f\higgsfield-pulls\2026-10-21"
)
VIDEOS = DEST / "videos"
EDT = datetime.timezone(datetime.timedelta(hours=-4))  # EDT, in effect Oct 2026

# job id prefix -> (role, production, note)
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
    jobs = json.loads((SCRATCH / "video_jobs.json").read_text(encoding="utf-8"))
    VIDEOS.mkdir(parents=True, exist_ok=True)

    records = []
    for job in jobs:
        created = datetime.datetime.fromisoformat(
            job["created_at"].replace("Z", "+00:00")
        ).astimezone(EDT)
        if created.strftime("%Y-%m-%d") not in ("2026-10-20", "2026-10-21"):
            continue

        short = job["id"][:8]
        role, production, note = LABELS.get(short, ("unlinked", None, "Not referenced by any tracked production"))
        params = job.get("params", {})
        prompt = (params.get("prompt") or "").strip()
        rec = {
            "job_id": job["id"],
            "short_id": short,
            "created_local": created.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "created_utc": job["created_at"],
            "status": job["status"],
            "model": job.get("display_name"),
            "job_type": job.get("job_type"),
            "role": role,
            "production": production,
            "note": note,
            "requested_duration": params.get("duration"),
            "aspect_ratio": params.get("aspect_ratio"),
            "requested_height": params.get("height"),
            "prompt_excerpt": " ".join(prompt.split())[:300],
            "result_url": job.get("result_url"),
            "file": None,
        }

        if job["status"] == "completed" and job.get("result_url"):
            name = f"{created:%H%M}_{role}_{short}.mp4"
            out = VIDEOS / name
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
    manifest = {
        "pulled_at": datetime.datetime.now(EDT).strftime("%Y-%m-%d %H:%M:%S %Z"),
        "account": "mory.keita@virtulift.net",
        "source": "higgsfield generate list --video --size 100 --json (CLI 1.2.2)",
        "window_local": "2026-10-20 00:00 through 2026-10-21 23:59 America/New_York (EDT)",
        "coverage_note": (
            "The CLI caps a page at 100 jobs and offers no offset flag. The single page is "
            "strictly descending and reaches back to 2026-01-12, so it covers this window in full. "
            "No video job exists on 2026-10-20 local; all 25 fall on 2026-10-21 between 00:59 and 03:52."
        ),
        "totals": {
            "jobs_in_window": len(records),
            "completed_with_video": len(downloaded),
            "blocked_nsfw": sum(1 for r in records if r["status"] == "nsfw"),
            "failed": sum(1 for r in records if r["status"] == "failed"),
            "production_finals": sum(1 for r in records if r["role"].startswith("final")),
            "bytes_downloaded": sum(r.get("bytes", 0) for r in downloaded),
        },
        "videos": records,
    }
    (DEST / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\n{len(downloaded)} files, {manifest['totals']['bytes_downloaded']/1e6:.1f} MB")
    print(f"manifest -> {DEST / 'manifest.json'}")


if __name__ == "__main__":
    main()
