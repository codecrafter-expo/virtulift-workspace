#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
music_bed.py - Original ambient bed for the documentary cut.

Synthesized from a note table, same approach as FacelessYT/engine/music.py:
because both the composition and the recording are generated here, both
copyrights are ours - no Content ID surface at all.

The sound: a slow A-minor pad (Am - F - C - G at 56 BPM), soft sine stacks
with a quiet root bass an octave down, long attack/release so chords bleed
into each other. Mixed at low level under narration; mood is 'measured
documentary', not 'tension trailer'.

    python music_bed.py        # -> build/bed.wav (4-bar loop, ~17s, loopable)
"""

from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM = 56
BEAT = 60.0 / BPM
BAR = 4 * BEAT

OUT = Path(__file__).parent / "build" / "bed.wav"

# semitones from A4
NOTE = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3,
        "G": -2, "G#": -1, "A": 0, "A#": 1, "B": 2}


def freq(name: str, octave: int) -> float:
    return 440.0 * 2 ** ((NOTE[name] + (octave - 4) * 12) / 12)


def pad_tone(f: float, dur: float, amp: float) -> np.ndarray:
    """Soft tone: sine + faint 2nd/3rd harmonics, slow attack, long release."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t)
         + 0.28 * np.sin(2 * np.pi * 2 * f * t)
         + 0.10 * np.sin(2 * np.pi * 3 * f * t))
    atk = int(SR * min(0.9, dur * 0.3))
    rel = int(SR * min(1.6, dur * 0.5))
    env = np.ones(n)
    env[:atk] = np.linspace(0, 1, atk) ** 2
    env[-rel:] *= np.linspace(1, 0, rel) ** 1.5
    return (x * env * amp).astype(np.float64)


# One bar per chord: (root octave-2 bass, then the triad in octaves 3-4)
PROG = [
    ("A", ["A", "C", "E"]),
    ("F", ["F", "A", "C"]),
    ("C", ["C", "E", "G"]),
    ("G", ["G", "B", "D"]),
]


def render() -> Path:
    total = int(SR * BAR * len(PROG))
    mix = np.zeros(total + SR * 2)          # tail room for the last release

    for i, (bass, triad) in enumerate(PROG):
        t0 = int(SR * BAR * i)
        dur = BAR * 1.25                    # chords overlap into each other
        tone = pad_tone(freq(bass, 2), dur, 0.16)
        mix[t0:t0 + len(tone)] += tone
        for j, n in enumerate(triad):
            oct_ = 3 if j == 0 else 4 if j == 2 else 3
            tone = pad_tone(freq(n, oct_), dur, 0.10)
            mix[t0:t0 + len(tone)] += tone

    # Trim to an exact loop length so -stream_loop is seamless enough
    mix = mix[:total]
    peak = np.max(np.abs(mix)) or 1.0
    mix = mix / peak * 0.7

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(str(OUT), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"  bed -> {OUT}  {len(pcm)/SR:.1f}s loop")
    return OUT


if __name__ == "__main__":
    render()
