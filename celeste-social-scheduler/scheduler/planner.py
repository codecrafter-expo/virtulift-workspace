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

def find_videos(sources: Path | list[Path]) -> list[Path]:
    """Collect videos from one or more folders (or explicit files).

    Folders are read in the order given and sorted by filename within each, so
    posting order is predictable: name files in the order you want them to go
    out, and list the folders in the order you want them used.
    """
    if isinstance(sources, (str, Path)):
        sources = [Path(sources)]
    found: list[Path] = []
    seen: set[str] = set()
    for source in sources:
        # Absolute from here on. A relative path survives the interactive
        # commands, which run from the project directory, and then breaks in
        # the scheduled task: run_task.pyw deliberately sets no working
        # directory, so Task Scheduler hands the runner C:\Windows\System32
        # and a path like videos/batch39/x.mp4 resolves to nothing.
        source = Path(source).resolve()
        if source.is_file():
            candidates = [source]
        elif source.is_dir():
            candidates = [p for p in sorted(source.iterdir())
                          if p.is_file() and p.suffix.lower() in VIDEO_SUFFIXES]
        else:
            raise SystemExit(f"No such file or folder: {source}")
        for path in candidates:
            # Guard against the same clip being listed twice under two paths.
            key = path.name.lower()
            if key in seen:
                print(f"  skipping duplicate filename: {path.name}")
                continue
            seen.add(key)
            found.append(path)
    if not found:
        raise SystemExit(
            f"No videos found in {', '.join(str(s) for s in sources)}. "
            "Drop .mp4 files there, or pass --videos <folder>."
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
        # AAC comes in several profiles and Instagram only takes AAC-LC. ffprobe
        # reports "LC", "HE-AAC" or "HE-AACv2" here; the last two are rejected at
        # container-processing time with error 2207076, long after the file has
        # been accepted everywhere else, so it is worth recording.
        "aprofile": audio.get("profile"),
        # Meta's reel specs quote 48 kHz. Recorded so a mismatch is visible at
        # plan time; on its own it is not known to cause a rejection.
        "arate": int(audio["sample_rate"]) if (audio.get("sample_rate") or "").isdigit() else None,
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
        profile = (meta.get("aprofile") or "").upper()
        if meta.get("acodec") == "aac" and profile and not profile.startswith("LC"):
            out.append(
                f"audio is AAC {meta['aprofile']}, not AAC-LC -- Instagram will "
                "reject this with error 2207076; run 'normalise' to fix it"
            )
        rate = meta.get("arate")
        if rate and rate != 48000:
            out.append(
                f"audio is {rate} Hz; Meta's reel specs quote 48000 Hz -- "
                "'normalise' resamples it. Not known to cause a rejection on "
                "its own, so this is a note rather than a blocker"
            )
    aspect = meta.get("aspect")
    if aspect and not (0.5 < aspect < 0.6):
        out.append(f"aspect {aspect} is not 9:16 (0.5625) -- it will be cropped or padded")
    return out


# -------------------------------------------------------------- captions ----

# A render's de-branding status, taken from the folder it sits in. Posting a
# competitor's logo on the Celeste account is the one unrecoverable mistake
# this project can make, so the status travels with the slot rather than
# living in someone's memory of which folder was which.
#
# "cleared" is the only value arm will accept. Nothing earns it from a
# detector reporting nothing: it takes a verifier that looked at the frames.
LOGO_STATUS_BY_FOLDER = {
    "cleared": "cleared",
    "a-unverified": "unverified",
    "b-no-review-data": "never-reviewed",
    "c-confirmed-marks": "confirmed-mark",
}


def logo_status(path: Path) -> str:
    """What the review record says about this file, via its parent folder.

    An unrecognised folder is "unknown", which arm also refuses. Defaulting to
    cleared would mean a file dropped anywhere at all could post.
    """
    return LOGO_STATUS_BY_FOLDER.get(path.parent.name, "unknown")


def load_captions(project_dir: Path) -> dict:
    """Captions keyed by filename, each a {platform: text} mapping.

    captions.csv columns: filename, caption, and optionally caption_ig and
    caption_fb. The per-platform columns win where present, so a caption can
    say "link in bio" on Instagram and "link below" on Facebook. captions.json
    may map a filename to a string or to {"instagram": ..., "facebook": ...}.
    """
    csv_path = project_dir / "captions.csv"
    json_path = project_dir / "captions.json"

    def norm(value) -> dict:
        if isinstance(value, dict):
            return {k.lower(): (v or "").strip() for k, v in value.items()}
        return {"default": (value or "").strip()}

    if json_path.is_file():
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        return {k: norm(v) for k, v in raw.items()}

    if csv_path.is_file():
        out = {}
        with csv_path.open(encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                keys = {k.lower().strip(): v for k, v in row.items() if k}
                name = keys.get("filename") or keys.get("file") or keys.get("video")
                if not name:
                    continue
                entry = {"default": (keys.get("caption") or "").strip()}
                if keys.get("caption_ig"):
                    entry["instagram"] = keys["caption_ig"].strip()
                if keys.get("caption_fb"):
                    entry["facebook"] = keys["caption_fb"].strip()
                out[name.strip()] = entry
        return out
    return {}


def with_link(caption: str, url: str) -> str:
    """Guarantee the product URL is in the caption.

    The CTA wording lives in captions.csv, but relying on 25 hand-written rows
    all remembering the URL is how a batch goes out pointing at nothing. If a
    caption already carries a link it is left exactly as written; only a
    caption with no URL at all gets one appended.

    On Instagram this is plain text -- readable and copyable, not tappable.
    Nothing available to an API publisher makes a reel caption clickable.
    """
    if not url:
        return caption
    if "http://" in caption or "https://" in caption or "celestelamour.com" in caption:
        return caption
    caption = (caption or "").rstrip()
    return f"{caption}\n\n{url}" if caption else url


def with_bio_cta(caption: str, cta: str) -> str:
    """Make `cta` the last line of the caption.

    The CTA goes last because that is the line a reader is left on, and
    because hashtags above it keep the tail of the caption readable. A caption
    that already ends with the CTA is returned untouched, so re-planning the
    same queue never stacks it twice.
    """
    if not cta:
        return caption
    body = (caption or "").rstrip()
    if body.endswith(cta):
        return body
    # A hand-written caption may already end with its own wording for this --
    # "Link in our bio too." -- and appending the canonical line on top of it
    # gave every Facebook caption two link-in-bio lines in a row. Treat any
    # closing line that already says it as the CTA.
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    if lines:
        last = lines[-1].lower()
        if "link" in last and "bio" in last:
            return body
    return f"{body}\n\n{cta}" if body else cta


def caption_for(captions: dict, filename: str, platform: str) -> str:
    entry = captions.get(filename) or {}
    return entry.get(platform) or entry.get("default") or ""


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


def parse_window(spec: str) -> tuple[dt.time, dt.time]:
    try:
        start_s, end_s = spec.split("-")
        sh, sm = (int(x) for x in start_s.strip().split(":"))
        eh, em = (int(x) for x in end_s.strip().split(":"))
    except ValueError as exc:
        raise SystemExit(
            f"Bad window {spec!r}; use START-END in 24h time, e.g. 09:00-20:00"
        ) from exc
    start, end = dt.time(sh, sm), dt.time(eh, em)
    if start >= end:
        raise SystemExit(f"Window start {start} must be before end {end}.")
    return start, end


def spread_times(window: tuple[dt.time, dt.time], count: int) -> list[dt.time]:
    """`count` times spread evenly across the window, inclusive of both ends.

    One post sits in the middle of the window rather than at its start.
    """
    start, end = window
    if count <= 0:
        return []
    s = start.hour * 60 + start.minute
    e = end.hour * 60 + end.minute
    if count == 1:
        mins = [(s + e) // 2]
    else:
        step = (e - s) / (count - 1)
        mins = [round(s + step * i) for i in range(count)]
    return [dt.time(m // 60, m % 60) for m in mins]


def per_day_counts(total: int, days: int) -> list[int]:
    """Split `total` across `days` as evenly as possible, heavier days first.

    25 over 7 days is 4,4,4,4,3,3,3 -- as equal as 25 allows.
    """
    if days <= 0:
        raise SystemExit("--days must be at least 1")
    base, extra = divmod(total, days)
    return [base + (1 if i < extra else 0) for i in range(days)]


def build_slot_times_even(
    start: dt.date, total: int, days: int, window: tuple[dt.time, dt.time], tz
) -> list[dt.datetime]:
    """Spread `total` posts over exactly `days` days, evenly within each day."""
    out: list[dt.datetime] = []
    for offset, count in enumerate(per_day_counts(total, days)):
        day = start + dt.timedelta(days=offset)
        for t in spread_times(window, count):
            out.append(dt.datetime.combine(day, t, tzinfo=tz))
    return out


def parse_dated_counts(spec: str) -> list[tuple[dt.date, int]]:
    """"DATE:N,DATE:N" -> [(date, count)], in the order given.

    For a run that is not a consecutive block -- "19 on Friday and 20 on
    Sunday" is two dates with a gap, which --days cannot express because it
    only ever walks forward one day at a time.
    """
    out: list[tuple[dt.date, int]] = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        date_s, _, count_s = chunk.partition(":")
        try:
            day = dt.date.fromisoformat(date_s.strip())
            count = int(count_s)
        except ValueError as exc:
            raise SystemExit(
                f"Bad --dates entry {chunk!r}; use YYYY-MM-DD:COUNT, "
                "e.g. 2026-12-12:19,2026-12-14:20"
            ) from exc
        if count < 1:
            raise SystemExit(f"--dates count for {date_s} must be at least 1")
        out.append((day, count))
    if not out:
        raise SystemExit("--dates was empty; use YYYY-MM-DD:COUNT,...")
    seen = [d for d, _ in out]
    if len(set(seen)) != len(seen):
        raise SystemExit(f"--dates lists the same date twice: {seen}")
    return out


def build_slot_times_dated(
    pairs: list[tuple[dt.date, int]], window: tuple[dt.time, dt.time], tz
) -> list[dt.datetime]:
    """Each date gets its own count, spread evenly across the window."""
    out: list[dt.datetime] = []
    for day, count in pairs:
        for t in spread_times(window, count):
            out.append(dt.datetime.combine(day, t, tzinfo=tz))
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
    when_list: list[dt.datetime],
    placement: str,
    captions: dict,
    tz,
) -> dict:
    slots: list[dict] = []
    now = dt.datetime.now(dt.timezone.utc)

    for index, (path, when_local) in enumerate(zip(videos, when_list), start=1):
        meta = probe(path)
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
                    "caption": with_bio_cta(
                        with_link(
                            caption_for(captions, path.name, platform),
                            config.product_url(),
                        ),
                        config.bio_cta(),
                    ),
                    # Posted under the reel once it is live, never before:
                    # a comment needs a published object to hang off.
                    "comment": config.comment_text(platform),
                    "comment_id": None,
                    "comment_status": "pending",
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
                    "logo_status": logo_status(path),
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
