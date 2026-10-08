#!/usr/bin/env python
"""
render_clip.py - turn a source clip into a post-ready 1080x1920 vertical with a burned hook.

Enforces the specs in 05-editing-specs.md: 1080x1920 / H.264 High / yuv420p / CRF 18 /
AAC 192k / faststart, with the hook text constrained to the PARANOID safe box so no platform
UI covers it.

Usage
-----
  python render_clip.py in.mp4 out.mp4 --hook "Gorlock did not EXPECT this" --start 12:04 --dur 22
  python render_clip.py in.mp4 out.mp4 --hook "..." --music bed.mp3 --music-db -18
  python render_clip.py in.mp4 out.mp4 --hook "..." --hook-pos bottom --dry-run

Notes
-----
* --start accepts SS, MM:SS or HH:MM:SS.
* Source is scaled to COVER 1080x1920 then centre-cropped. Use --crop-x to shift the crop
  window when the subject is off-centre (e.g. a webcam in the corner).
* Text wraps automatically to fit the safe box width.
* No watermark handling: crop the source watermark out yourself, or the clip is flagged
  unoriginal on TikTok.
"""

import argparse
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap

# --- paranoid safe box, from 05-editing-specs.md -------------------------------------------
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
CANVAS_W, CANVAS_H = 1080, 1920
SAFE_X, SAFE_Y = 119, 288
SAFE_W, SAFE_H = 723, 768          # bottom margin 864, right margin 238

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\ariblk.ttf",
    r"C:\Windows\Fonts\impact.ttf",
    r"C:\Windows\Fonts\seguibl.ttf",
]


def pick_font(explicit=None):
    if explicit:
        if not os.path.exists(explicit):
            sys.exit(f"font not found: {explicit}")
        return explicit
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return f
    sys.exit("no usable font found; pass --font")


def ff_path(path):
    """
    Quote a filesystem path for an ffmpeg filter option.

    Verified on Windows + ffmpeg 8.1.2: the only form that parses is forward slashes with the
    drive colon escaped, wrapped in single quotes -> 'C\\:/Windows/Fonts/arialbd.ttf'.
    Unquoted (escaped or not) fails with "No option name near ...".
    """
    return "'" + os.path.abspath(path).replace("\\", "/").replace(":", r"\:") + "'"


def _measurer(font, fontsize):
    """
    Return a width(str)->px function. Prefers exact glyph metrics via PIL; falls back to a
    character-count estimate. The fallback is genuinely poor -- measured per-char advance for
    Arial Bold ranges 0.46 (narrow lowercase) to 0.83 (caps) of fontsize -- so any single
    ratio either wraps too early or overflows. Use PIL whenever it is installed.
    """
    try:
        from PIL import ImageFont
        f = ImageFont.truetype(font, fontsize)
        return lambda s: f.getbbox(s)[2], True
    except Exception:
        return lambda s: int(len(s) * fontsize * 0.62), False


def wrap_hook(text, fontsize, font):
    """
    Greedy-wrap the hook to the safe-box width using real glyph widths.
    Returns (lines, fontsize) -- fontsize may be reduced if a single word cannot fit.
    """
    while fontsize >= 28:
        width, exact = _measurer(font, fontsize)
        if max((width(w) for w in text.split()), default=0) > SAFE_W:
            fontsize -= 4          # a single word overflows; shrink and retry
            continue
        lines, cur = [], ""
        for word in text.split():
            trial = f"{cur} {word}".strip()
            if width(trial) <= SAFE_W:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return (lines or [text]), fontsize
    return [text], fontsize


def build_filter(hook, fontsize, font, pos, crop_x, crop_y, tmpdir, fit='crop', src_crop=None, style='outline'):
    """
    Build the video filterchain. Hook lines are passed via textfile= rather than text=,
    because drawtext cannot parse an escaped apostrophe inside a quoted text= value --
    "COULDN'T" breaks the whole filtergraph. textfile= removes text escaping entirely.
    """
    pre = []
    if src_crop:
        # Trim the SOURCE before fitting - used to cut chat overlays / channel logos out of the
        # edges. Necessary in pad mode, which keeps the whole frame and would otherwise leave
        # another platform's watermark on screen (TikTok flags that as unoriginal).
        pre = [f"crop={src_crop}"]

    if fit == "pad":
        # Keep the WHOLE 16:9 frame, centred over a blurred blow-up of itself. Use this when
        # two or more subjects are spread across the width - a centre crop keeps only 607px of
        # 1920 and will cut people off at both edges.
        chain = pre + [
            f"split=2[bg][fg];"
            f"[bg]scale={CANVAS_W}:{CANVAS_H}:force_original_aspect_ratio=increase,"
            f"crop={CANVAS_W}:{CANVAS_H},gblur=sigma=28[bgb];"
            f"[fg]scale={CANVAS_W}:-2[fgs];"
            f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1"
        ]
    else:
        # cover-scale then crop to exactly 1080x1920 (default: tight on one subject)
        chain = pre + [
            f"scale={CANVAS_W}:{CANVAS_H}:force_original_aspect_ratio=increase",
            f"crop={CANVAS_W}:{CANVAS_H}:{crop_x}:{crop_y}",
            "setsar=1",
        ]
    if not hook:
        return ",".join(chain)

    lines, fontsize = wrap_hook(hook, fontsize, font)
    line_h = int(fontsize * 1.55)
    block_h = line_h * len(lines)

    if pos == "top":
        y0 = SAFE_Y
    elif pos == "bottom":
        y0 = SAFE_Y + SAFE_H - block_h
    else:  # center
        y0 = SAFE_Y + (SAFE_H - block_h) // 2
    y0 = max(SAFE_Y, min(y0, SAFE_Y + SAFE_H - block_h))

    for i, line in enumerate(lines):
        lf = os.path.join(tmpdir, f"hook_{i}.txt")
        with open(lf, "w", encoding="utf-8") as fh:
            fh.write(line)
        if style == "tiktok":
            # TikTok "Classic": black text on an opaque white block. boxborderw is the only
            # padding control drawtext has - ffmpeg cannot round the corners.
            look = (f":fontcolor=black:fontsize={fontsize}"
                    f":box=1:boxcolor=white:boxborderw={max(10, fontsize // 4)}")
        else:
            look = (f":fontcolor=white:fontsize={fontsize}"
                    f":borderw={max(3, fontsize // 12)}:bordercolor=black@0.9"
                    f":shadowx=0:shadowy=3:shadowcolor=black@0.5")
        chain.append(
            f"drawtext=fontfile={ff_path(font)}:textfile={ff_path(lf)}"
            + look +
            # centre on the SAFE BOX, not the canvas -- the box is inset asymmetrically
            # (left 119, right 238), so canvas-centring pushes text past the right edge.
            f":x={SAFE_X}+({SAFE_W}-text_w)/2:y={y0 + i * line_h}"
        )
    return ",".join(chain)


def main():
    p = argparse.ArgumentParser(description="Render a post-ready 1080x1920 clip.")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--hook", default="", help="burned-in text hook (keep it short)")
    p.add_argument("--start", default=None, help="in-point: SS | MM:SS | HH:MM:SS")
    p.add_argument("--dur", type=float, default=None, help="duration in seconds (aim 15-34)")
    p.add_argument("--fontsize", type=int, default=64)
    p.add_argument("--font", default=None)
    p.add_argument("--hook-pos", choices=["top", "center", "bottom"], default="top")
    p.add_argument("--fit", choices=["crop", "pad"], default="crop",
                   help="crop = tight 9:16 on one subject (default); "
                        "pad = keep the whole frame over a blurred fill (wide/two-person shots)")
    p.add_argument("--style", choices=["outline", "tiktok", "block"], default="block",
                   help="block = ONE continuous white rounded block w/ colour emoji, the "
                        "@atomlightningyt look (default); tiktok = per-line square white boxes; "
                        "outline = white text with a black outline")
    p.add_argument("--src-crop", default=None,
                   help="ffmpeg crop applied to the SOURCE first, e.g. 1400:1010:150:0 - "
                        "use to cut chat/logo overlays off the edges before fitting")
    p.add_argument("--crop-x", default="(iw-ow)/2", help="crop x expr; default centred")
    p.add_argument("--crop-y", default="(ih-oh)/2", help="crop y expr; default centred")
    p.add_argument("--music", default=None, help="optional music bed (piano for emotional cuts)")
    p.add_argument("--music-db", type=float, default=-18.0, help="music gain in dB")
    p.add_argument("--crf", type=int, default=18)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--dry-run", action="store_true", help="print the command, render nothing")
    a = p.parse_args()

    if not os.path.exists(a.src):
        sys.exit(f"source not found: {a.src}")
    if a.dur is not None and not (3 <= a.dur <= 60):
        sys.exit(f"--dur {a.dur}s is outside the sane 3-60s range (target 15-34s)")

    font = pick_font(a.font)
    tmpdir = tempfile.mkdtemp(prefix="renderclip_")

    # "block" style is drawn by PIL into a PNG and overlaid, because ffmpeg's drawtext cannot
    # round corners, cannot put ONE block behind multiple lines, and cannot render colour emoji.
    hook_png = None
    if a.style == "block" and a.hook:
        hook_png = os.path.join(tmpdir, "hook.png")
        gen = [sys.executable, os.path.join(ROOT_DIR, "hook_image.py"),
               "--text", a.hook, "--out", hook_png,
               "--fontsize", str(a.fontsize), "--maxw", str(SAFE_W - 40)]
        g = subprocess.run(gen, capture_output=True, text=True)
        if g.returncode != 0 or not os.path.exists(hook_png):
            shutil.rmtree(tmpdir, ignore_errors=True)
            sys.exit(f"hook image failed: {(g.stderr or g.stdout)[:300]}")
        print(g.stdout.strip())

    vf = build_filter("" if hook_png else a.hook, a.fontsize, font, a.hook_pos,
                      a.crop_x, a.crop_y, tmpdir, a.fit, a.src_crop, a.style)

    cmd = ["ffmpeg", "-y"]
    if a.start:
        cmd += ["-ss", a.start]
    if a.dur:
        cmd += ["-t", str(a.dur)]
    cmd += ["-i", a.src]

    if hook_png:
        cmd += ["-i", hook_png]
        y_expr = {"top": str(SAFE_Y),
                  "center": f"{SAFE_Y}+({SAFE_H}-h)/2",
                  "bottom": f"{SAFE_Y}+{SAFE_H}-h"}[a.hook_pos]
        fc = f"[0:v]{vf}[base];[base][1:v]overlay={SAFE_X}+({SAFE_W}-w)/2:{y_expr}[v]"
        if a.music:
            if not os.path.exists(a.music):
                sys.exit(f"music not found: {a.music}")
            cmd += ["-i", a.music]
            fc += (f";[2:a]volume={a.music_db}dB[bed];"
                   f"[0:a][bed]amix=inputs=2:duration=first:dropout_transition=0[a]")
            cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]"]
        else:
            cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "0:a?"]
    elif a.music:
        if not os.path.exists(a.music):
            sys.exit(f"music not found: {a.music}")
        cmd += ["-i", a.music]
        # duck the bed under the dialogue, then mix; drop the tail when video ends
        cmd += ["-filter_complex",
                f"[0:v]{vf}[v];"
                f"[1:a]volume={a.music_db}dB,afade=t=out:st=0:d=0[bed];"
                f"[0:a][bed]amix=inputs=2:duration=first:dropout_transition=0[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", vf]

    cmd += [
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-crf", str(a.crf), "-r", str(a.fps),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        a.dst,
    ]

    print(" ".join(shlex.quote(c) for c in cmd), "\n")
    if a.dry_run:
        shutil.rmtree(tmpdir, ignore_errors=True)
        return

    try:
        r = subprocess.run(cmd)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    if r.returncode != 0:
        sys.exit(r.returncode)

    size = os.path.getsize(a.dst) / 1_000_000
    print(f"\n-> {a.dst}  ({size:.1f} MB)")
    print("   1080x1920 / H.264 High / yuv420p / AAC 48k / faststart")
    print("   hook constrained to the paranoid safe box (723x768 @ 119,288)")
    print("   CHECK: no source watermark in frame, or TikTok flags it unoriginal.")


if __name__ == "__main__":
    main()
