"""Build the posting schedule.

The queue is the single source of truth: every later command reads and writes
state/queue.json and nothing else. Building a queue contacts no network and
posts nothing -- it is safe to run and re-run.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path

from . import config

VIDEO_SUFFIXES = {".mp4", ".mov", ".m4v"}

PLATFORM_TAG = {"instagram": "ig", "facebook": "fb"}


# ---------------------------------------------------------------- videos ----

def find_videos(folder: Path) -> list[Path]:
    if not folder.is_dir():
        raise SystemExit(f"No such folder: {folder}")
    found = [p for p in sorted(folder.iterdir())
             if p.is_file() and p.suffix.lower() in VIDEO_SUFFIXES]
    if not found:
        raise SystemExit(
            f"No videos in {folder}. Drop the .mp4 files there, or pass --videos <folder>."
        )
    return found


def probe(path: Path) -> dict:
    """Read duration, dimensions and codecs. Returns {} when ffprobe is absent."""
    if not shutil.which("ffprobe"):
        return {}
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        data = json.loads(out.stdout or "{}")
    except (subprocess.SubprocessError, ValueError):
        return {}
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    audio = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    try:
        duration = float(fmt.get("duration") or video.get("duration") or 0)
    except (TypeError, ValueError):
        duration = 0.0
    width = int(video.get("width") or 0)
    height = int(video.get("height") or 0)
    return {
        "duration": round(duration, 2),
        "width": width,
        "height": height,
        "aspect": round(width / height, 3) if width and height else None,
        "vcodec": video.get("codec_name"),
        "acodec": audio.get("codec_name"),
        "has_audio": bool(audio),
        "size_bytes": path.stat().st_size,
    }


def video_warnings(path: Path, meta: dict, platforms: list[str]) -> list[str]:
    out = []
    if not meta:
        return out
    dur = meta.get("duration") or 0
    if "instagram" in platforms:
        if dur and dur < config.IG_REEL_MIN_SECONDS:
            out.append(f"{dur}s is under Instagram's {config.IG_REEL_MIN_SECONDS}s minimum")
        if dur and dur > config.IG_REEL_MAX_SECONDS:
            out.append(f"{dur}s is over Instagram's {config.IG_REEL_MAX_SECONDS}s reel maximum")
        if meta.get("size_bytes", 0) > config.IG_MAX_BYTES:
            out.append(f"{meta['size_bytes'] / 1e6:.0f} MB is over Instagram's 1 GB limit")
        if meta.get("vcodec") and meta["vcodec"] not in ("h264", "hevc"):
            out.append(f"video codec {meta['vcodec']} may be rejected (h264 is safe)")
        if not meta.get("has_audio"):
            out.append("no audio track -- reels without audio often underperform")
    aspect = meta.get("aspect")
    if aspect and not (0.5 < aspect < 0.6):
        out.append(f"aspect {aspect} is not 9:16 (0.5625) -- it will be cropped or padded")
    return out


# -------------------------------------------------------------- captions ----

def load_captions(project_dir: Path) -> dict:
    """captions.csv (filename,caption) or captions.json ({filename: caption})."""
    csv_path = project_dir / "captions.csv"
    json_path = project_dir / "captions.json"
    if json_path.is_file():
        return json.loads(json_path.read_text(encoding="utf-8"))
    if csv_path.is_file():
        out = {}
        with csv_path.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                keys = {k.lower().strip(): v for k, v in row.items() if k}
                name = keys.get("filename") or keys.get("file") or keys.get("video")
                if name:
                    out[name.strip()] = (keys.get("caption") or "").strip()
        return out
    return {}


# ----------------------------------------------------------------- slots ----

def parse_times(spec: str) -> list[dt.time]:
    out = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        try:
            hh, mm = chunk.split(":")
            out.append(dt.time(int(hh), int(mm)))
        except ValueError as exc:
            raise SystemExit(f"Bad time {chunk!r}; use HH:MM, e.g. 09:00,13:30,18:00") from exc
    if not out:
        raise SystemExit("No posting times given; use --times 09:00,13:00,18:00")
    return sorted(out)


def build_slot_times(start: dt.date, times: list[dt.time], count: int, tz) -> list[dt.datetime]:
    """count datetimes, filling each day's times in order before moving on."""
    out: list[dt.datetime] = []
    day = start
    guard = 0
    while len(out) < count and guard < 3650:
        for t in times:
            if len(out) >= count:
                break
            out.append(dt.datetime.combine(day, t, tzinfo=tz))
        day += dt.timedelta(days=1)
        guard += 1
    return out


def validate_window(slots: list[dict], now: dt.datetime) -> list[str]:
    problems = []
    for s in slots:
        when = dt.datetime.fromisoformat(s["publish_at_utc"].replace("Z", "+00:00"))
        lead = (when - now).total_seconds()
        if lead < config.FB_MIN_LEAD_SECONDS:
            problems.append(
                f"{s['slot_id']} ({s['publish_at_local']}) is less than 10 minutes out; "
                "Facebook rejects that. Push --start later."
            )
        if s["platform"] == "facebook" and lead > config.FB_MAX_LEAD_SECONDS:
            problems.append(
                f"{s['slot_id']} ({s['publish_at_local']}) is more than 6 months out; "
                "Facebook rejects that."
            )
    # Instagram rolling-24h cap
    ig = sorted(
        (dt.datetime.fromisoformat(s["publish_at_utc"].replace("Z", "+00:00"))
         for s in slots if s["platform"] == "instagram")
    )
    for i, when in enumerate(ig):
        window = [w for w in ig[i:] if (w - when).total_seconds() < 86400]
        if len(window) > config.IG_DAILY_LIMIT:
            problems.append(
                f"{len(window)} Instagram posts fall inside 24h from "
                f"{when:%Y-%m-%d %H:%M}Z; the API cap is {config.IG_DAILY_LIMIT}."
            )
            break
    return problems


def build(
    videos: list[Path],
    accounts: list[dict],
    platforms: list[str],
    times: list[dt.time],
    start: dt.date,
    placement: str,
    captions: dict,
    tz,
) -> dict:
    slots: list[dict] = []
    when_list = build_slot_times(start, times, len(videos), tz)
    now = dt.datetime.now(dt.timezone.utc)

    for index, (path, when_local) in enumerate(zip(videos, when_list), start=1):
        meta = probe(path)
        caption = captions.get(path.name, "")
        when_utc = when_local.astimezone(dt.timezone.utc)
        for platform in platforms:
            account = next(
                (a for a in accounts if (a.get("ig_id") if platform == "instagram" else a.get("page_id"))),
                None,
            )
            if account is None:
                continue
            slots.append(
                {
                    "slot_id": f"{index:03d}-{PLATFORM_TAG.get(platform, platform[:2])}",
                    "video": str(path),
                    "video_name": path.name,
                    "platform": platform,
                    "placement": placement,
                    "caption": caption,
                    "page_id": account.get("page_id"),
                    "page_name": account.get("page_name"),
                    "ig_id": account.get("ig_id"),
                    "ig_username": account.get("ig_username"),
                    "publish_at_utc": when_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "publish_at_local": when_local.strftime("%Y-%m-%d %H:%M %Z"),
                    "public_url": None,
                    "status": "pending",
                    "remote_id": None,
                    "attempts": 0,
                    "last_error": None,
                    "video_meta": meta,
                    "warnings": video_warnings(path, meta, platforms),
                }
            )

    queue = {
        "created_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timezone": str(tz),
        "platforms": platforms,
        "placement": placement,
        "armed": False,
        "slots": slots,
    }
    queue["problems"] = validate_window(slots, now)
    return queue


# ------------------------------------------------------------- persistence --

def save(queue: dict) -> None:
    config.ensure_state()
    config.QUEUE_PATH.write_text(json.dumps(queue, indent=2), encoding="utf-8")


def load() -> dict:
    if not config.QUEUE_PATH.is_file():
        raise SystemExit("No queue yet. Run 'plan' first.")
    return json.loads(config.QUEUE_PATH.read_text(encoding="utf-8"))


def save_atomic(queue: dict) -> None:
    """Write through a temp file so a crash cannot truncate the queue."""
    config.ensure_state()
    tmp = config.QUEUE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(queue, indent=2), encoding="utf-8")
    tmp.replace(config.QUEUE_PATH)


# ---------------------------------------------------------------- display ---

def render(queue: dict) -> str:
    lines = []
    slots = queue["slots"]
    lines.append(f"Queue built {queue['created_at']}  timezone {queue['timezone']}")
    lines.append(f"{len(slots)} slot(s)  placement={queue['placement']}  "
                 f"armed={queue['armed']}")
    lines.append("")
    header = f"{'slot':<9} {'when (local)':<22} {'platform':<10} {'target':<22} {'video':<28} status"
    lines.append(header)
    lines.append("-" * len(header))
    for s in slots:
        target = (f"@{s['ig_username']}" if s["platform"] == "instagram"
                  else (s["page_name"] or s["page_id"] or "?"))
        lines.append(
            f"{s['slot_id']:<9} {s['publish_at_local']:<22} {s['platform']:<10} "
            f"{str(target)[:22]:<22} {s['video_name'][:28]:<28} {s['status']}"
        )
        if s["caption"]:
            lines.append(f"{'':<9} caption: {s['caption'][:90]}")
        else:
            lines.append(f"{'':<9} caption: (none)")
        for w in s.get("warnings", []):
            lines.append(f"{'':<9} warn:    {w}")
        if s.get("last_error"):
            lines.append(f"{'':<9} error:   {s['last_error']}")
    if queue.get("problems"):
        lines.append("")
        lines.append("PROBLEMS -- arm will refuse until these are fixed:")
        for p in queue["problems"]:
            lines.append(f"  - {p}")
    return "\n".join(lines)
