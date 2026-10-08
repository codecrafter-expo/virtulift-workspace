# yt-explainer

15-item explainer channel kit, built off the @EverythingProfessor teardown
(`../EVERYTHINGPROFESSOR-TEARDOWN.md`).

Contains a working topic/title scoring engine and five complete, production-ready
video packages.

---

## 1. The engine

```bash
python topic_engine.py --audit
```

Scores the reference channel's 15 real titles against their actual view counts.
This is the validation step — run it first.

**Current result:**

| Cohort | Mean score |
|---|---:|
| Videos over 100K views | 64.0 |
| Videos under 30K views | 41.0 |
| **Separation** | **+23.0** |

The 423K hit scores highest at 90. Both flops land at the bottom — the blood-type
video is **hard-rejected to 0** by the self-answerability rule, which is exactly
the failure mode it represents.

```bash
python topic_engine.py --generate 20 --min-score 70 --out ranked-titles.csv
python topic_engine.py --score "Every Sense You Have Beyond The Five"
```

`--score` prints the full reasoning trail for any title, so you can see which
rule fired and why.

### What it encodes

| Signal | Weight | Source |
|---|---:|---|
| Self-answerable attribute | **hard reject** | Blood-type flop, 10.8K |
| Curiosity gap ("without knowing") | +18 | #1 and #3 performers both use it |
| Second person (you/your) | +12 | Present in every hit |
| False-belief correction ("beyond the") | +10 | Viewer clicks to find out they're wrong |
| "Every/Everything" opener | +10 | 9 of 15 reference titles |
| Advantage framing | +8 | Valence rule |
| Taboo framing | +8 | Drugs 201K, Space 77K |
| Item pool ≥ 18 | +5 | Room to cut the weakest three |
| **Distress framing** | **−25** | Mental-disorders flop, 10.9K |
| Clinical vocabulary, unrescued | −10 | Same |
| Item pool < 15 | **hard reject** | Format needs 15 |

### Known limitation

The scorer under-rates the pure taboo axis. "The Craziest Drugs in History"
scores 50 but did 201K — it has no second person and no curiosity gap, and
taboo alone carries it. Treat scores in the 50s with a taboo hit as
under-counted rather than weak.

---

## 2. The five videos

All in `videos/`. Each is complete: title, thumbnail spec with all 10 vignettes
and fill colours, 15 fully-written narration scripts, chapter timestamps,
description block, vertical cutdown plan, and a source-check list.

| # | File | Title | Score | Domain | YMYL |
|---|---|---|---:|---|---|
| 1 | `01-senses-beyond-five.md` | Every Sense You Have Beyond The Five | 84 | neuroscience | yes |
| 2 | `02-casino-tricks.md` | Every Trick Casinos Use That You Never Notice | 98 | industry secrets | **no** |
| 3 | `03-survival-instincts.md` | Every Survival Instinct Your Body Still Has | 84 | evolution | yes |
| 4 | `04-silent-signals.md` | Every Signal You Send Without Saying A Word | 90 | social psychology | no |
| 5 | `05-hidden-design.md` | Every Hidden Design You Use Without Noticing | 90 | design | **no** |

**Post in numbered order, one every 3 days** — matching the reference channel's
cadence. That's a 15-day run.

Ordering rationale: #1 opens on the broadest possible premise (a correction to
something every viewer is confident about). #2 immediately proves the channel
isn't single-topic and is the most shareable. #3 carries six items the viewer can
physically test while watching. #4 and #5 are the lowest-risk and #5 has an
effectively bottomless item pool, so it becomes the recurring series if it lands.

### Format spec, enforced across all five

- 15 items, no exceptions
- ~62s per item (item 1 = 58s), total 15:26
- **No intro.** Item 1 starts at 00:00. No bumper, no "welcome back"
- **Zero tags**
- Numbered ALL-CAPS timestamps in the description
- Thumbnail: white bg, black condensed caps headline, **one word in red**,
  5×2 grid of 10 captioned circles

### Deliberate differentiator

Videos 2, 4 and 5 each **debunk a famous claim** — the casino oxygen myth, the
7-38-55 body-language rule, and the wine punt (where the honest answer is that
nobody agrees). Every competing channel in these niches repeats those myths.
The corrections are the product; they drive comments and they build the trust
that survives a fact-check in the comments section.

---

## 3. What is NOT done, and what it costs

These are scripts and specs, not rendered videos. Three things stand between
this and an upload:

**a) Voiceover** — ~2,300 words per video, ~14,000 characters. At typical
ElevenLabs Creator-tier rates that's roughly **$2–3 per video, ~$15 for all
five.** Trivial cost. Needs a cost gate before batch running regardless.

**b) Illustrations** — 15 body vignettes + 10 thumbnail circles per video = **125
images total.** Raw generation cost at SDXL-class rates is only ~$5–10.

**Note: fal.ai balance is exhausted (DEFECTS.md D20).** Needs topping up or an
alternative backend before any batch run.

But cost is not the real problem here. **Style consistency is.** All 125 images
must read as one hand. That is the actual work, and it is the same thing that
makes the channel defensible — see below.

**c) Render** — free. ffmpeg, local. The existing pipeline is a parameter change
from 1080×1920 to 16:9.

### The visual system is the whole moat

From the teardown: the reference channel hires animators continuously through
JDavo Media, and that spend is doing double duty. It's the visual identity, and
it's the **inauthenticity-policy shield** — YouTube's appeal process rejects
statements of intent and demands project files, drafts and production artifacts.

A stock-footage-plus-TTS build of this exact format has none of that, and sits
directly in the enforcement path that terminated 16 channels (35M subs, 4.7B
lifetime views) in January 2026.

So: do not clone their art style. Build an original one, keep the working files,
and keep the drafts. The paper trail is not overhead — it is the asset.

---

## 4. Pipeline mapping

| Stage | Status | Note |
|---|---|---|
| Topic + title selection | **done** | `topic_engine.py`, validated at +23 separation |
| Scripts (75 × 60s beats) | **done** | All five packages complete |
| Thumbnail specs | **done** | 50 vignettes specified with fills and captions |
| Source verification | **not started** | Per-video checklists written. Mandatory for 1 and 3 |
| Voiceover | blocked on cost gate | ~$15 total |
| Visual system | **the real work** | Must be original and provably hand-made |
| 16:9 long-form render | pipeline exists | Parameter change from the 1080×1920 renderer |
| 75 vertical cutdowns | **pipeline exists** | Segments run 53–69s; prepended hook carries the short ones over 60s |
| Multi-platform posting | infra exists | Composio OAuth still incomplete |

### The cutdown multiplier

**Corrected against a real render.** Video 05 was built end to end and its
segments measured **53.4–69.2s**, not the 58–62s estimated here originally.
**Only 5 of 15 cleared 60s unaided**; the other ten fell short by 0.2–6.6s.

That does not break the model, but it changes the workflow: the vertical hook
line each package already specifies gets *prepended* to the clip, and that ~4–6s
of extra speech is what carries a short segment over the threshold. Treat the
hook as load-bearing for monetisation, not just for retention. Segments under
~54s need a second beat added to the script, not just a hook.

Assume the same 53–69s spread for videos 01–04 until they are actually rendered.
Five videos yields:

- 5 × YouTube long-form at $6–12 RPM
- **75 × vertical clips**, each independently monetisable
- Segment inventory for a later 60-minute compilation

Each package names its strongest three verticals and supplies rewritten
first-second hooks for them, since the long-form opens cold and vertical can't.

---

## 5. Before you upload

1. **Run the source check** in each video file. Videos 1 and 3 are YMYL —
   medical-adjacent — and carry the highest burden. File a citation per claim.
2. **Keep the hedges.** Several scripts deliberately say "one hypothesis",
   "contested", "failed replication". Those are not weak writing. They are the
   thing that makes this survive a fact-check, and they are the differentiator
   against every competitor in these niches. Do not let a VO pass smooth them out.
3. **Designate correctly.** This is general-audience content, not made-for-kids.
   Do not mis-flag it in either direction.
4. **Keep every project file and draft.** That is the inauthenticity-policy
   defence and it only works if it exists before you need it.
