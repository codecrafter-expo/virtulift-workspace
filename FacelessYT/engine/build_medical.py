"""
Medical-explainer Short — script -> VO -> shot plan -> captions -> mp4.

Reproduces the format measured in MEDICAL_SHORT_FORMAT.md:
  * cuts every ~1.2s for the first 20s, ~3.4s after  (front-loaded density)
  * one-word captions at ~60% frame height
  * continuous music bed under the whole VO (no dead air)
  * ends on the aspirational shot + follow card, so the loop is earned

Every visual is rendered from scenes_medical.py — no licensed stock anywhere.
Audio bed is synthesized from a note table, so the recording is ours too.

The script itself lives in topics/<name>.py — this file holds only the format.
Adding a video should mean adding a topic module, nothing else.

    python build_medical.py knuckles          # full build
    python build_medical.py knuckles --fast   # skip re-render if PNGs exist
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

import topics
import voice_edge
from render_medical import render
from scenes_medical import SCENES

ROOT = Path(__file__).parent.parent
FONT_DIR = ROOT / "style" / "fonts"
FFMPEG = "ffmpeg"
FPS, VW, VH = 30, 1080, 1920
SR = 44100

# Pacing, measured off the reference. This is the whole retention shape.
FAST_UNTIL, FAST_CUT, SLOW_CUT = 20.0, 1.20, 3.40

# Hold on the closing card after the narration stops. The reference's replay
# graph *rises* through its last 2.5s — the loop is earned in this window, so
# the CTA cannot be a 1s flash.
OUTRO = 1.7

# A held image is a hold, not a cut. Three identical shots in a row reads as a
# freeze and throws away the density the fast section is paying for.
MAX_HOLD = 2


# ---------------------------------------------------------------- helpers

def run(args: list, label: str = "") -> None:
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if p.returncode != 0:
        tail = "\n".join(p.stderr.strip().splitlines()[-16:])
        raise RuntimeError(f"ffmpeg failed{' during ' + label if label else ''}:\n{tail}")


def ff_path(p: Path) -> str:
    """Escape a Windows path for use *inside* an ffmpeg filter argument."""
    return str(p).replace("\\", "/").replace(":", r"\:")


# ---------------------------------------------------------------- music bed
#
# Original composition, synthesized from a note table — same reasoning as
# music.py: a bed that is ours by both copyrights cannot trigger Content ID.

def music_bed(duration: float, dest: Path) -> Path:
    """Slow minor-key pulse + drone. Sits ~22 dB under the narration."""
    n = int(duration * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)

    def tone(f, start, length, amp, attack=0.35, release=1.2):
        a, b = int(start * SR), int(min(start + length, duration) * SR)
        if b <= a:
            return
        seg = np.arange(b - a) / SR
        env = np.minimum(seg / attack, 1.0) * np.exp(-np.maximum(0, seg - (length - release)) / 0.5)
        w = (np.sin(2 * np.pi * f * seg)
             + 0.30 * np.sin(4 * np.pi * f * seg)
             + 0.12 * np.sin(6 * np.pi * f * seg))
        out[a:b] += amp * env * w

    # D minor drone, root + fifth, restated every 8s
    for k in range(int(duration // 8) + 1):
        tone(73.42, k * 8, 8.4, 0.16)          # D2
        tone(110.00, k * 8, 8.4, 0.10)         # A2

    # sparse pulse on the 2-beat grid, walking the natural minor
    seq = [293.66, 349.23, 440.00, 349.23, 329.63, 293.66, 261.63, 293.66]
    for k in range(int(duration // 2) + 1):
        tone(seq[k % len(seq)], k * 2, 1.9, 0.045, attack=0.02, release=1.4)

    out /= max(1e-9, np.abs(out).max())
    out *= 0.5
    fade = int(1.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)

    with wave.open(str(dest), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype("<i2").tobytes())
    return dest


# ---------------------------------------------------------------- shot plan

def plan_shots(words: list[dict], total: float, topic) -> list[dict]:
    """
    Allocate shots *within each beat* rather than over a global cut grid.

    A global grid silently starves short beats — the first version dropped three
    of them, including the closing CTA, because a 3.4s slot straddling a 1.5s
    beat had its midpoint in the previous one. Splitting per beat guarantees
    every beat is seen, keeps cuts on sentence boundaries, and still reproduces
    the measured density curve because the target length is chosen from where
    the beat sits on the timeline.
    """
    starts = [w["start"] for w in words]

    def snap(x: float) -> float:
        return min(starts, key=lambda s: abs(s - x)) if starts else x

    shots = []
    for bi, (a, b) in enumerate(BEAT_SPANS):
        b = min(b, total)
        span = b - a
        if span <= 0.05:
            continue
        target = FAST_CUT if a < FAST_UNTIL else SLOW_CUT
        n = max(1, round(span / target))
        # never cut so fast the caption cannot land
        while n > 1 and span / n < 0.62:
            n -= 1

        pool = topic.BEATS[bi][1]
        edges = [a] + [snap(a + span * k / n) for k in range(1, n)] + [b]
        edges = sorted(set(edges))
        for k in range(len(edges) - 1):
            s, e = edges[k], edges[k + 1]
            if e - s < 0.3:
                continue
            scene = pool[k % len(pool)]
            # cap consecutive holds, pulling a filler if the pool cannot vary
            run = 0
            for prev in reversed(shots):
                if prev["scene"] != scene:
                    break
                run += 1
            if run >= MAX_HOLD:
                alts = [c for c in pool + topic.FILLER
                        if c != scene and c not in {x["scene"] for x in shots[-2:]}]
                if alts:
                    scene = alts[0]
            shots.append({"scene": scene,
                          "start": round(s, 3), "dur": round(e - s, 3)})

    # absorb any rounding gap into the final shot, then hold for the outro
    if shots:
        shots[-1]["dur"] = round(total - shots[-1]["start"] + OUTRO, 3)
    return shots


# ---------------------------------------------------------------- captions

def write_ass(words: list[dict], dest: Path) -> Path:
    """One word at a time, centred, baseline ~60% down the frame."""
    def ts(x: float) -> str:
        cs = int(round(x * 100))
        h, cs = divmod(cs, 360000)
        m, cs = divmod(cs, 6000)
        s, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {VW}
PlayResY: {VH}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Fredoka,88,&H00FFFFFF,&H00FFFFFF,&H00141414,&HA0000000,-1,0,0,0,100,100,1,0,1,0,6,2,40,40,742,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for i, w in enumerate(words):
        txt = w["text"].strip()
        if not txt:
            continue
        end = words[i + 1]["start"] if i + 1 < len(words) else w["end"]
        end = max(w["start"] + 0.10, min(end, w["end"] + 0.34))
        lines.append(f"Dialogue: 0,{ts(w['start'])},{ts(end)},W,,0,0,0,,{txt}")
    dest.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return dest


# ---------------------------------------------------------------- clips

def make_clip(png: Path, dur: float, idx: int, dest: Path) -> Path:
    """
    Still -> moving shot. All motion is a slow push/drift done at 4K then
    downscaled to 1080p, which is why it stays crisp.

    NB: a still image needs -loop 1, or ffmpeg emits a single frame.
    """
    frames = max(2, int(round(dur * FPS)))
    mode = idx % 3
    if mode == 0:      # push in
        z = f"1+0.070*on/{frames}"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    elif mode == 1:    # pull out
        z = f"1.075-0.070*on/{frames}"
        x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    else:              # push + drift down
        z = f"1+0.055*on/{frames}"
        x, y = "iw/2-(iw/zoom/2)", f"ih/2-(ih/zoom/2)+{0.035:.3f}*ih*on/{frames}"

    vf = (f"zoompan=z='{z}':d=1:x='{x}':y='{y}':s={VW}x{VH}:fps={FPS},"
          f"format=yuv420p")
    run([FFMPEG, "-v", "error", "-y", "-loop", "1", "-framerate", FPS,
         "-t", f"{dur:.3f}", "-i", png, "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-pix_fmt", "yuv420p", "-r", FPS, dest], f"clip {idx}")
    return dest


# ---------------------------------------------------------------- build

def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fast = "--fast" in sys.argv
    topic = topics.load(args[0] if args else "fatburn")

    out = ROOT / "out" / topic.SLUG
    out.mkdir(parents=True, exist_ok=True)
    work = out / "work"
    work.mkdir(exist_ok=True)
    print(f"== topic: {topic.SLUG} — {topic.TITLE}")

    unknown = {s for _, pool in topic.BEATS for s in pool} | set(topic.FILLER)
    unknown -= set(SCENES)
    if unknown:
        raise KeyError(f"topic references unknown scenes: {', '.join(sorted(unknown))}")

    # 1. voiceover ------------------------------------------------------
    print("== voiceover")
    beats = [{"say": b[0]} for b in topic.BEATS]
    vo = voice_edge.synthesize(beats, work, voice_id=topic.VOICE, rate=topic.RATE)
    total = vo["duration"]
    print(f"   {total:.2f}s")

    # per-word events, rebuilt from the char timeline voice_edge returns
    words, cur, start = [], "", None
    for ch, tm in zip(vo["chars"], vo["times"]):
        if ch.isspace():
            if cur:
                words.append({"text": cur, "start": start, "end": tm})
                cur, start = "", None
            continue
        if not cur:
            start = tm
        cur += ch
    if cur:
        words.append({"text": cur, "start": start, "end": total})

    # beat spans, needed by plan_shots to pick the right scene per cut
    global BEAT_SPANS
    BEAT_SPANS = [(b["start"], b["end"]) for b in vo["beats"]]

    # 2. shot plan ------------------------------------------------------
    shots = plan_shots(words, total, topic)
    fastn = [s for s in shots if s["start"] < FAST_UNTIL]
    slown = [s for s in shots if s["start"] >= FAST_UNTIL]
    print(f"== {len(shots)} shots | "
          f"first {FAST_UNTIL:.0f}s: {sum(s['dur'] for s in fastn)/max(1,len(fastn)):.2f}s/shot | "
          f"after: {sum(s['dur'] for s in slown)/max(1,len(slown)):.2f}s/shot")

    # 3. art ------------------------------------------------------------
    need = sorted({s["scene"] for s in shots})
    art = {n: work / f"{n}.png" for n in need}
    if fast and all(p.exists() for p in art.values()):
        print("== art (cached)")
    else:
        print("== art")
        art = render(need, work, scale=2)          # 2160x3840 masters

    # 4. clips ----------------------------------------------------------
    print("== clips")
    clips = []
    for i, s in enumerate(shots):
        c = make_clip(art[s["scene"]], s["dur"], i, work / f"c{i:03d}.mp4")
        clips.append(c)
    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")

    # 5. audio ----------------------------------------------------------
    print("== audio")
    bed = music_bed(total + OUTRO, work / "bed.wav")
    ass = write_ass(words, work / "caps.ass")

    # 6. mux ------------------------------------------------------------
    print("== mux")
    final = out / f"{topic.SLUG}.mp4"
    vf = (f"subtitles='{ff_path(ass)}':fontsdir='{ff_path(FONT_DIR)}',"
          f"format=yuv420p")
    run([FFMPEG, "-v", "error", "-y",
         "-f", "concat", "-safe", "0", "-i", lst,
         "-i", vo["audio"], "-i", bed,
         "-filter_complex",
         # VO is padded so the bed (which runs OUTRO longer) sets the length;
         # amix on 'shortest' then lands exactly on the bed.
         "[1:a]volume=1.0,apad,aformat=sample_rates=44100:channel_layouts=stereo[v];"
         "[2:a]volume=0.085,aformat=sample_rates=44100:channel_layouts=stereo[b];"
         "[v][b]amix=inputs=2:duration=shortest:dropout_transition=0,"
         "loudnorm=I=-14:TP=-1.5:LRA=11[a]",
         "-vf", vf,
         "-map", "0:v", "-map", "[a]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "19",
         "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
         "-shortest", final], "mux")

    (out / "shots.json").write_text(json.dumps(
        {"title": topic.TITLE, "duration": total + OUTRO, "voice": topic.VOICE,
         "shots": shots}, indent=2), encoding="utf-8")
    print(f"\nDONE -> {final}")


if __name__ == "__main__":
    main()
