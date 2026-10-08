# Format spec — reverse-engineered from @DrInsanityCrime

Measured 2026-07-31 from the channel's public RSS feed (last 15 uploads,
2026-01-23 → 2026-07-31). Every number below is observed, not estimated.
Where something is an assumption, it says so.

Channel: 5.2M subscribers, 1.28B lifetime views, created 2022-12-15.

---

## 1. The single most important finding

| Metric | Value |
|---|---|
| Median views (14 mature videos) | **13.5M** |
| Worst performer | 5.08M |
| Best performer | 22.75M |
| **View spread (max/min)** | **4.5×** |
| Mean gap between uploads | **13.5 days** |
| Std dev of gap | **±4.0 days** |
| Shortest gap / longest gap | 6.0 d / 19.9 d |

**The format does not fail.** A 4.5× spread is extraordinarily tight — for
comparison, the explainer channel torn down in `yt-explainer/` had a 39× spread
between its best and worst video. Dr Insanity's floor is five million views.

So the variance in this channel is **not in the content. It is in the calendar.**
He posts every 13.5 days with a ±4 day wobble. Fourteen uploads in six months
produced 194M views. At a firm 7-day cadence the same format is ~26 uploads.

That is the entire opportunity, and it is the thing you specifically asked for.

## 2. What he actually makes

Long-form documentary assembled from **real police footage** — bodycam,
interrogation room tape, 911 audio, dashcam, court record — with a single
narrator voiced over the top. No presenter on camera. No recreations. No stock.

- **Runtime: 45–120+ minutes.** (Reported, not measured — RSS does not carry
  duration. Verify against 3 videos before locking your own runtime target.)
- Narration is human-read. The channel has publicly denied AI narration.
- Structure is case-chronological: incident → response → investigation →
  interrogation → resolution.

The footage is the product. The edit is commodity — Fiverr sellers advertise
"Dr Insanity style" editing at $10/video. **Nobody on Fiverr can sell you a
FOIA-cleared 90-minute case file.** See `SOURCING.md`; that is the real moat and
the real bottleneck on cadence.

## 3. Title formula

All 15 titles decompose to the same three-part shape:

```
[WITNESS]  +  [DISCOVERY VERB]  +  [CONCRETE HORROR]
```

| Constraint | Observed | Compliance |
|---|---|---|
| Character length | 45–59 | 15/15 (never reaches 60) |
| Word count | 7–10 (mean 8.8) | 15/15 |
| Title Case Every Word | yes | 15/15 |
| Punctuation / emoji / ALL-CAPS | none | 15/15 |
| Victim or defendant proper name | never used | 15/15 |
| Question form | never used | 15/15 |

The 60-character ceiling is not a coincidence — it is the mobile search
truncation point. He writes right up to it and stops.

**Rule 1 — Relational proximity is the house style.** 8 of 15 titles put a
family role in the witness slot: Daughter, Mother, Son, Family, Twin Brother,
Wife, Dad, Mom. Six use law enforcement, one uses a civilian.

*Caveat, and it matters:* mean views by witness type are relational **14.24M**
(n=7) vs law-enforcement **14.09M** (n=6). Those are the same number. The
relational slot is what makes the channel *sound like itself*, but on this
sample it does not predict performance and nobody should tell you it does. The
title engine weights it for format fidelity only.

**Rule 2 — A live moment, not a case file.** Never "The Springfield Murders."
The title sells a second in time. It comes in three flavours:

| Flavour | Count | Example |
|---|---|---|
| **Discovery** — someone finds out | 11/15 | *Family Discovers Missing Dad's Head Inside Garbage Bag* |
| **Confrontation** — someone faces it | 2/15 | *40 SWAT Officers Face Utah's Deadliest Shooter Situation* |
| **Hubris** — the killer thinks they won | 2/15 | *Psychotic Mom Thinks She Can Get Away With Double Murder* |

The first version of `title_engine.py` encoded only Discovery, and its `--audit`
run rejected three of his own titles. The three-flavour model is what survived
contact with the data.

**Rule 3 — Concrete physical object.** "Head Inside Garbage Bag" — not
"gruesome discovery." "Car Is Filled With Bodies" — not "shocking find."
Every title lands on a specific, imageable noun.

**Rule 4 — "Secret" marks the perpetrator.** Appears 4×: Secret Cult, Secret
Killer ×3. It encodes *hidden among us*, which is the fear the format sells.

These are encoded and enforced in `title_engine.py`.

## 4. Publishing slot

The last three uploads went out at **19:00:18, 19:00:16 and 19:00:20 UTC** —
he has recently moved onto a scheduled 19:00 UTC slot. Before that his times
were scattered across the clock (06:36, 00:51, 22:09, 14:03…).

He is professionalizing his release timing right now. Beat him to it.

## 5. Description template

Verbatim structure from the current top video, in order:

1. **Sponsor read + tracking link**, first line. (Current sponsor: Chime.)
2. `This video was made for educational purposes only.`
3. The public-interest framing, quoted exactly as he uses it:
   > "presented to provide genuine footage of police incidents to promote
   > transparency in government while providing educational, informative and
   > newsworthy content allowing viewers to examine and assess public safety
   > material."
4. `This is a fact-checked documentary using authoritative sources.`
5. A link to a **public corrections page** — he runs `corrections.drinsanity.com`
   as a standing subdomain, because a published video can't be edited.
6. Sponsor legal disclosures.

Items 2–5 are doing real work. They are the fair-use and
accuracy posture that keeps a channel monetized while it runs graphic police
material. Item 5 in particular is a credibility asset most imitators skip.

Template lives in `metadata_template.md`.

## 6. What you copy and what you must not

Copy freely — this is format, and format is not owned:
structure, pacing, title formula, thumbnail grammar, narration register,
description framing, the corrections page, the publish slot.

Do not copy: his edits, his script text, his voice track, his thumbnails.
Beyond the copyright exposure, YouTube's reused-content rule means a channel
re-uploading another creator's cut **does not get monetized**, so it also fails
on your own terms. The system below sources original footage instead.
