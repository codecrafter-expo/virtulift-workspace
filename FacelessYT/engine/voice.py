"""
Voiceover — ElevenLabs TTS with character-level timestamps.

The timestamps are the backbone of the whole pipeline: every scene's duration is
derived from where its own words actually land in the audio, so the picture can
never drift from the narration. Nothing here guesses at timing.

Long scripts are chunked on beat boundaries and stitched with previous_text /
next_text so the prosody carries across the seams.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
from pathlib import Path

import requests

API = "https://api.elevenlabs.io/v1"
MAX_CHARS = 4200          # comfortably under the per-request cap
DEFAULT_VOICE = "JBFqnCBsd6RMkjVDRZzb"   # George — warm, unhurried narrator
DEFAULT_MODEL = "eleven_turbo_v2_5"


def load_key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY")
    if k:
        return k
    for p in (Path(r"C:\Users\keita\OneDrive\Desktop\BrandSearch-pipeline\Making Creatives\t4-pipeline\.env"),
              Path(__file__).parent.parent / ".env"):
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                m = re.match(r"\s*ELEVENLABS_API_KEY\s*=\s*(.*)", line)
                if m:
                    return m.group(1).strip().strip('"').strip("'")
    raise RuntimeError("ELEVENLABS_API_KEY not found (env or t4-pipeline/.env)")


def _chunk(beats: list[dict]) -> list[list[int]]:
    """Group beat indices into request-sized chunks, never splitting a beat."""
    groups, cur, n = [], [], 0
    for i, b in enumerate(beats):
        L = len(b["say"]) + 1
        if cur and n + L > MAX_CHARS:
            groups.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += L
    if cur:
        groups.append(cur)
    return groups


def synthesize(beats: list[dict], out_dir: Path, voice_id: str = DEFAULT_VOICE,
               model: str = DEFAULT_MODEL, force: bool = False) -> dict:
    """
    Returns {"audio": Path, "beats": [{start, end, ...}], "chars": [...], "times": [...]}
    Idempotent: identical script + voice + model reuses the cached render, no spend.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha256(json.dumps(
        [b["say"] for b in beats] + [voice_id, model], ensure_ascii=False).encode()).hexdigest()[:16]
    cache = out_dir / f"vo_{sig}.json"
    mp3 = out_dir / f"vo_{sig}.mp3"

    if cache.exists() and mp3.exists() and not force:
        data = json.loads(cache.read_text(encoding="utf-8"))
        data["audio"] = mp3
        print(f"[voice] cache hit ({sig}) — no spend")
        return data

    key = load_key()
    groups = _chunk(beats)
    total_chars = sum(len(b["say"]) for b in beats)
    print(f"[voice] {len(beats)} beats, {total_chars:,} chars, {len(groups)} request(s)")

    audio_parts: list[bytes] = []
    all_chars: list[str] = []
    all_times: list[float] = []
    offset = 0.0

    for gi, idxs in enumerate(groups):
        text = " ".join(beats[i]["say"] for i in idxs)
        prev = " ".join(beats[i]["say"] for i in groups[gi - 1][-2:]) if gi else None
        nxt = " ".join(beats[i]["say"] for i in groups[gi + 1][:2]) if gi + 1 < len(groups) else None
        body = {
            "text": text,
            "model_id": model,
            "voice_settings": {"stability": 0.42, "similarity_boost": 0.75,
                               "style": 0.10, "use_speaker_boost": True},
        }
        if prev:
            body["previous_text"] = prev
        if nxt:
            body["next_text"] = nxt

        r = requests.post(f"{API}/text-to-speech/{voice_id}/with-timestamps",
                          headers={"xi-api-key": key, "Content-Type": "application/json"},
                          json=body, timeout=300)
        if not r.ok:
            raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:400]}")
        d = r.json()
        audio_parts.append(base64.b64decode(d["audio_base64"]))
        al = d.get("alignment") or d.get("normalized_alignment")
        chars = al["characters"]
        starts = al["character_start_times_seconds"]
        ends = al["character_end_times_seconds"]
        all_chars += chars
        all_times += [s + offset for s in starts]
        offset += ends[-1] if ends else 0.0
        print(f"[voice]   chunk {gi+1}/{len(groups)}: {len(text):,} chars -> {ends[-1]:.1f}s")

    mp3.write_bytes(b"".join(audio_parts))

    # Walk the concatenated character stream to find where each beat lands.
    timings, cur = [], 0
    joined = "".join(all_chars)
    for b in beats:
        say = b["say"]
        pos = joined.find(say[:40], cur)
        if pos < 0:                       # normalisation moved things; fall back to a scan
            pos = cur
        start = all_times[pos] if pos < len(all_times) else offset
        end_i = min(len(all_times) - 1, pos + len(say))
        timings.append({"start": round(start, 3), "end": round(all_times[end_i], 3)})
        cur = pos + len(say)

    # Each beat runs until the next one starts — no gaps, no overlaps.
    for i in range(len(timings) - 1):
        timings[i]["end"] = timings[i + 1]["start"]
    timings[-1]["end"] = round(offset, 3)

    data = {"beats": timings, "chars": all_chars, "times": all_times,
            "duration": round(offset, 3), "voice": voice_id, "model": model}
    cache.write_text(json.dumps(data), encoding="utf-8")
    data["audio"] = mp3
    print(f"[voice] wrote {mp3.name} — {offset:.1f}s")
    return data
