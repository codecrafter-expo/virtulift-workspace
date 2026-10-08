#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
edit.py - Timeline-driven renderer for the police-documentary format.

Takes a timeline JSON and produces a finished 1080p video. Everything it uses
is free and local: ffmpeg for video, edge-tts for narration, faster-whisper for
captions. No API keys, no per-minute cost.

The architecture is deliberately segment-at-a-time rather than one giant
filter_complex: bodycam sources are wildly inconsistent (different codecs,
frame rates, rotations, audio levels), and normalizing each segment to a common
intermediate before concat is the only thing that survives that reliably.

Segment types
-------------
  card    solid-background title / chapter card, optional voiceover
  clip    footage with trim, optional blur regions, label, speed, captions
  freeze  a held frame from footage while the narrator talks over it

Every segment is normalized to the same resolution, fps, pixel format, sample
rate and channel layout, then concatenated with the concat demuxer.

Usage
-----
    python edit.py --selftest                  # proves the engine with synthetic footage
    python edit.py timeline.json               # renders
    python edit.py timeline.json --preview 60  # first 60s only, for fast iteration
"""

from __future__ import annotations

import argparse
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# --------------------------------------------------------------------------
# House style. Tune these; the architecture does not change.
# --------------------------------------------------------------------------

W, H, FPS = 1920, 1080, 30
SAMPLE_RATE = 48000

FONT_BOLD = "C:/Windows/Fonts/ariblk.ttf"     # Arial Black - the bodycam-overlay look
FONT_REG = "C:/Windows/Fonts/arialbd.ttf"

CARD_BG = "0x0A0A0A"
INK = "white"
ACCENT = "0xE8B33A"

# Source bodycam audio is all over the place. Normalize hard or the viewer
# rides the volume knob for 30 minutes.
LOUDNORM = "loudnorm=I=-16:LRA=11:TP=-1.5"

# Narration sits on top; source audio ducks under it.
VO_GAIN = 1.0
DUCK_GAIN = 0.22


def _ff(*args: str) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *args]


def run(cmd: list[str]) -> None:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(
            f"ffmpeg failed:\n  {' '.join(shlex.quote(c) for c in cmd[:14])} ...\n"
            f"{p.stderr.strip()[:1600]}"
        )


def probe(path: str, stream: str = "v") -> dict:
    """Duration/dimensions of a source. Returns {} if the stream is absent."""
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", stream[:1] + ":0",
         "-show_entries", "stream=width,height,duration,r_frame_rate",
         "-show_entries", "format=duration", "-of", "json", path],
        capture_output=True, text=True)
    if p.returncode != 0:
        return {}
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        return {}
    st = (d.get("streams") or [{}])[0]
    st["_format_duration"] = float((d.get("format") or {}).get("duration") or 0)
    return st


def has_audio(path: str) -> bool:
    return bool(probe(path, "a"))


def esc(text: str) -> str:
    """
    Escape for ffmpeg drawtext, which is wrapped in single quotes by drawtext().

    The apostrophe is the trap: inside a single-quoted ffmpeg argument a
    backslash does NOT escape a quote, so "FAMILY\'S" still terminates the
    string and the filtergraph fails to parse. The documented idiom is to close
    the quote, emit an escaped quote, and reopen - the same trick as POSIX sh.
    """
    out = text.replace("\\", r"\\\\")
    for ch in (":", "%", ",", "[", "]", ";"):
        out = out.replace(ch, "\\" + ch)
    return out.replace("'", r"'\''")


def fontpath(p: str) -> str:
    """
    ffmpeg parses ':' as a filter-option separator, so a Windows drive letter
    ('C:/Windows/...') blows up the filtergraph. Escape the colon and normalize
    to forward slashes.
    """
    return p.replace("\\", "/").replace(":", "\\:")


def wrap(text: str, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = f"{cur} {w}".strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


# --------------------------------------------------------------------------
# Overlay builders
# --------------------------------------------------------------------------

def drawtext(text: str, *, size: int, x: str, y: str, font: str = FONT_BOLD,
             color: str = INK, box: bool = False, box_alpha: float = 0.65,
             borderw: int = 0, enable: str | None = None) -> str:
    parts = [
        f"fontfile='{fontpath(font)}'",
        f"text='{esc(text)}'",
        f"fontcolor={color}",
        f"fontsize={size}",
        f"x={x}", f"y={y}",
    ]
    if box:
        parts += ["box=1", f"boxcolor=black@{box_alpha}", "boxborderw=18"]
    if borderw:
        parts += [f"borderw={borderw}", "bordercolor=black@0.9"]
    if enable:
        parts.append(f"enable='{enable}'")
    return "drawtext=" + ":".join(parts)


def blur_regions(regions: list[list[int]]) -> str:
    """
    Redact faces / plates / addresses. Each region is [x, y, w, h] in output
    pixels. This is a privacy obligation, not a stylistic choice - see
    SOURCING.md on publicity and privacy rights being separate from copyright.
    """
    chain = []
    for i, (x, y, w, h) in enumerate(regions):
        # A filter label can only be consumed once, so split before branching:
        # one branch gets cropped+blurred, the other is the base to paste onto.
        chain.append(
            f"[bg{i}]split=2[bg{i}a][bg{i}b];"
            f"[bg{i}a]crop={w}:{h}:{x}:{y},gblur=sigma=28[r{i}];"
            f"[bg{i}b][r{i}]overlay={x}:{y}[bg{i+1}];"
        )
    return chain


# Roaming watermark positions (MidwestSafety's anti-reupload move: the badge
# changes corners between shots so a thief can't crop one region).
WM_POS = [
    ("52", "214"),
    ("w-tw-52", "h-264"),
    ("52", "h-264"),
    ("(w-tw)/2", "214"),
]


def label_overlay(seg: dict) -> list[str]:
    """
    The fused overlay grammar:
      pill        top-right camera-source pill (Midwest Safety signature)
      actual      red 'Actual Time' badge under the pill - converts the
                  footage's burned-in UTC clock to local time on screen
      label       bottom-left scene descriptor
      wm          roaming watermark, position cycles per segment
      disclaimer  full-width legal strip, bottom (Dr Insanity-side requirement)
    """
    out = []
    banner = seg.get("disclaimer")
    label_y = "h-176" if banner else "h-96"

    if seg.get("label"):
        out.append(drawtext(seg["label"], size=34, x="52", y=label_y,
                            box=True, box_alpha=0.62))

    if seg.get("pill"):
        # White bold text in a colored box, top-right (the footage's own
        # burned-in UTC clock owns the top-left corner).
        out.append("drawtext=" + ":".join([
            f"fontfile='{fontpath(FONT_BOLD)}'",
            f"text='{esc(seg['pill'])}'",
            "fontcolor=white", "fontsize=30",
            "x=w-tw-52", "y=44",
            "box=1", "boxcolor=0x2E6FBF@0.92", "boxborderw=14",
        ]))

    if seg.get("actual"):
        # Two-line badge: small white label, red time value. The time is the
        # frame's own UTC stamp converted to Pacific - original interpretive
        # work, not decoration.
        out.append(drawtext("ACTUAL TIME", size=22, x="w-tw-52", y="118",
                            font=FONT_REG, box=True, box_alpha=0.78))
        out.append(drawtext(seg["actual"], size=38, x="w-tw-52", y="152",
                            color="0xFF6257", box=True, box_alpha=0.78))

    if seg.get("wm") is not None:
        xe, ye = WM_POS[int(seg["wm"]) % len(WM_POS)]
        out.append("drawtext=" + ":".join([
            f"fontfile='{fontpath(FONT_BOLD)}'",
            "text='OFFDAKLOCK'",
            "fontcolor=white@0.28", "fontsize=30",
            "borderw=2", "bordercolor=black@0.45",
            f"x={xe}", f"y={ye}",
        ]))

    # Kinetic keyword pops (video-essay grammar): a key word lands on screen
    # the moment the narrator says it. seg["pops"] = [{"a", "b", "text"}] in
    # segment-local seconds, timed from TTS word boundaries.
    for p in seg.get("pops") or []:
        out.append(drawtext(p["text"], size=84, x="(w-tw)/2", y="h-338",
                            color="0xFFD24A", borderw=9,
                            enable=f"between(t,{p['a']:.2f},{p['b']:.2f})"))

    if banner:
        # Full-width strip. Some disclaimers must be on screen for the entire
        # duration of a beat (e.g. naming a person who was acquitted), so this
        # is drawn unconditionally rather than timed.
        out.append(f"drawbox=x=0:y=ih-104:w=iw:h=104:color=black@0.82:t=fill")
        out.append(drawtext(banner, size=27, x="(w-tw)/2", y="h-72",
                            font=FONT_REG, color="0xF2D479"))
    return out


# --------------------------------------------------------------------------
# Segment renderers
# --------------------------------------------------------------------------

def render_card(seg: dict, out: Path, work: Path) -> None:
    dur = float(seg.get("duration", 4))
    vo = seg.get("vo")
    if vo and Path(vo).exists():
        d = probe(vo, "a").get("_format_duration", 0)
        if d:
            dur = d + float(seg.get("pad", 0.9))

    title = seg.get("text", "")
    sub = seg.get("subtitle", "")

    vf = []
    lines = wrap(title, seg.get("wrap", 30))
    size = seg.get("size", 92)
    total = len(lines)
    for i, line in enumerate(lines):
        dy = (i - (total - 1) / 2) * (size * 1.22)
        vf.append(drawtext(line, size=size, x="(w-tw)/2",
                           y=f"(h-th)/2+{dy:.0f}", borderw=0))
    if sub:
        off = (total / 2) * (size * 1.22) + 70
        vf.append(drawtext(sub, size=42, x="(w-tw)/2", y=f"(h-th)/2+{off:.0f}",
                           font=FONT_REG, color=ACCENT))

    vf.append(f"fade=t=in:st=0:d=0.4,fade=t=out:st={max(dur-0.4,0):.2f}:d=0.4")

    cmd = _ff("-f", "lavfi", "-i", f"color=c={CARD_BG}:s={W}x{H}:r={FPS}:d={dur:.3f}")
    if vo and Path(vo).exists():
        cmd += ["-i", vo,
                "-filter_complex",
                f"[0:v]{','.join(vf)},format=yuv420p[v];"
                f"[1:a]aresample={SAMPLE_RATE},volume={VO_GAIN},"
                f"apad=whole_dur={dur:.3f},aformat=channel_layouts=stereo[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-i",
                f"anullsrc=r={SAMPLE_RATE}:cl=stereo:d={dur:.3f}",
                "-vf", ",".join(vf) + ",format=yuv420p"]
    cmd += ["-t", f"{dur:.3f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", str(SAMPLE_RATE), "-ac", "2", "-y", str(out)]
    run(cmd)


def _movie(path: str) -> str:
    """movie= source path, escaped for the filtergraph (Windows drive colon)."""
    return path.replace("\\", "/").replace(":", "\\\\:")


def _sunny_chain(seg: dict) -> tuple[str, str]:
    """
    The card-over-blur composition (video-essay grammar): media floats as a
    rounded card with a drop shadow over a blurred, darkened blowup of itself.
    Returns (chain, last_label); overlays are applied to last_label by caller.

    seg["sunny"] = {mask, shadow, card_w, card_h} from sunny_assets.py
    seg["kenburns"] = True adds a slow push-in (stills only - it is expensive).
    """
    s = seg["sunny"]
    pre = f"fps={FPS}"
    speed = float(seg.get("speed", 1.0))
    if abs(speed - 1.0) > 1e-3:
        pre += f",setpts={1.0/speed:.6f}*PTS"
    pre += (f",scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1")
    if seg.get("kenburns"):
        pre += (f",zoompan=z='min(zoom+0.00035,1.07)':d=1:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}")

    chain = (
        f"[0:v]{pre}[med];"
        f"[med]split[b0][f0];"
        f"[b0]scale={int(W*1.2)}:{int(H*1.2)},crop={W}:{H},"
        f"gblur=sigma=26,eq=brightness=-0.16:saturation=0.72[bgz];"
        f"movie='{_movie(s['shadow'])}'[shdw];"
        f"[bgz][shdw]overlay=(W-w)/2:(H-h)/2[bgs];"
        f"[f0]scale={s['card_w']}:{s['card_h']}:flags=lanczos,format=rgba[fgs];"
        f"movie='{_movie(s['mask'])}'[mk];"
        f"[fgs][mk]alphamerge[fgr];"
        f"[bgs][fgr]overlay=(W-w)/2:(H-h)/2[comp];"
    )
    return chain, "[comp]"


def _video_chain(seg: dict) -> str:
    """
    Order matters for speed. zoompan is O(output pixels) and running it at
    1920x1080 costs ~2 minutes per segment; running it on the 720x480 source
    first and upscaling afterwards is ~7x cheaper for an identical look, since
    the source is standard definition either way.
    """
    if seg.get("style") == "sunny" and seg.get("sunny"):
        chain, last = _sunny_chain(seg)
        ov = label_overlay(seg)
        if seg.get("caption_file"):
            cf = seg["caption_file"].replace("\\", "/").replace(":", "\\:")
            if cf.lower().endswith(".ass"):
                ov.append(f"subtitles='{cf}'")
            else:
                ov.append(f"subtitles='{cf}'")
        ov.append("format=yuv420p")
        return chain + last + ",".join(ov) + "[v]"

    pre = f"fps={FPS}"

    if seg.get("precrop"):
        # Static punch-in before anything else, in source coordinates -
        # e.g. "iw*0.62:ih*0.62:iw*0.30:ih*0.20" reframes on a speaker.
        pre += f",crop={seg['precrop']}"

    speed = float(seg.get("speed", 1.0))
    if abs(speed - 1.0) > 1e-3:
        pre += f",setpts={1.0/speed:.6f}*PTS"

    if seg.get("zoom"):
        z = float(seg["zoom"])
        # Cheap: animate at source resolution, before the upscale.
        pre += (f",zoompan=z='min(zoom+0.0007,{z})':d=1:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=720x480:fps={FPS}")

    pre += (f",scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1")

    if seg.get("kenburns"):
        # Constant slow push-in on full-bleed stills (video-essay grammar:
        # nothing on screen is ever static). Full-res zoompan - expensive,
        # applied only where the builder asks for it.
        pre += (f",zoompan=z='min(zoom+0.00035,1.08)':d=1:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}")

    if seg.get("grade") == "cold":
        pre += ",colorbalance=rs=-0.06:bs=0.10,eq=contrast=1.06:saturation=0.88"

    regions = seg.get("blur") or []
    if regions:
        chain = f"[0:v]{pre}[bg0];" + "".join(blur_regions(regions))
        last = f"[bg{len(regions)}]"
    else:
        chain = f"[0:v]{pre}[bg0];"
        last = "[bg0]"

    ov = label_overlay(seg)
    if seg.get("caption_file"):
        cf = seg["caption_file"].replace("\\", "/").replace(":", "\\:")
        if cf.lower().endswith(".ass"):
            # .ass carries its own styles (per-speaker colors) - never override.
            ov.append(f"subtitles='{cf}'")
        else:
            ov.append(
                f"subtitles='{cf}':force_style='FontName=Arial Black,Fontsize=22,"
                f"PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,"
                f"Outline=3,Shadow=0,MarginV=54,Alignment=2'"
            )
    ov.append("format=yuv420p")
    return chain + last + ",".join(ov) + "[v]"


STILL_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def render_clip(seg: dict, out: Path, work: Path) -> None:
    src = seg["src"]
    if not Path(src).exists():
        raise FileNotFoundError(f"segment src not found: {src}")

    tin = float(seg.get("in", 0))
    tout = seg.get("out")
    dur = (float(tout) - tin) if tout is not None else float(seg.get("duration", 8))
    if dur <= 0:
        raise ValueError(f"segment '{seg.get('label','?')}' has non-positive duration")

    vo = seg.get("vo")
    use_vo = bool(vo and Path(vo).exists())
    src_audio = has_audio(src) and seg.get("mute") is not True

    # A still image fed through -ss/-t yields exactly ONE video frame against
    # full-length audio. Locally, players hold that frame across the packet gap
    # and it looks fine - but the gap is real, and a re-transcode (YouTube's,
    # for one) can render it as black. -loop 1 makes the still a true 30fps
    # stream for the full duration, same as render_freeze.
    if Path(src).suffix.lower() in STILL_EXTS:
        cmd = _ff("-loop", "1", "-t", f"{dur:.3f}", "-i", src)
    else:
        cmd = _ff("-ss", f"{tin:.3f}", "-t", f"{dur:.3f}", "-i", src)
    fc = [_video_chain(seg)]

    if use_vo:
        cmd += ["-i", vo]
        if src_audio:
            # Duck the scene under the narrator rather than cutting it - the
            # ambient radio chatter is a big part of why this format feels real.
            fc.append(
                f"[0:a]aresample={SAMPLE_RATE},{LOUDNORM},volume={DUCK_GAIN},"
                f"aformat=channel_layouts=stereo[bed];"
                f"[1:a]aresample={SAMPLE_RATE},volume={VO_GAIN},"
                f"aformat=channel_layouts=stereo[nar];"
                f"[bed][nar]amix=inputs=2:duration=first:dropout_transition=0,"
                f"apad=whole_dur={dur:.3f}[a]"
            )
        else:
            fc.append(f"[1:a]aresample={SAMPLE_RATE},volume={VO_GAIN},"
                      f"apad=whole_dur={dur:.3f},aformat=channel_layouts=stereo[a]")
    elif src_audio:
        fc.append(f"[0:a]aresample={SAMPLE_RATE},{LOUDNORM},"
                  f"apad=whole_dur={dur:.3f},aformat=channel_layouts=stereo[a]")
    else:
        cmd += ["-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=stereo"]
        fc.append(f"[1:a]aresample={SAMPLE_RATE},aformat=channel_layouts=stereo[a]")

    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
            "-t", f"{dur:.3f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", str(SAMPLE_RATE), "-ac", "2", "-y", str(out)]
    run(cmd)


def render_freeze(seg: dict, out: Path, work: Path) -> None:
    """
    Hold a single frame while the narrator explains it. This is the signature
    move of the genre - the action stops on the incriminating moment and the
    narration lands on top of it.
    """
    src, at = seg["src"], float(seg.get("at", 0))
    still = work / f"freeze_{abs(hash((src, at))) % 10**8}.png"
    run(_ff("-ss", f"{at:.3f}", "-i", src, "-frames:v", "1", "-y", str(still)))

    vo = seg.get("vo")
    dur = float(seg.get("duration", 4))
    if vo and Path(vo).exists():
        d = probe(vo, "a").get("_format_duration", 0)
        if d:
            dur = d + float(seg.get("pad", 0.6))

    inner = dict(seg)
    inner.update({"src": str(still), "in": 0, "out": dur, "mute": True})

    cmd = _ff("-loop", "1", "-t", f"{dur:.3f}", "-i", str(still))
    fc = [_video_chain(inner)]
    if vo and Path(vo).exists():
        cmd += ["-i", vo]
        fc.append(f"[1:a]aresample={SAMPLE_RATE},volume={VO_GAIN},"
                  f"apad=whole_dur={dur:.3f},aformat=channel_layouts=stereo[a]")
    else:
        cmd += ["-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=stereo"]
        fc.append(f"[1:a]aresample={SAMPLE_RATE},aformat=channel_layouts=stereo[a]")

    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
            "-t", f"{dur:.3f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", str(SAMPLE_RATE), "-ac", "2", "-y", str(out)]
    run(cmd)


RENDERERS = {"card": render_card, "clip": render_clip, "freeze": render_freeze}


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------

def build(timeline: dict, out_path: Path, work: Path, preview: float | None = None,
          verbose: bool = True) -> Path:
    segs = timeline.get("segments", [])
    if not segs:
        raise ValueError("timeline has no segments")

    work.mkdir(parents=True, exist_ok=True)
    parts, elapsed = [], 0.0

    for i, seg in enumerate(segs):
        kind = seg.get("type", "clip")
        if kind not in RENDERERS:
            raise ValueError(f"segment {i}: unknown type {kind!r} "
                             f"(valid: {', '.join(RENDERERS)})")
        p = work / f"seg_{i:04d}.mp4"
        # Cache by segment spec. A 25-minute episode is ~50 minutes of encoding,
        # so a failure at segment 70 must not re-render the first 69.
        stamp = work / f"seg_{i:04d}.spec"
        spec = json.dumps(seg, sort_keys=True)
        cached = (p.exists() and stamp.exists()
                  and stamp.read_text(encoding="utf-8") == spec)
        if verbose:
            lbl = seg.get("label") or seg.get("text") or seg.get("src", "")
            mark = "cached " if cached else ""
            print(f"  [{i+1:>3}/{len(segs)}] {mark}{kind:<7} {str(lbl)[:52]}")
        if not cached:
            RENDERERS[kind](seg, p, work)
            stamp.write_text(spec, encoding="utf-8")
        parts.append(p)

        d = probe(str(p)).get("_format_duration", 0)
        elapsed += d
        if preview and elapsed >= preview:
            print(f"  preview cap {preview}s reached at segment {i+1}")
            break

    listing = work / "concat.txt"
    listing.write_text(
        "".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")

    concat_out = work / "concat.mp4"
    run(_ff("-f", "concat", "-safe", "0", "-i", str(listing),
            "-c", "copy", "-y", str(concat_out)))

    music = timeline.get("music")
    if music and Path(music.get("src", "")).exists():
        vol = float(music.get("volume", 0.06))
        run(_ff("-i", str(concat_out), "-stream_loop", "-1", "-i", music["src"],
                "-filter_complex",
                f"[1:a]volume={vol},aformat=channel_layouts=stereo[m];"
                f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=0,"
                f"{LOUDNORM}[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-y", str(out_path)))
    else:
        shutil.copy(concat_out, out_path)

    return out_path


# --------------------------------------------------------------------------
# Self-test - proves the engine without needing real footage
# --------------------------------------------------------------------------

def selftest() -> int:
    print("\n  SELFTEST - synthesizing footage and rendering every segment type\n")
    tmp = Path(tempfile.mkdtemp(prefix="tcd_selftest_"))
    try:
        fake = tmp / "fake_bodycam.mp4"
        run(_ff("-f", "lavfi", "-i", f"testsrc2=s=1280x720:r={FPS}:d=12",
                "-f", "lavfi", "-i", f"sine=f=220:r={SAMPLE_RATE}:d=12",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                "-y", str(fake)))
        print(f"    synthetic source  {fake.name}  12s 1280x720 (deliberately not 1080p)")

        timeline = {
            "segments": [
                {"type": "card", "text": "THE CALL", "subtitle": "March 11, 2019",
                 "duration": 3},
                {"type": "clip", "src": str(fake), "in": 0.5, "out": 5.0,
                 "label": "BODYCAM - OFC. MARTINEZ", "timestamp": "03:14:22",
                 "blur": [[220, 140, 300, 200]], "grade": "cold"},
                {"type": "freeze", "src": str(fake), "at": 4.0, "duration": 2.5,
                 "label": "EVIDENCE"},
                {"type": "clip", "src": str(fake), "in": 6.0, "out": 9.0,
                 "label": "DASHCAM", "speed": 1.5, "zoom": 1.15},
            ]
        }
        out = tmp / "selftest.mp4"
        build(timeline, out, tmp / "work", verbose=True)

        v = probe(str(out))
        a = probe(str(out), "a")
        dur = v.get("_format_duration", 0)
        ok = (v.get("width") == W and v.get("height") == H and a and dur > 10)
        print(f"\n    output   {v.get('width')}x{v.get('height')}  "
              f"{dur:.2f}s  audio={'yes' if a else 'NO'}  "
              f"{out.stat().st_size/1024:.0f} KB")
        print(f"\n  {'PASS - engine works end to end' if ok else 'FAIL'}\n")
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("timeline", nargs="?", help="timeline JSON")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--preview", type=float, default=None,
                    help="stop after N seconds of output")
    ap.add_argument("--keep-work", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        print("ffmpeg not on PATH", file=sys.stderr)
        return 2
    if a.selftest:
        return selftest()
    if not a.timeline:
        ap.error("timeline JSON required (or use --selftest)")

    tl = json.loads(Path(a.timeline).read_text(encoding="utf-8"))
    out = Path(a.out or tl.get("output") or "out.mp4")
    work = Path(a.timeline).with_suffix("") .parent / (
        Path(a.timeline).stem + "_work")

    print(f"\n  rendering {len(tl.get('segments', []))} segments -> {out}\n")
    build(tl, out, work, preview=a.preview)
    d = probe(str(out)).get("_format_duration", 0)
    print(f"\n  done  {out}  {d/60:.1f} min  {out.stat().st_size/1e6:.1f} MB\n")
    if not a.keep_work:
        shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
