"""Transcribe without the VAD gate.

whisperx runs Pyannote VAD first and returns nothing when it finds no voiced
region. On two of these clips that gate fires even though the audio carries
plenty of speech-band energy - loud trending music over the voice is enough to
do it. faster-whisper straight, with its own VAD off, gets the words.
"""
import sys, os, json, wave
import numpy as np
from faster_whisper import WhisperModel


def load(p):
    """Read the wav ourselves: this PyAV build rejects faster-whisper's decode call."""
    w = wave.open(p)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    return a.astype(np.float32) / 32768.0

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "work")
A = os.path.join(W, "audio")
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
for vid in sys.argv[1:]:
    segs, info = m.transcribe(load(os.path.join(A, vid + ".wav")), vad_filter=False,
                              beam_size=5, language="en", word_timestamps=True)
    rows = []
    for s in segs:
        rows.append({"start": s.start, "end": s.end, "text": s.text.strip()})
        print("   [%.2f-%.2f] %s" % (s.start, s.end, s.text.strip()[:95]), flush=True)
    json.dump(rows, open(os.path.join(W, "retrans_" + vid + ".json"), "w",
                         encoding="utf-8"), ensure_ascii=False)
    print(vid, "segments", len(rows), flush=True)
