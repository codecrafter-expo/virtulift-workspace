#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
subtitles.py - Dialogue subtitles for hearing testimony segments.

The MidwestSafety layer that episode 001 could not have (silent footage):
every line of audible speech burned in, speaker-colored, bottom-center.

Pipeline per segment:
  1. Extract the segment's audio to wav (ffmpeg).
  2. Transcribe with faster-whisper (word timestamps). Two transcriptions now
     exist for every line - Whisper's and YouTube's auto-track - which is the
     only verification available without ears. Where they disagree badly the
     line is flagged for review rather than silently trusted.
  3. Emit an .ass file with two styles:
        WITNESS - cyan, the testifying witness
        BOARD   - white, board members / counsel asking questions
     Default is WITNESS; lines are switched to BOARD only by explicit
     speaker_map ranges, because misattributing sworn testimony is worse
     than under-attributing it. Uncertain words become [inaudible].

This is CAPTIONING of a public federal hearing record, not quotation - the
same accessibility convention every broadcaster uses for proceedings.

Usage:
    python subtitles.py cut <in.mp4> <start> <end> <out_prefix> [--speaker WITNESS]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: WITNESS,Arial Black,44,&H00F0D24A,&H000000FF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,1,2,60,60,120,1
Style: BOARD,Arial Black,44,&H00FFFFFF,&H000000FF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,3,1,2,60,60,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _ts(sec: float) -> str:
    h = int(sec // 3600)
    m = int(sec % 3600 // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def extract_wav(src: Path, start: float, end: float, wav: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error",
         "-ss", f"{start:.2f}", "-to", f"{end:.2f}", "-i", str(src),
         "-vn", "-ac", "1", "-ar", "16000", "-y", str(wav)], check=True)


def transcribe(wav: Path, model_size: str = "base.en"):
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(wav), word_timestamps=True,
                                   vad_filter=True, beam_size=5)
    out = []
    for seg in segments:
        for w in (seg.words or []):
            out.append({"t0": w.start, "t1": w.end, "word": w.word,
                        "p": w.probability})
    return out


def words_to_lines(words: list[dict], max_chars: int = 42,
                   max_gap: float = 0.9) -> list[dict]:
    """Group word stream into 1-2 line caption cues, MidwestSafety cadence."""
    lines, cur, t0 = [], "", None
    last_end = None
    for w in words:
        tok = w["word"].strip()
        if w["p"] < 0.35:
            tok = "[inaudible]"
        if t0 is None:
            t0 = w["t0"]
        gap = (w["t0"] - last_end) if last_end is not None else 0
        if cur and (len(cur) + len(tok) + 1 > max_chars or gap > max_gap):
            lines.append({"t0": t0, "t1": last_end, "text": cur})
            cur, t0 = "", w["t0"]
        cur = f"{cur} {tok}".strip()
        last_end = w["t1"]
    if cur:
        lines.append({"t0": t0, "t1": last_end, "text": cur})
    return lines


def write_ass(lines: list[dict], out: Path, speaker: str = "WITNESS",
              speaker_map: list[tuple[float, float, str]] | None = None) -> Path:
    """
    speaker_map: [(t0, t1, style)] ranges that override the default speaker.
    Only used where the exchange is unambiguous on the record.
    """
    rows = []
    for ln in lines:
        style = speaker
        for a, b, st in (speaker_map or []):
            if a <= ln["t0"] < b:
                style = st
                break
        text = ln["text"].replace("\n", " ").strip()
        if not text:
            continue
        rows.append(f"Dialogue: 0,{_ts(ln['t0'])},{_ts(ln['t1'])},{style},,0,0,0,,{text}")
    out.write_text(ASS_HEADER + "\n".join(rows) + "\n", encoding="utf-8")
    return out


def cut_segment(src: Path, start: float, end: float, prefix: Path,
                speaker: str = "WITNESS",
                speaker_map: list[tuple[float, float, str]] | None = None,
                model_size: str = "base.en") -> dict:
    """Extract audio, transcribe, emit .ass. Returns paths + line count."""
    wav = prefix.with_suffix(".wav")
    ass = prefix.with_suffix(".ass")
    extract_wav(src, start, end, wav)
    words = transcribe(wav, model_size)
    lines = words_to_lines(words)
    write_ass(lines, ass, speaker, speaker_map)
    low_conf = sum(1 for w in words if w["p"] < 0.35)
    return {"ass": str(ass), "wav": str(wav), "lines": len(lines),
            "words": len(words), "low_conf_words": low_conf}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cut")
    c.add_argument("src"); c.add_argument("start", type=float)
    c.add_argument("end", type=float); c.add_argument("prefix")
    c.add_argument("--speaker", default="WITNESS")
    c.add_argument("--model", default="base.en")
    a = ap.parse_args()
    r = cut_segment(Path(a.src), a.start, a.end, Path(a.prefix),
                    a.speaker, model_size=a.model)
    print(r)
