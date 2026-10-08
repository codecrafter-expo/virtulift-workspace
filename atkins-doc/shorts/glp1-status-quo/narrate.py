"""
Stage 1 - narration.

Each scene is synthesised on its own so its duration is known exactly; the clips
are then concatenated with deliberate pauses. Word-boundary events come back
from the TTS endpoint, which is what the captions are timed from.

Output: out/narration.wav + out/timeline.json (absolute scene + word times).
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import edge_tts

ROOT = Path(__file__).parent
CACHE = ROOT / "assets" / "tts"
OUT = ROOT / "out"
SR = 48000

# A single rate/pitch for a whole script reads as monotone - fine for an
# 8-minute calm explainer, dead for a 60-second short that has to land five
# separate turns. Each scene declares a tone and gets its own delivery.
TONES = {
    "hook":      {"rate": "+13%", "pitch": "+9Hz"},    # fast, bright, urgent
    "challenge": {"rate": "+7%",  "pitch": "+5Hz"},    # the myth - clipped, punchy
    "reveal":    {"rate": "-1%",  "pitch": "-3Hz"},    # the evidence - measured
    "punch":     {"rate": "-9%",  "pitch": "-7Hz"},    # the landing - slow, low
    "calm":      {"rate": "+0%",  "pitch": "+0Hz"},
}


def run(args, label=""):
    p = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if p.returncode != 0:
        tail = "\n".join(p.stderr.strip().splitlines()[-12:])
        raise RuntimeError(f"ffmpeg failed ({label}):\n{tail}")


async def _speak(text: str, voice: str, rate: str, pitch: str):
    """Returns (mp3 bytes, [{text,start,end}, ...]) with times relative to the clip."""
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch,
                                boundary="WordBoundary")
    audio, words, sents = bytearray(), [], []
    async for ch in comm.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
            continue
        if ch["type"] not in ("WordBoundary", "SentenceBoundary"):
            continue
        ev = {"text": ch.get("text", ""),
              "start": ch["offset"] / 1e7,
              "end": (ch["offset"] + ch["duration"]) / 1e7}
        (words if ch["type"] == "WordBoundary" else sents).append(ev)

    if words:
        return bytes(audio), words
    # Some voices only emit sentence events - spread them across their words.
    out = []
    for s in sents:
        toks = s["text"].split()
        if not toks:
            continue
        step = (s["end"] - s["start"]) / len(toks)
        for i, tk in enumerate(toks):
            out.append({"text": tk, "start": s["start"] + i * step,
                        "end": s["start"] + (i + 1) * step})
    return bytes(audio), out


def align_display(text: str, words: list[dict]) -> list[dict]:
    """
    The TTS endpoint reports words stripped of punctuation, so captions built
    straight from it read as one long run-on. Walk each spoken word back into
    the original sentence and carry the real spelling + punctuation forward.
    """
    low, out, cursor = text.lower(), [], 0
    for w in words:
        raw = w["text"].strip()
        if not raw:
            continue
        key = re.sub(r"[^0-9a-z]+", "", raw.lower())
        disp, i, found, j = raw, cursor, -1, cursor
        while key and i < len(low):
            if not low[i].isalnum():
                i += 1
                continue
            j, k = i, 0
            while j < len(low) and k < len(key):
                ch = low[j]
                if ch.isalnum():
                    if ch != key[k]:
                        break
                    k += 1
                elif not (k and ch in "'’-"):
                    break
                j += 1
            if k == len(key):
                found = i
                break
            i += 1
        if found >= 0:
            end = j
            while end < len(text) and not text[end].isspace():
                end += 1
            disp, cursor = text[found:end], end
        out.append({**w, "text": disp})
    return out


def _dur(path: Path) -> float:
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(p.stdout.strip())


def _silence(seconds: float, path: Path):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i",
         f"anullsrc=r={SR}:cl=mono", "-t", f"{seconds:.3f}",
         "-c:a", "pcm_s16le", str(path)], "silence")


async def main():
    spec = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    voice = spec["voice"]
    lead_in = spec.get("lead_in", 1.20)
    tail_len = spec.get("tail", 2.60)
    gap_scene = spec.get("gap_scene", 0.34)

    # ---- synthesise every scene (cached by content hash) -------------------
    flat = []                                   # (section_name, scene_index, scene)
    for sec in spec["sections"]:
        for sc in sec["scenes"]:
            flat.append((sec, sc))

    parts = []                                  # per-scene: wav path, dur, words
    for i, (sec, sc) in enumerate(flat):
        tone = sc.get("tone", "calm")
        rate, pitch = TONES[tone]["rate"], TONES[tone]["pitch"]
        key = hashlib.sha1(
            f"{sc['t']}|{voice}|{rate}|{pitch}".encode("utf-8")).hexdigest()[:16]
        wav = CACHE / f"{key}.wav"
        meta = CACHE / f"{key}.json"

        if wav.exists() and meta.exists():
            words = json.loads(meta.read_text(encoding="utf-8"))
        else:
            mp3_bytes, words = await _speak(sc["t"], voice, rate, pitch)
            mp3 = CACHE / f"{key}.mp3"
            mp3.write_bytes(mp3_bytes)
            run(["ffmpeg", "-y", "-i", str(mp3), "-ac", "1", "-ar", str(SR),
                 "-c:a", "pcm_s16le", str(wav)], "mp3->wav")
            meta.write_text(json.dumps(words), encoding="utf-8")
            mp3.unlink(missing_ok=True)

        parts.append({"wav": wav, "dur": _dur(wav), "words": words,
                      "scene": sc, "section": sec["name"], "tone": tone,
                      "rate": rate, "pitch": pitch,
                      "gap_after": sec["gap_after"]})
        print(f"  [{i+1:2d}/{len(flat)}] {parts[-1]['dur']:5.2f}s "
              f"{tone:9s} {rate:>5s}/{pitch:>5s}  {sc['t'][:44]}")

    # ---- lay out the timeline ---------------------------------------------
    lead = CACHE / "_lead.wav"
    _silence(lead_in, lead)
    concat_items = [lead]
    t = lead_in
    timeline, all_words = [], []

    for i, p in enumerate(parts):
        start = t
        for w in align_display(p["scene"]["t"], p["words"]):
            if not w["text"].strip():
                continue
            all_words.append({"text": w["text"],
                              "start": start + w["start"],
                              "end": start + w["end"]})
        concat_items.append(p["wav"])
        t += p["dur"]

        # gap: end of a section uses that section's pause, otherwise scene gap
        last_of_section = (i + 1 == len(parts)) or (parts[i + 1]["section"] != p["section"])
        gap = p["gap_after"] if last_of_section else gap_scene
        if i + 1 == len(parts):
            gap = 0.0

        timeline.append({"index": i, "section": p["section"],
                         "text": p["scene"]["t"], "query": p["scene"]["q"],
                         "kind": p["scene"].get("kind", "video"),
                         "tone": p["tone"], "rate": p["rate"], "pitch": p["pitch"],
                         "start": round(start, 3),
                         "end": round(t + gap, 3),
                         "dur": round(t + gap - start, 3)})
        if gap > 0:
            sil = CACHE / f"_gap_{gap:.2f}.wav"
            if not sil.exists():
                _silence(gap, sil)
            concat_items.append(sil)
            t += gap

    tail = CACHE / "_tail.wav"
    _silence(tail_len, tail)
    concat_items.append(tail)
    total = t + tail_len
    timeline[-1]["end"] = round(total, 3)
    timeline[-1]["dur"] = round(total - timeline[-1]["start"], 3)

    # ---- concatenate -------------------------------------------------------
    listing = CACHE / "_concat.txt"
    listing.write_text(
        "".join(f"file '{p.as_posix()}'\n" for p in concat_items), encoding="utf-8")
    narration = OUT / "narration.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c:a", "pcm_s16le", "-ar", str(SR), "-ac", "1", str(narration)], "concat")

    (OUT / "timeline.json").write_text(json.dumps(
        {"total": round(total, 3), "scenes": timeline, "words": all_words},
        indent=1), encoding="utf-8")

    m, s = divmod(total, 60)
    print(f"\nnarration.wav  {int(m)}:{s:05.2f}  ({len(timeline)} scenes, "
          f"{len(all_words)} words)")


if __name__ == "__main__":
    asyncio.run(main())
