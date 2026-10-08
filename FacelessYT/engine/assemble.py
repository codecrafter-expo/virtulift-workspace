"""
Assembly — frame sequences + voiceover + captions -> a finished 16:9 video.

Each scene is encoded as its own clip (animated burst, then the last frame held
for the remainder of its beat), the clips are concatenated, and captions are
burned on last from the real voice timings.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from scenes import THEME

FFMPEG = Path(r"C:\Users\keita\AppData\Roaming\Python\Python314\site-packages"
              r"\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe")
FONT_DIR = Path(__file__).parent.parent / "style" / "fonts"


def run(args: list[str], label: str = "") -> None:
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if p.returncode != 0:
        tail = "\n".join(p.stderr.strip().splitlines()[-14:])
        raise RuntimeError(f"ffmpeg failed{' during ' + label if label else ''}:\n{tail}")


def _ff_path(p: Path) -> str:
    """Escape a Windows path for use *inside* an ffmpeg filter argument."""
    return str(p).replace("\\", "/").replace(":", r"\:")


# --------------------------------------------------------------------------
# captions
# --------------------------------------------------------------------------

def _hex_to_ass(h: str) -> str:
    h = h.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}"          # ASS is &HAABBGGRR


def build_captions(chars: list[str], times: list[float], path: Path,
                   duration: float) -> Path:
    """Rolling caption blocks, timed to the characters they narrate."""
    c = THEME["caption"]
    maxc = c["max_chars"]

    # Split the character stream into word-groups no wider than max_chars.
    groups, cur, start_i = [], "", 0
    for i, ch in enumerate(chars):
        if not cur:
            start_i = i
        cur += ch
        at_break = ch in ".!?" or (len(cur) >= maxc and ch == " ")
        if at_break:
            groups.append((start_i, i, cur.strip()))
            cur = ""
    if cur.strip():
        groups.append((start_i, len(chars) - 1, cur.strip()))

    def t(sec: float) -> str:
        sec = max(0.0, sec)
        h, r = divmod(sec, 3600)
        m, s = divmod(r, 60)
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"

    margin_v = THEME["canvas"]["h"] - c["baseline_y"]
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {THEME['canvas']['w']}
PlayResY: {THEME['canvas']['h']}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,{THEME['fonts']['caption']},{c['size']},{_hex_to_ass(c['color'])},&H000000FF,{_hex_to_ass(c.get('outline_color', THEME['bg']))},&H00000000,-1,0,0,0,100,100,0,0,{3 if c.get('box') else 1},{c.get('outline', 3) if (c.get('shadow') or c.get('box')) else 0},0,2,120,120,{margin_v},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    lines = []
    for gi, (a, b, txt) in enumerate(groups):
        st = times[a] if a < len(times) else duration
        en = times[groups[gi + 1][0]] if gi + 1 < len(groups) else duration
        if en <= st:
            continue
        lines.append(f"Dialogue: 0,{t(st)},{t(en)},Cap,,0,0,0,,{txt}")

    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    print(f"[caption] {len(lines)} blocks -> {path.name}")
    return path


# --------------------------------------------------------------------------
# video
# --------------------------------------------------------------------------

def scene_clip(frames_dir: Path, out: Path, beat_dur: float, fps: int) -> None:
    meta_p = frames_dir / "meta.json"
    if meta_p.exists():
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        if meta.get("loop", 0) > 0:
            _scene_clip_loop(frames_dir, out, beat_dur, fps,
                             meta["intro"], meta["loop"])
            return
    n = len(list(frames_dir.glob("f*.png")))
    burst = n / fps
    hold = max(0.0, beat_dur - burst)
    vf = f"tpad=stop_mode=clone:stop_duration={hold:.3f},fps={fps},format=yuv420p" if hold > 0 \
        else f"fps={fps},format=yuv420p"
    run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
         "-framerate", fps, "-i", frames_dir / "f%05d.png",
         "-vf", vf, "-t", f"{beat_dur:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", 18, "-r", fps,
         out], label=f"scene clip {frames_dir.name}")


def _scene_clip_loop(frames_dir: Path, out: Path, beat_dur: float, fps: int,
                     n_intro: int, n_loop: int) -> None:
    """Entrance once, then the idle cycle tiled to fill the beat.

    frame(intro) == frame(intro + loop) by the renderer's loop contract, so
    butting cycle copies against each other is seamless. Encoded via two
    intermediate clips because image2 + -stream_loop don't compose: the image
    demuxer can't rewind a %05d pattern, but a finished mp4 loops for free.
    """
    tmp_i = frames_dir / "_intro.mp4"
    tmp_c = frames_dir / "_cycle.mp4"
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", 18,
           "-pix_fmt", "yuv420p", "-r", fps]
    run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
         "-framerate", fps, "-i", frames_dir / "f%05d.png",
         "-frames:v", n_intro, *enc, tmp_i], label=f"intro {frames_dir.name}")
    run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
         "-framerate", fps, "-start_number", n_intro, "-i", frames_dir / "f%05d.png",
         "-frames:v", n_loop, *enc, tmp_c], label=f"cycle {frames_dir.name}")

    intro_s = n_intro / fps
    loop_s = n_loop / fps
    reps = max(1, int((max(0.0, beat_dur - intro_s)) / loop_s) + 1)
    run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
         "-i", tmp_i, "-stream_loop", reps, "-i", tmp_c,
         "-filter_complex", "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]",
         "-t", f"{beat_dur:.3f}", *enc, out], label=f"loop clip {frames_dir.name}")
    tmp_i.unlink(missing_ok=True)
    tmp_c.unlink(missing_ok=True)


def concat(clips: list[Path], out: Path, work: Path) -> None:
    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
         "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], label="concat")


def finish(video: Path, audio: Path, captions: Path | None, out: Path,
           music: Path | None = None, music_db: float = -26.0) -> None:
    args = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-i", audio]
    # captions=None -> art-only format (the stickman style burns no subtitles)
    fc = [f"[0:v]subtitles='{_ff_path(captions)}':fontsdir='{_ff_path(FONT_DIR)}'[v]"
          if captions else "[0:v]null[v]"]
    if music and Path(music).exists():
        args += ["-stream_loop", "-1", "-i", str(music)]
        fc.append(f"[2:a]volume={music_db}dB[m]")
        fc.append("[1:a][m]amix=inputs=2:duration=first:dropout_transition=0,"
                  "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        fc.append("[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    args += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "medium", "-crf", 19, "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", 48000, "-ac", 2,   # YouTube's expected audio
             "-movflags", "+faststart", "-shortest", out]
    run(args, label="final mux")
