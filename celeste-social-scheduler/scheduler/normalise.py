"""Make a file acceptable to Instagram without re-encoding the picture.

Instagram's Content Publishing API takes AAC-LC audio only. A file carrying
HE-AAC or HE-AACv2 is accepted by the container-creation call, uploaded, and
then fails during processing with error 2207076 and no explanation. Facebook
takes those files happily, so the same video can publish on one surface and
fail on the other.

The fix is an audio-only re-encode. The video stream is copied through
bit-for-bit (`-c:v copy`), so a render that has been checked frame by frame
stays exactly the render that was checked -- nothing is re-compressed, no
pixel changes, and no chance of reviving something that was painted out. Only
the audio track is rebuilt, as AAC-LC.

Fixed files are written beside the project in videos/normalised/ rather than
over the originals, which live in another project's renders directory.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from . import config

OUT_DIR = config.PROJECT_DIR / "videos" / "normalised"
AUDIO_BITRATE = "128k"
AUDIO_RATE = "48000"


class NormaliseError(RuntimeError):
    pass


def audio_profile(path: Path) -> tuple[str | None, str | None, int | None]:
    """(codec_name, profile, sample_rate) for the first audio stream."""
    if not shutil.which("ffprobe"):
        raise NormaliseError("ffprobe is not on PATH")
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-print_format", "json",
         "-show_entries", "stream=codec_name,profile,sample_rate", str(path)],
        capture_output=True, text=True, timeout=120,
    )
    try:
        streams = json.loads(out.stdout or "{}").get("streams") or []
    except ValueError:
        return None, None, None
    if not streams:
        return None, None, None
    try:
        rate = int(streams[0].get("sample_rate") or 0) or None
    except (TypeError, ValueError):
        rate = None
    return streams[0].get("codec_name"), streams[0].get("profile"), rate


def needs_fix(path: Path) -> str | None:
    """The reason this file needs normalising, or None when it is already fine."""
    codec, profile, rate = audio_profile(path)
    if codec is None:
        return None  # no audio stream at all; a different problem, not this one
    if codec != "aac":
        return f"audio codec is {codec}, not aac"
    if profile and not profile.upper().startswith("LC"):
        return f"audio is AAC {profile}, not AAC-LC"
    # Standardise on 48 kHz because that is the rate Meta's reel specs quote
    # and the rate every file that has published from here used. 44.1 kHz is
    # NOT known to be rejected: a 44.1 kHz file failed with 2207076, the same
    # file at 48 kHz failed too, and both then passed on a retry. So this is
    # belt-and-braces, not a fix for that error -- see the retry in testpost.
    if rate and rate != int(AUDIO_RATE):
        return f"audio is {rate} Hz, not {AUDIO_RATE} Hz"
    return None


def fixed_path(path: Path) -> Path:
    return OUT_DIR / f"{path.stem}_aaclc{path.suffix}"


def normalise_one(path: Path, force: bool = False) -> Path:
    """Rewrite with AAC-LC audio, copying the video stream untouched."""
    if not shutil.which("ffmpeg"):
        raise NormaliseError("ffmpeg is not on PATH")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = fixed_path(path)
    if out.exists() and not force:
        return out
    cmd = [
        "ffmpeg", "-v", "error", "-y", "-i", str(path),
        "-c:v", "copy",
        "-c:a", "aac", "-profile:a", "aac_low",
        "-b:a", AUDIO_BITRATE, "-ar", AUDIO_RATE, "-ac", "2",
        "-movflags", "+faststart",
        str(out),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    if result.returncode != 0 or not out.exists():
        raise NormaliseError(
            f"ffmpeg failed on {path.name}: {(result.stderr or '').strip()[:300]}"
        )
    still = needs_fix(out)
    if still:
        raise NormaliseError(f"{out.name} still not acceptable: {still}")
    return out


def verify_video_identical(original: Path, fixed: Path) -> bool:
    """Confirm the picture really was copied, not re-encoded."""
    if not shutil.which("ffmpeg"):
        return False
    hashes = []
    for p in (original, fixed):
        res = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(p), "-map", "0:v:0",
             "-c", "copy", "-f", "streamhash", "-hash", "md5", "-"],
            capture_output=True, text=True, timeout=600,
        )
        hashes.append((res.stdout or "").strip())
    return bool(hashes[0]) and hashes[0] == hashes[1]


def run(paths: list[Path], force: bool = False) -> dict[str, Path]:
    """Normalise whichever of these need it. Returns {original name: new path}."""
    changed: dict[str, Path] = {}
    for path in paths:
        try:
            reason = needs_fix(path)
        except NormaliseError as exc:
            print(f"  [ FAIL ] {path.name}: {exc}")
            continue
        if not reason:
            print(f"  [  ok  ] {path.name}: audio already AAC-LC")
            continue
        print(f"  [ fix  ] {path.name}: {reason}")
        try:
            out = normalise_one(path, force=force)
        except NormaliseError as exc:
            print(f"  [ FAIL ] {exc}")
            continue
        same = verify_video_identical(path, out)
        print(f"           -> {out.name}")
        print(f"           video stream copied unchanged: "
              f"{'yes' if same else 'COULD NOT CONFIRM'}")
        if not same:
            print("           refusing to use it; the picture may have been re-encoded")
            continue
        changed[path.name] = out
    return changed
