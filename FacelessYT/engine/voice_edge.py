"""
Free TTS backend (Microsoft Edge neural voices) — same interface as voice.py.

Word-boundary events give real word-level timing, which is what the captions and
scene durations need. No API key, no per-character cost.

Licensing note: this endpoint exists to serve Edge's read-aloud feature. It is
fine for prototyping and internal review. For a monetised channel, switch to a
TTS product with explicit commercial terms (ElevenLabs, Azure Speech, Google,
Play.ht) — `voice.py` is the ElevenLabs path and takes the same script format.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
from pathlib import Path

import edge_tts

# Unhurried documentary narrators that suit this format.
DEFAULT_VOICE = "en-US-AndrewNeural"
ALTERNATIVES = ["en-US-BrianNeural", "en-GB-RyanNeural", "en-US-EmmaNeural", "en-US-AvaNeural"]


async def _run(text: str, voice_id: str, rate: str, pitch: str, mp3: Path):
    """Stream audio + boundary events. Prefers word-level; some voices only emit sentences."""
    comm = edge_tts.Communicate(text, voice_id, rate=rate, pitch=pitch, boundary="WordBoundary")
    words, sents, audio = [], [], bytearray()
    async for ch in comm.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
            continue
        ev = {"text": ch.get("text", ""),
              "start": ch["offset"] / 1e7,                       # 100-ns ticks -> seconds
              "end": (ch["offset"] + ch["duration"]) / 1e7}
        (words if ch["type"] == "WordBoundary" else sents).append(ev)
    mp3.write_bytes(bytes(audio))

    if words:
        return words
    # Fall back: split each sentence's span evenly across its words.
    out = []
    for s in sents:
        toks = s["text"].split()
        if not toks:
            continue
        step = (s["end"] - s["start"]) / len(toks)
        for i, tk in enumerate(toks):
            out.append({"text": tk, "start": s["start"] + i * step,
                        "end": s["start"] + (i + 1) * step})
    return out


def synthesize(beats: list[dict], out_dir: Path, voice_id: str = DEFAULT_VOICE,
               model: str = "edge", rate: str = "+0%", pitch: str = "+0Hz",
               force: bool = False) -> dict:
    """Returns the same shape as voice.synthesize: audio, per-beat timings, char stream."""
    out_dir.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha256(json.dumps(
        [b["say"] for b in beats] + [voice_id, rate, pitch], ensure_ascii=False).encode()).hexdigest()[:16]
    cache, mp3 = out_dir / f"vo_{sig}.json", out_dir / f"vo_{sig}.mp3"

    if cache.exists() and mp3.exists() and not force:
        data = json.loads(cache.read_text(encoding="utf-8"))
        data["audio"] = mp3
        print(f"[voice/edge] cache hit ({sig})")
        return data

    # Beat boundaries are known exactly as character spans in the joined text.
    spans, text = [], ""
    for b in beats:
        if text:
            text += " "
        spans.append((len(text), len(text) + len(b["say"])))
        text += b["say"]

    print(f"[voice/edge] {len(beats)} beats, {len(text):,} chars, voice={voice_id}")
    words = asyncio.run(_run(text, voice_id, rate, pitch, mp3))
    if not words:
        raise RuntimeError("edge-tts returned no boundary events")
    duration = words[-1]["end"]

    # Align the spoken word events back onto the *original* text, so punctuation
    # and spacing survive into the captions.
    def norm(s: str) -> str:
        return "".join(c for c in s.lower() if c.isalnum())

    toks = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\S+", text)]
    times = [0.0] * len(text)
    wi = 0
    for a, b_, tok in toks:
        hit = None
        for k in range(wi, min(wi + 4, len(words))):        # tolerate small tokenisation drift
            if norm(words[k]["text"]) and norm(words[k]["text"]) in norm(tok):
                hit = k
                break
        if hit is None:
            hit = min(wi, len(words) - 1)
        else:
            wi = hit + 1
        w = words[hit]
        span = max(0.02, w["end"] - w["start"])
        for j in range(a, b_):
            times[j] = round(w["start"] + span * (j - a) / max(1, b_ - a), 3)
        times[b_ - 1] = round(w["end"], 3)

    # Fill inter-word gaps (spaces) by carrying the previous timestamp forward.
    last = 0.0
    for i, t in enumerate(times):
        if t == 0.0 and i:
            times[i] = last
        else:
            last = times[i]

    chars = list(text)
    timings = [{"start": round(times[a], 3),
                "end": round(times[min(b_, len(times) - 1)], 3)} for a, b_ in spans]
    for i in range(len(timings) - 1):
        timings[i]["end"] = timings[i + 1]["start"]
    timings[-1]["end"] = round(duration, 3)

    data = {"beats": timings, "chars": chars, "times": times,
            "duration": round(duration, 3), "voice": voice_id, "model": "edge"}
    cache.write_text(json.dumps(data), encoding="utf-8")
    data["audio"] = mp3
    print(f"[voice/edge] {duration:.1f}s -> {mp3.name}")
    return data
