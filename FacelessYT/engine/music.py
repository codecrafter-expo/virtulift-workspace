"""
Music — instrumental nursery-rhyme beds, synthesized from note tables. $0.

  python music.py          # render every tune to style/music/*.wav
  python music.py twinkle  # just one

Every melody here is public domain (18th-19th century traditional tunes), which
matters more than usual: these beds loop on a 24/7 monetized kids stream, where
a single Content ID audio match can kill the broadcast. Synthesizing from note
tables means the *recording* is ours too — both copyrights clean.

The sound: soft rounded tones (sine + a whisper of 2nd/3rd harmonic), slow
attack, generous release, a quiet root-note bass. Deliberately gentle — this
sits at -26 dB under narration for hours at a time.
"""
from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).parent.parent / "style" / "music"

# note name -> semitones from A4
_NOTES = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def freq(name: str) -> float:
    """'C4' / 'F#4' / 'Bb3' -> Hz."""
    n, acc, i = name[0], 0, 1
    if len(name) > 2:
        acc = {"#": 1, "b": -1}[name[1]]
        i = 2
    octave = int(name[i:])
    semis = _NOTES[n] + acc + (octave - 4) * 12
    return 440.0 * 2 ** (semis / 12)


def tone(f: float, dur: float, amp: float = 0.30) -> np.ndarray:
    """One soft note: rounded harmonics, 30ms attack, long release."""
    t = np.arange(int(dur * SR)) / SR
    wavef = (np.sin(2 * np.pi * f * t)
             + 0.22 * np.sin(2 * np.pi * 2 * f * t)
             + 0.08 * np.sin(2 * np.pi * 3 * f * t))
    a = int(0.03 * SR)
    r = max(1, int(min(0.12, dur * 0.4) * SR))
    env = np.ones_like(t)
    env[:a] = np.linspace(0, 1, a)
    env[-r:] = np.linspace(1, 0, r)
    return (amp * wavef * env).astype(np.float32)


def render(melody: list[tuple[str, float]], bass: list[tuple[str, float]] | None,
           bpm: float) -> np.ndarray:
    """melody/bass: (note|'r', beats). Returns a mono float32 track."""
    spb = 60.0 / bpm

    def track(seq, amp, octave_shift=0):
        parts = []
        for name, beats in seq:
            d = beats * spb
            if name == "r":
                parts.append(np.zeros(int(d * SR), dtype=np.float32))
            else:
                f = freq(name) * (2 ** octave_shift)
                parts.append(tone(f, d, amp))
        return np.concatenate(parts)

    m = track(melody, 0.30)
    if bass:
        b = track(bass, 0.16, octave_shift=-1)
        n = max(len(m), len(b))
        m = np.pad(m, (0, n - len(m)))
        b = np.pad(b, (0, n - len(b)))
        m = m + b
    return m


def write_wav(x: np.ndarray, path: Path) -> None:
    # Normalize to -6 dBFS headroom; the mux stage ducks it further anyway.
    x = x / max(1e-6, np.abs(x).max()) * 0.5
    pcm = (x * 32767).astype(np.int16)
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())


# --------------------------------------------------------------------------
# tunes — (note, beats). All traditional/public domain melodies.
# --------------------------------------------------------------------------

# Ah! vous dirai-je, maman (18th c.) — Twinkle Twinkle / the ABC song.
_TWINKLE = [("C4", 1), ("C4", 1), ("G4", 1), ("G4", 1), ("A4", 1), ("A4", 1), ("G4", 2),
            ("F4", 1), ("F4", 1), ("E4", 1), ("E4", 1), ("D4", 1), ("D4", 1), ("C4", 2),
            ("G4", 1), ("G4", 1), ("F4", 1), ("F4", 1), ("E4", 1), ("E4", 1), ("D4", 2),
            ("G4", 1), ("G4", 1), ("F4", 1), ("F4", 1), ("E4", 1), ("E4", 1), ("D4", 2),
            ("C4", 1), ("C4", 1), ("G4", 1), ("G4", 1), ("A4", 1), ("A4", 1), ("G4", 2),
            ("F4", 1), ("F4", 1), ("E4", 1), ("E4", 1), ("D4", 1), ("D4", 1), ("C4", 2)]
_TWINKLE_BASS = [("C3", 2), ("E3", 2), ("F3", 2), ("C3", 2),
                 ("F3", 2), ("C3", 2), ("G3", 2), ("C3", 2),
                 ("C3", 2), ("D3", 2), ("C3", 2), ("G3", 2),
                 ("C3", 2), ("D3", 2), ("C3", 2), ("G3", 2),
                 ("C3", 2), ("E3", 2), ("F3", 2), ("C3", 2),
                 ("F3", 2), ("C3", 2), ("G3", 2), ("C3", 2)]

# Old MacDonald (trad., first published 1917 from older sources).
_MACDONALD = [("G4", 1), ("G4", 1), ("G4", 1), ("D4", 1), ("E4", 1), ("E4", 1), ("D4", 2),
              ("B4", 1), ("B4", 1), ("A4", 1), ("A4", 1), ("G4", 2), ("r", 0.5), ("D4", 0.5),
              ("G4", 1), ("G4", 1), ("G4", 1), ("D4", 1), ("E4", 1), ("E4", 1), ("D4", 2),
              ("B4", 1), ("B4", 1), ("A4", 1), ("A4", 1), ("G4", 2), ("r", 0.5), ("D4", 0.25), ("D4", 0.25),
              ("G4", 1), ("G4", 1), ("G4", 1), ("D4", 1), ("E4", 1), ("E4", 1), ("D4", 2)]
_MACDONALD_BASS = [("G3", 2), ("G3", 2), ("C3", 2), ("G3", 2),
                   ("G3", 2), ("D3", 2), ("G3", 2), ("G3", 2),
                   ("G3", 2), ("C3", 2), ("G3", 2), ("G3", 2),
                   ("D3", 2), ("G3", 2), ("G3", 2), ("G3", 2), ("D3", 1)]

# Row Row Row Your Boat (trad., 1852).
_ROWBOAT = [("C4", 1.5), ("C4", 1.5), ("C4", 1), ("D4", 0.5), ("E4", 1.5),
            ("E4", 1), ("D4", 0.5), ("E4", 1), ("F4", 0.5), ("G4", 3),
            ("C5", 0.5), ("C5", 0.5), ("C5", 0.5), ("G4", 0.5), ("G4", 0.5), ("G4", 0.5),
            ("E4", 0.5), ("E4", 0.5), ("E4", 0.5), ("C4", 0.5), ("C4", 0.5), ("C4", 0.5),
            ("G4", 1), ("F4", 0.5), ("E4", 1), ("D4", 0.5), ("C4", 3)]
_ROWBOAT_BASS = [("C3", 3), ("C3", 3), ("C3", 3), ("C3", 1.5), ("G3", 1.5),
                 ("C3", 3), ("C3", 3), ("C3", 1.5), ("G3", 1.5), ("C3", 3)]

# Baa Baa Black Sheep (trad., Twinkle family).
_BAABAA = [("C4", 1), ("C4", 1), ("G4", 1), ("G4", 1), ("A4", 0.5), ("B4", 0.5), ("C5", 0.5), ("A4", 0.5), ("G4", 2),
           ("F4", 1), ("F4", 1), ("E4", 1), ("E4", 1), ("D4", 1), ("D4", 1), ("C4", 2),
           ("G4", 1), ("F4", 0.5), ("F4", 0.5), ("E4", 1), ("E4", 1), ("D4", 1), ("D4", 0.5), ("D4", 0.5), ("G4", 2),
           ("G4", 1), ("F4", 0.5), ("F4", 0.5), ("E4", 0.5), ("E4", 0.5), ("E4", 1), ("D4", 1), ("D4", 1), ("G4", 2)]
_BAABAA_BASS = [("C3", 2), ("E3", 2), ("F3", 2), ("C3", 2),
                ("F3", 2), ("C3", 2), ("G3", 2), ("C3", 2),
                ("C3", 2), ("C3", 2), ("G3", 2), ("G3", 2),
                ("C3", 2), ("C3", 2), ("G3", 2), ("G3", 2)]

# Itsy Bitsy Spider (trad.).
_SPIDER = [("G4", 0.5), ("C5", 1), ("C5", 0.5), ("C5", 0.5), ("D5", 1), ("E5", 1.5),
           ("E5", 0.5), ("D5", 0.5), ("C5", 0.5), ("D5", 1), ("E5", 1), ("C5", 2),
           ("E5", 1), ("E5", 0.5), ("F5", 1), ("G5", 1.5), ("G5", 0.5), ("F5", 0.5), ("E5", 0.5), ("F5", 1), ("G5", 1), ("E5", 2),
           ("C5", 1), ("C5", 0.5), ("D5", 1), ("E5", 1.5), ("E5", 0.5), ("D5", 0.5), ("C5", 0.5), ("D5", 1), ("E5", 1), ("C5", 2)]
_SPIDER_BASS = [("C3", 2), ("C3", 2), ("G3", 2), ("C3", 2), ("C3", 2), ("G3", 2), ("C3", 2),
                ("C3", 2), ("G3", 2), ("C3", 2), ("C3", 2), ("G3", 2), ("C3", 2), ("C3", 2)]

# Original 8-bar loops — composed here, in-house.
_BOUNCE = [("C4", 0.5), ("E4", 0.5), ("G4", 0.5), ("E4", 0.5), ("A4", 0.5), ("G4", 0.5), ("E4", 1),
           ("F4", 0.5), ("A4", 0.5), ("G4", 0.5), ("E4", 0.5), ("D4", 1), ("G4", 1),
           ("C4", 0.5), ("E4", 0.5), ("G4", 0.5), ("A4", 0.5), ("C5", 1), ("A4", 0.5), ("G4", 0.5),
           ("F4", 0.5), ("E4", 0.5), ("D4", 0.5), ("E4", 0.5), ("C4", 2)]
_BOUNCE_BASS = [("C3", 2), ("A3", 2), ("F3", 2), ("G3", 2),
                ("C3", 2), ("A3", 2), ("F3", 1), ("G3", 1), ("C3", 2)]

_LULLABY = [("E4", 1.5), ("G4", 0.5), ("G4", 2), ("D4", 1.5), ("G4", 0.5), ("G4", 2),
            ("E4", 1), ("G4", 1), ("C5", 1), ("B4", 1), ("A4", 2), ("G4", 2),
            ("E4", 1.5), ("G4", 0.5), ("G4", 2), ("D4", 1.5), ("G4", 0.5), ("G4", 2),
            ("E4", 1), ("G4", 1), ("A4", 1), ("F4", 1), ("E4", 1), ("D4", 1), ("C4", 2)]
_LULLABY_BASS = [("C3", 4), ("G3", 4), ("A3", 4), ("F3", 2), ("G3", 2),
                 ("C3", 4), ("G3", 4), ("F3", 4), ("G3", 2), ("C3", 2)]

TUNES = {
    "twinkle":       (_TWINKLE, _TWINKLE_BASS, 84),
    "old_macdonald": (_MACDONALD, _MACDONALD_BASS, 96),
    "row_boat":      (_ROWBOAT, _ROWBOAT_BASS, 80),
    "baa_baa":       (_BAABAA, _BAABAA_BASS, 88),
    "itsy_spider":   (_SPIDER, _SPIDER_BASS, 88),
    "bloom_bounce":  (_BOUNCE, _BOUNCE_BASS, 100),
    "bloom_lullaby": (_LULLABY, _LULLABY_BASS, 66),
}


def main() -> int:
    names = sys.argv[1:] or sorted(TUNES)
    for n in names:
        mel, bass, bpm = TUNES[n]
        x = render(mel, bass, bpm)
        p = OUT / f"{n}.wav"
        write_wav(x, p)
        print(f"  {p.name:22s} {len(x)/SR:5.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
