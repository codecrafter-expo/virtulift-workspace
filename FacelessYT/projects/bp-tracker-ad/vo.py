"""Generate the voiceover, one MP3 per beat, then pad each onto a timing grid.

Per-beat synthesis (rather than one joined pass) is deliberate: it gives exact
durations so the 8 risk-factor cards can sit on a fixed ~1.9s grid, matching the
front-loaded cut density the format needs.
"""
import json
import pathlib
import subprocess
import sys
import time

sys.path.insert(0, r"C:\Users\keita\OneDrive\Desktop\FacelessYT\engine")
import voice_edge  # noqa: E402

PROJ = pathlib.Path(__file__).parent
AUD = PROJ / "audio"
AUD.mkdir(exist_ok=True)

VOICE = "en-US-AndrewNeural"
RATE = "-6%"

# (id, spoken text, min_slot_seconds, tail_pad_seconds)
BEATS = [
    ("hook",    "Four in ten people with high blood pressure don't know they have it.", 3.2, 0.30),
    ("intro",   "Here's what raises your risk.",                                        1.9, 0.20),
    ("r1_age",     "Being over forty five.",   1.85, 0.35),
    ("r2_family",  "Family history.",          1.85, 0.35),
    ("r3_salt",    "Too much salt.",           1.85, 0.35),
    ("r4_weight",  "Extra weight.",            1.85, 0.35),
    ("r5_sitting", "Sitting all day.",         1.85, 0.35),
    ("r6_alcohol", "Heavy drinking.",          1.85, 0.35),
    ("r7_smoking", "Smoking.",                 1.85, 0.35),
    ("r8_stress",  "Constant stress.",         1.85, 0.45),
    ("pivot1",  "Here's the problem. You won't feel a single one of them.",           3.0, 0.25),
    ("pivot2",  "High blood pressure has no symptoms. That's why they call it "
                "the silent killer.",                                                  4.0, 0.35),
    ("demo1",   "There's only one way to know your number. Take one reading a day "
                "with a real cuff.",                                                   4.6, 0.25),
    ("demo2",   "Log it, and watch the trend.",                                        2.2, 0.25),
    ("demo3",   "Then show your doctor the whole picture. Not one lucky number.",      4.0, 0.90),
]


def synth(say):
    """edge-tts intermittently returns NoAudioReceived; retry with backoff."""
    last = None
    for attempt in range(5):
        try:
            return voice_edge.synthesize([{"say": say}], AUD,
                                         voice_id=VOICE, rate=RATE)
        except Exception as exc:                       # noqa: BLE001
            last = exc
            wait = 2 * (attempt + 1)
            print(f"  retry {attempt + 1}/5 in {wait}s ({type(exc).__name__})")
            time.sleep(wait)
    raise RuntimeError(f"TTS failed after 5 attempts: {say!r}") from last


def dur(p):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


timeline, t = [], 0.0
concat = AUD / "concat.txt"
lines = []

for bid, say, min_slot, pad in BEATS:
    d = synth(say)
    raw = pathlib.Path(d["audio"])
    seg = AUD / f"seg_{bid}.mp3"
    speech = dur(raw)
    slot = max(min_slot, speech + pad)
    silence = round(slot - speech, 3)

    # pad the tail with silence so every beat occupies its full slot
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw),
         "-af", f"apad=pad_dur={silence}", "-t", f"{slot:.3f}",
         "-ar", "48000", "-ac", "2", str(seg)], check=True)

    timeline.append({"id": bid, "say": say, "start": round(t, 3),
                     "end": round(t + slot, 3), "dur": round(slot, 3),
                     "speech": round(speech, 3)})
    lines.append(f"file '{seg.as_posix()}'")
    t += slot

concat.write_text("\n".join(lines), encoding="utf-8")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", str(concat), "-c:a", "aac", "-b:a", "192k",
                str(AUD / "vo.m4a")], check=True)

(PROJ / "timeline.json").write_text(
    json.dumps({"total": round(t, 3), "beats": timeline}, indent=2), encoding="utf-8")

print(f"\n{'beat':<11}{'start':>7}{'end':>8}{'slot':>7}{'speech':>8}")
for b in timeline:
    print(f"{b['id']:<11}{b['start']:>7.2f}{b['end']:>8.2f}"
          f"{b['dur']:>7.2f}{b['speech']:>8.2f}")
print(f"\nTOTAL {t:.2f}s -> audio/vo.m4a")
