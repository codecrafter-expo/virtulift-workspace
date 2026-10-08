#!/usr/bin/env python
"""
captions.py - generate word-synced burned-in captions for a clip.

Transcribes with faster-whisper (word timestamps), groups words into short phrases, and writes
an .ass subtitle file positioned inside the paranoid safe box, styled to match the clip-account
look: heavy sans, white on a thick black outline, the currently-spoken word highlighted.

    python captions.py in.mp4 --out subs.ass
    python captions.py in.mp4 --out subs.ass --model small --max-words 4

Then burn it:
    ffmpeg -i in.mp4 -vf "subtitles=subs.ass" out.mp4
(or let render_clip.py --captions do both)

NOTE ON ORIGINALITY: auto-captions alone do NOT make a repost original. TikTok names
"simply adding subtitles based entirely on the original audio" as unoriginal. Captions are here
because most viewers watch muted, not as a compliance fix. Real transformation is the cut, the
hook, and (on YouTube) spoken commentary.
"""

import argparse
import os
import sys

# ---- must match render_clip.py -------------------------------------------------------------
CANVAS_W, CANVAS_H = 1080, 1920
SAFE_X, SAFE_W = 119, 723
CAPTION_BASELINE = 1180          # sits low in the safe box, clear of a top-anchored hook


def ts(seconds: float) -> str:
    """seconds -> ASS 0:00:00.00"""
    if seconds < 0:
        seconds = 0.0
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def esc(t: str) -> str:
    return t.replace("\\", "").replace("{", "").replace("}", "").strip()


def group_words(words, max_words, max_gap):
    """Chunk the word stream into short phrases, breaking on pauses."""
    phrases, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w.start - cur[-1].end > max_gap):
            phrases.append(cur)
            cur = []
        cur.append(w)
    if cur:
        phrases.append(cur)
    return phrases


def build_ass(phrases, fontsize, font, highlight):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {CANVAS_W}
PlayResY: {CANVAS_H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{fontsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{max(4, fontsize//11)},2,2,{SAFE_X},{CANVAS_W - SAFE_X - SAFE_W},{CANVAS_H - CAPTION_BASELINE},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for ph in phrases:
        start, end = ph[0].start, ph[-1].end
        if end - start < 0.12:
            end = start + 0.12
        if highlight:
            # one event per word so the spoken word can pop, rest stay white
            for i, w in enumerate(ph):
                txt = "".join(
                    (f"{{\\c&H0000FFFF&}}{esc(x.word)}{{\\c&H00FFFFFF&}}" if j == i else esc(x.word))
                    + (" " if j < len(ph) - 1 else "")
                    for j, x in enumerate(ph)
                )
                w_end = ph[i + 1].start if i + 1 < len(ph) else end
                if w_end - w.start < 0.05:
                    continue
                lines.append(f"Dialogue: 0,{ts(w.start)},{ts(w_end)},Cap,,0,0,0,,{txt}")
        else:
            txt = " ".join(esc(w.word) for w in ph)
            lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,,0,0,0,,{txt}")
    return head + "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("--out", required=True)
    p.add_argument("--model", default="base", help="tiny|base|small|medium (default base)")
    p.add_argument("--fontsize", type=int, default=54)
    p.add_argument("--font", default="Arial Black")
    p.add_argument("--max-words", type=int, default=3)
    p.add_argument("--max-gap", type=float, default=0.6, help="pause that forces a line break")
    p.add_argument("--no-highlight", action="store_true")
    p.add_argument("--lang", default="en")
    a = p.parse_args()

    if not os.path.exists(a.src):
        sys.exit(f"not found: {a.src}")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper not installed:  pip install faster-whisper")

    print(f"transcribing with '{a.model}' (first run downloads the model)...")
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(a.src, language=a.lang, word_timestamps=True, vad_filter=True)

    words = []
    for seg in segments:
        for w in (seg.words or []):
            if w.word.strip():
                words.append(w)

    if not words:
        sys.exit("no speech detected - skip captions for this clip")

    phrases = group_words(words, a.max_words, a.max_gap)
    ass = build_ass(phrases, a.fontsize, a.font, not a.no_highlight)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(ass)

    dur = words[-1].end - words[0].start
    print(f"-> {a.out}")
    print(f"   {len(words)} words / {len(phrases)} phrases over {dur:.1f}s")
    print(f"   transcript: {' '.join(w.word.strip() for w in words[:18])}...")


if __name__ == "__main__":
    main()
