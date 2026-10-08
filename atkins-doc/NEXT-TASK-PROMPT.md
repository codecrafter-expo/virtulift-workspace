# Next task: GLP-1 hook short — 5 status quos challenged

## Goal (one)
Build a new **60-second, 9:16 vertical** short that opens on GLP-1 drugs
(Ozempic/Wegovy/Mounjaro) as the hook, then challenges 5 currently-trending
status-quo claims about weight loss/metabolism in rapid succession. This is a
**new deliverable**, not a re-edit of the 8:49 Atkins documentary — reuse the
pipeline, not the script.

## Canonical artifact
New sibling directory: `Desktop/atkins-doc/shorts/glp1-status-quo/`. Copy
`narrate.py`, `fetch.py`, `build.py`, `publish.py` from `atkins-doc/` as the
starting point (they're generic — nothing Atkins-specific is hardcoded except
`script.json`'s content). Only `script.json` and the two fixes below are new
work. `.env` (Pexels key) can be shared/copied from `atkins-doc/.env`.

## What was wrong last time (the actual "where to improve")
1. **Voice was monotone.** `narrate.py` calls edge-TTS with one fixed
   `rate`/`pitch` for the entire script. Fine for an 8-minute calm explainer,
   dead on arrival for a 60-second short that needs to hit 5 separate "wait,
   what?" beats.
2. **Clips were low-impact.** Pexels queries were built from the literal
   metaphor in the line (padlock, hourglass, roller coaster) and returned
   people-free establishing shots. Technically on-topic, reads as generic
   stock footage.
   → Full root-cause writeup saved to memory:
   `narrated-video-voice-and-clip-quality-bar.md`.

## Fixes to actually implement (not just "try harder")
- **Voice:** tag every scene in `script.json` with a `tone` field —
  `hook | challenge | reveal | punch`. Map each tone to a `(rate, pitch)`
  modifier in `narrate.py` instead of one global value, e.g. hook runs faster
  and brighter, punch lines land slower and lower. Consider alternating
  between two edge-TTS voices (e.g. `en-US-GuyNeural` + `en-US-AvaNeural`) for
  the hook vs. the challenge lines if single-voice prosody still isn't enough
  once you hear it back.
  - **Cost gate:** if tuned edge-TTS still sounds flat after this, the next
    step up is ElevenLabs — paid, per-character. Stop and get a cost estimate
    (script is ~150–200 words, so this is small, but still get the number)
    before calling it. Do not default to it silently. fal.ai is exhausted
    (DEFECTS.md D20) — not an option for TTS or anything else right now.
- **Clips:** rewrite `fetch.py`'s query strategy so every scene query
  includes a people term (`person`, `woman`, `man`, `couple`, `doctor`,
  `close-up face`, `reaction`) alongside the topic term. Only accept a
  people-free result as a fallback if a people-based search for that beat
  returns nothing usable. Spot-check the final `sources.json` before
  rendering: count how many of the ~10–12 clips have zero people in them and
  challenge yourself to get that near 0.

## Content to define before scripting
Draft candidate list of 5 status quos (verify/refresh these against actually
current discourse with a quick search before locking the script — trends
move, don't script off memory alone):
1. "It's the easy way out / cheating" → reframe: it's correcting the same
   hormonal mechanism diet-and-willpower approaches were always fighting.
2. "You'll gain it all back the second you stop" → reframe: true of every
   intervention including surgery; the actual finding is it's a chronic-disease
   drug, not a course of antibiotics — expecting a permanent fix from a
   temporary course was always the flawed premise.
3. "Diet and exercise is all you need, drugs are a shortcut" → reframe: diet
   and exercise don't reliably fix insulin/appetite-hormone dysregulation for
   everyone — that's the same mechanism argument Atkins was making decades
   earlier, just a different lever on it.
4. "It's only for people who are dangerously overweight" → reframe: the
   prescribing criteria and the online usage pattern have already diverged;
   worth naming plainly rather than moralizing.
5. "It's untested/dangerous" → reframe: GLP-1s have one of the longer
   real-world safety records of any recent drug class (originally diabetes
   drugs, over a decade of data) — the actual open questions are narrower
   than "we don't know anything."
(Treat these as a first draft to sharpen/replace, not a locked script.)

## Format spec
- 1080×1920, 30fps, H.264/AAC — match `atkins-doc` output settings otherwise.
- Target 55–65s total. ~10–12s per beat (hook + 5 status quos + short close).
- Reuse the existing sentence-aware caption blocking in `build.py` as-is —
  that part isn't broken.

## Acceptance criteria
- Runtime 55–65s, 1080×1920, clean ffprobe/decode check (same bar as last time).
- All 5 status-quo beats + hook individually readable in `SCRIPT.md` output.
- Rate/pitch demonstrably differs across at least 3 non-adjacent beats when
  spot-checked (not one flat value for the whole track).
- ≤1–2 of the ~10–12 clips are people-free establishing shots; rest show
  visible people.
- File sent to user for review before calling it done — this is a taste
  judgment call (voice, clip selection), not just a technical pass/fail.

## Open question to resolve before building, not after
Free path (tuned edge-TTS prosody) vs. paid upgrade (ElevenLabs) for voice —
default to free and only escalate if the free version, heard back, still
reads flat.
