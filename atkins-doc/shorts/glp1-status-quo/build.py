"""
Stage 3 - assembly.

Every scene is normalised to 1920x1080/30fps with a shared grade so the stock
footage reads as one film, the scenes are concatenated without re-encoding, then
captions, title/end cards and the narration are laid on in a single final pass.

Output: out/atkins-new-diet-revolution.mp4
"""
from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "out"
WORK = ROOT / "assets" / "scenes"
W, H, FPS = 1080, 1920, 30

# a single grade over everything - this is what makes 68 unrelated stock clips
# look deliberate rather than scraped
GRADE = ("eq=contrast=1.06:saturation=0.82:brightness=-0.018:gamma=0.98,"
         "vignette=PI/5.2")

CAP_MAX = 46          # characters per caption block (wrapped over two lines)
CAP_LINE = 24         # soft wrap width - vertical frame is narrow


def run(args, label=""):
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if p.returncode != 0:
        tail = "\n".join(p.stderr.strip().splitlines()[-16:])
        raise RuntimeError(f"ffmpeg failed ({label}):\n{tail}")
    return p


def ff_path(p: Path) -> str:
    """Escape a Windows path for use inside an ffmpeg filter argument."""
    return str(p).replace("\\", "/").replace(":", r"\:")


# ---------------------------------------------------------------------------
# scenes
# ---------------------------------------------------------------------------

def render_scene(item: dict) -> Path:
    src = Path(item["file"])
    dst = WORK / f"s{item['index']:03d}.mp4"
    need = item["dur"]

    # The cache is keyed on scene index, so an edited script would silently
    # reuse a clip cut to the OLD duration and desync every caption after it.
    # Only accept a cached clip whose length still matches the narration.
    if dst.exists() and dst.stat().st_size > 20_000:
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(dst)], capture_output=True, text=True)
        try:
            if abs(float(probe.stdout.strip()) - need) < 0.08:
                return dst
        except ValueError:
            pass

    src_dur = float(item.get("src_dur") or 0)
    # start a little way in - the first moment of a stock clip is often static
    slack = max(0.0, src_dur - need)
    start = min(slack * 0.35, 3.0)

    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W}:{H},setsar=1,fps={FPS},{GRADE},format=yuv420p")

    args = ["ffmpeg", "-y"]
    if src_dur and src_dur < need + 0.2:            # safety net: loop if short
        args += ["-stream_loop", "-1"]
    args += ["-ss", f"{start:.3f}", "-i", str(src),
             "-t", f"{need:.3f}", "-an", "-vf", vf,
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", "-r", str(FPS), str(dst)]
    run(args, f"scene {item['index']}")
    return dst


# ---------------------------------------------------------------------------
# captions
# ---------------------------------------------------------------------------

def wrap(text: str) -> str:
    """Two balanced lines - an even split reads better than a greedy fill."""
    if len(text) <= CAP_LINE:
        return text
    words = text.split()
    best, cost = None, 10**9
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if max(len(a), len(b)) > CAP_LINE + 8:
            continue
        if abs(len(a) - len(b)) < cost:
            best, cost = (a, b), abs(len(a) - len(b))
    if best:
        return f"{best[0]}\\N{best[1]}"
    lines, cur = [], ""                       # fallback: greedy
    for w in words:
        if cur and len(cur) + 1 + len(w) > CAP_LINE:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return "\\N".join(lines)


def _txt(ws: list[dict]) -> str:
    return " ".join(w["text"].strip() for w in ws)


def group_blocks(words: list[dict]) -> list[list[dict]]:
    """
    Sentence-first grouping. Splitting purely on a character budget strands
    two-word widows at the end of long sentences, so instead: cut at sentence
    ends, merge sentences that are too short to read, then split anything still
    over budget into evenly sized parts.
    """
    sents, cur = [], []
    for w in words:
        t = w["text"].strip()
        if not t:
            continue
        cur.append(w)
        if t[-1] in ".!?":
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)

    # merge short sentences forward, but never across a pause (scene boundary)
    merged, i = [], 0
    while i < len(sents):
        grp = list(sents[i])
        while (i + 1 < len(sents)
               and len(_txt(grp)) < 30
               and sents[i + 1][0]["start"] - grp[-1]["end"] <= 0.45
               and len(_txt(grp)) + 1 + len(_txt(sents[i + 1])) <= CAP_MAX):
            i += 1
            grp += sents[i]
        merged.append(grp)
        i += 1

    # split over-budget groups into balanced parts
    out: list[list[dict]] = []
    for grp in merged:
        text = _txt(grp)
        if len(text) <= CAP_MAX:
            out.append(grp)
            continue
        n = max(2, -(-len(text) // CAP_MAX))
        target = len(text) / n
        parts, part = [], []
        for w in grp:
            part.append(w)
            if len(_txt(part)) >= target and len(parts) < n - 1:
                parts.append(part)
                part = []
        if part:
            parts.append(part)
        out.extend(parts)

    # last pass: fold any remaining runt back into its neighbour
    fixed: list[list[dict]] = []
    for blk in out:
        if (fixed and len(_txt(blk)) < 20
                and blk[0]["start"] - fixed[-1][-1]["end"] <= 0.45
                and len(_txt(fixed[-1])) + 1 + len(_txt(blk)) <= CAP_MAX + 12):
            fixed[-1] = fixed[-1] + blk
        else:
            fixed.append(blk)
    return fixed


def ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def build_ass(tl: dict, spec: dict, total: float) -> Path:
    blocks = [(b[0]["start"], b[-1]["end"], _txt(b))
              for b in group_blocks(tl["words"])]

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Segoe UI,68,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,-1,0,0,0,100,100,0.4,0,1,5.0,2.0,2,60,60,660,1
Style: Title,Segoe UI,76,&H00FFFFFF,&H00FFFFFF,&H00101010,&H00000000,-1,0,0,0,100,100,1.4,0,1,4.4,2.4,5,60,60,0,1
Style: Sub,Segoe UI,42,&H00D8D8D8,&H00D8D8D8,&H00101010,&H00000000,0,0,0,0,100,100,1.2,0,1,3.0,1.4,5,60,60,0,1
Style: Note,Segoe UI,31,&H00C0C0C0,&H00C0C0C0,&H00101010,&H00000000,0,0,0,0,100,100,0.6,0,1,2.6,1.2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    ev = []

    def line(style, a, b, text, extra=""):
        ev.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{style},,0,0,0,,{extra}{text}")

    # No opening title card - a 60-second short cannot spend 5 seconds on one,
    # and the narration is already the hook. Just a small standing disclaimer
    # at the top of frame, clear of the caption band.
    line("Note", 0.30, 4.20, spec["disclaimer"],
         r"{\fad(400,500)}" + r"{\pos(540,150)}")

    # captions
    for a, b, text in blocks:
        line("Cap", a, min(b + 0.14, total), wrap(text), r"{\fad(80,80)}")

    # end card
    end_a = total - 1.25
    line("Title", end_a, total, spec["title"],
         r"{\fad(350,400)}" + r"{\pos(540,880)}")
    line("Note", end_a + 0.15, total, spec["disclaimer"],
         r"{\fad(350,400)}" + r"{\pos(540,1010)}")

    path = OUT / "captions.ass"
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------------------

def main():
    WORK.mkdir(parents=True, exist_ok=True)
    spec = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    plan = json.loads((OUT / "sources.json").read_text(encoding="utf-8"))
    total = tl["total"]

    print(f"rendering {len(plan)} scenes ...")
    with ThreadPoolExecutor(max_workers=4) as ex:
        clips = list(ex.map(render_scene, plan))
    print(f"  {sum(1 for c in clips if c.exists())}/{len(clips)} ok")

    listing = WORK / "_concat.txt"
    listing.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips),
                       encoding="utf-8")
    silent = OUT / "_video_silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", str(silent)], "concat")

    ass = build_ass(tl, spec, total)
    print(f"captions -> {ass.name}")

    final = OUT / spec.get("output", "video.mp4")
    vf = (f"subtitles='{ff_path(ass)}',"
          f"fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.7:.2f}:d=0.7")
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(OUT / "narration.wav"),
         "-filter_complex", f"[0:v]{vf}[v]",
         "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", "-shortest", str(final)], "final")

    silent.unlink(missing_ok=True)
    size = final.stat().st_size / 1e6
    m, s = divmod(total, 60)
    print(f"\n{final}\n  {int(m)}:{s:05.2f}   {size:.1f} MB")


if __name__ == "__main__":
    main()
