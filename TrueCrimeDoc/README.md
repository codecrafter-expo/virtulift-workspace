# TrueCrimeDoc — a production system for the @DrInsanityCrime format

Built 2026-07-31 by measuring his last 15 uploads (public RSS: exact titles,
timestamps, view counts) and his current description verbatim.

**The finding that shapes everything here:** his view spread is only **4.5×**
— a 5.08M floor and a 22.75M ceiling around a 13.5M median. The format does not
fail. What varies is the calendar: **13.5 days between uploads, std dev 4.0**,
swinging from 6 days to 20.

So this is not a content problem. It is a queueing problem, and that is what
this repo solves.

---

## Files

| | |
|---|---|
| `FORMAT-SPEC.md` | The measured teardown. Title formula, cadence, view distribution, description structure. Every number observed, not estimated. |
| `title_engine.py` | Generates and scores titles in his exact formula. Offline, no API keys, no cost. |
| `production.py` | Cadence planner and pipeline tracker. Sizes your records-request queue with Little's Law. |
| `SOURCING.md` | **The actual bottleneck.** Where the footage legally comes from, which states, the request template, and the copyright question stated accurately. |
| `metadata_template.md` | Description, corrections page, thumbnail and slot. |
| `edit.py` | Timeline-driven renderer. Cards, footage, freeze frames, blur redaction, standing disclaimer banners. `--selftest` proves it with synthetic footage. |
| `graphics.py` | Original still graphics — chapter cards, sourced quote cards, fact tables, timelines, schematic diagrams. |
| `build_episode.py` | Episode 001 end to end: script → narration → cards → timeline → video. |
| `cases/` | One JSON per case. Feeds both tools. |

## Episode 001 — what it cost to make one legally

Worth recording, because the second episode is much cheaper than the first.

**Footage.** Five candidate cases went through adversarial rights review.
**One survived.** San Diego (99.8 min of BWC) and Atlanta Cop City (2h03m,
CC Public Domain Mark) were both REFUTED — the Atlanta "public domain" mark
turned out to be an uploader assertion that the uploader itself contradicts with
a NonCommercial licence elsewhere. The survivor was FBI aerial video, because
federal works carry no copyright under 17 U.S.C. § 105 and the statute is
self-executing. Everything state or local failed.

**The generalisable finding:** no US state or local police agency grants a
written reuse licence. Not one, across five independent sweeps. "Released under
FOIA" is an access grant, not a reuse licence. If you want clean rights at zero
cost, **federal is the only tier that works.**

**Legal.** A fact pack of 102 sourced facts went to an adversarial legal review,
which returned **CONDITIONAL PASS — "do not record narration from this pack as
written"**, flagged 41 formulations that would be defamation per se against five
living people, and supplied 57 pre-cleared sentences plus 15 mandatory on-screen
cards. The narration is built from those sentences. `research/legal_review.json`
is the record.

**The thing that surprised me:** clearing copyright was the easy half. The
expensive half was the narration. An acquitted federal agent, two unnamed
troopers and a contested account meant the script — not the footage — was where
the real liability sat.

**Runtime.** ~27 min from 26:29 of source, which only works because roughly half
the runtime is original cards, diagrams and narration. That is not padding: it is
the transformation that keeps the video off YouTube's reused-content rule, which
public-domain status does **not** exempt you from.

## Start here

```bash
python production.py --baseline
```

Then size your pipeline for a weekly slot:

```bash
python production.py --plan --cadence 7
```

That returns the number this whole system exists to produce: **14 records
requests in flight, ~7 new filings a month, for 52 videos a year against his
27.** Adjust `--foia-days` and `--yield` once you have your own latency data.

Score a title before you ship it:

```bash
python title_engine.py --score "Daughter Leads Police To Her Stepfather's Remains"
```

Validate the rubric against his real titles at any time:

```bash
python title_engine.py --audit
```

## What "copy his channel" means here, precisely

**Copied — format is not owned, and every channel in this genre shares it:**
title formula, structure, pacing, narration register, description framing,
corrections page, publish discipline, sourcing strategy.

**Not copied — and this is not squeamishness, it's that copying loses:** his
edits, scripts, voice track and thumbnails. The underlying police footage is
public; *his cut of it is not*. And YouTube's reused-content policy means a
channel re-uploading another creator's edit **does not get monetized** — so it
fails on your own terms before it fails on his.

The system here sources original footage instead, which is also the only way to
get the consistency you asked for.

## The one thing to outsource

`SOURCING.md` §3 states the copyright position as accurately as I can, but
**get a media lawyer to review your first three videos.** An hour of counsel is
trivial against a format that does 13M views a video and carries a Chime-scale
sponsor. Do not treat this repo as legal advice.

## Honest gaps

Things I could not measure from RSS, flagged rather than guessed:

- **Runtime.** Reported as 45–120+ minutes; RSS does not carry duration.
  Verify against 3 videos before locking your own target.
- **Thumbnail template.** Not measurable here. Check 10 of his videos.
- **Retention curve and hook structure.** Only visible from inside his
  analytics. Your own first 10 videos will tell you more than any teardown.
- **Views by witness type.** Relational 14.24M vs law-enforcement 14.09M — no
  meaningful difference at n=14. The title engine weights the relational slot
  for *format fidelity*, not because it predicts views. Nobody should tell you
  otherwise on this sample.

## Reused from your existing work

`FacelessYT/engine/voice_edge.py` already does free Edge-neural TTS with
word-level boundary timings. That is a working narration path if you want one —
but note its own licensing header: for a monetized channel, move to a TTS
product with commercial terms, or narrate it yourself. He narrates his own,
and has publicly denied using AI voice.
