# Siim Land — content teardown

Captured 20–21 October 2026. Everything below is measured unless a line says otherwise.

**Who he is.** Estonian author/anthropologist, 234K YouTube subscribers, 411K Instagram followers,
2,835 Instagram posts. Bio: *"I help you reach top 1% health · 10x Bestselling author,
anthropologist."* Funnel is a Skool community (`skool.com/top1health`) reached by a comment keyword,
not a link in the caption.

His niche is longevity and metabolic health. **None of that transfers.** What transfers is the
machine underneath it, which is covered in [02-THE-METHOD.md](02-THE-METHOD.md).

---

## Top 10 YouTube Shorts — measured

Pulled the channel's whole Shorts catalogue (96 shorts) through the innertube continuation API and
ranked by view count. View counts are YouTube's own rounded figures. Raw data:
[`data/siimland-shorts-ranked.json`](data/siimland-shorts-ranked.json).

| # | Views | Title | Len | Archetype |
|---|------:|-------|----:|-----------|
| 1 | 91,000 | Foods That Age You Faster **That Are Not Sugar** | 2:18 | Non-obvious villain |
| 2 | 74,000 | 6 Foods You Should Add To Your Diet | 1:15 | Additive listicle |
| 3 | 62,000 | **Don't Believe** the Cardio Myth | 1:45 | Myth correction |
| 4 | 55,000 | Why I Started **MEGADOSING** Glycine | 1:33 | n=1 protocol |
| 5 | 49,000 | Why Kiwis Are a **GOATED** Fruit | 2:03 | Single-item champion |
| 6 | 47,000 | More Muscle **Won't Save You If You Skip This** | 2:43 | Missing variable |
| 7 | 46,000 | **Weird Body Parts** That Tell How Long You Will Live | 1:59 | Self-diagnostic |
| 8 | 44,000 | **Do** 10 Squats Replace 30 min of Walking**?** | 2:00 | Myth correction |
| 9 | 40,000 | God Tier vs Junk Tier Supplements Ranked (Part 1) | 2:07 | Tier ranking |
| 10 | 40,000 | Smart vs Dumb Supplement Stack | 0:11 | Tier ranking |

Next ten, which confirm the archetypes rather than add new ones: God Tier vs Junk Tier *Exercises*
(39K), God Tier vs Junk Tier Supplements *Part 2* (36K), Foods That Boost Collagen (29K), The 6 Types
of People to Live the Longest (27K), Weird Skin Signs That Predict How Long You'll Live (21K), What
Everyone Gets Wrong About Haaland's Diet (21K), Your Second Heart Is Destroying Your Metabolism (20K),
1 Minute to Get Into Top 1% of Health (20K), I Took Glycine and NAC to See What Happens (20K),
Astaxanthin — Does This New Study Change My Mind (17K).

### Four things the ranking shows that the titles alone do not

**1. These are not 15-second shorts.** Nine of the top ten run **1:15 to 2:43**. The format is a
two-minute vertical mini-lecture. He is buying watch time with substance, not with a loop. Any
recreation that compresses to 15 seconds is copying the wrong thing.

**2. The #1 short wins on an exclusion.** *"Foods That Age You Faster **That Are Not Sugar**"* — the
title amputates the answer the viewer already has. You cannot resolve it by guessing. Compare #5's
*"Why Kiwis Are a GOATED Fruit"*, same subject area, half the views, because the title gives you the
answer. **The hook is a question the viewer cannot close in their head.**

**3. Correction outperforms instruction.** Three of the top ten are debunks (#1, #3, #8), plus #6's
"you're doing this but missing that." He gets more reach telling people a popular claim is wrong than
telling them what to do. The audience arrives already holding the belief, so the hook does no setup
work.

**4. Tier rankings are his content engine.** Three in the top ten, and he runs them as Part 1 / Part 2
across both supplements and exercises. One format, indefinitely repeatable, with a built-in open loop.

### The script architecture

Full transcript of #8 (44K views, 2:00) is at
[`data/transcript-10-squats.json3`](data/transcript-10-squats.json3). Beat map with his real
timestamps:

| Time | Beat | What he actually says |
|------|------|----------------------|
| 0:00 | **State the claim, cold** | "On social media, there's been headlines that 10 squats beats 30 minutes of walking." |
| 0:06 | **Steelman it** | "Sounds amazing… that sounds like the best deal in the world in terms of time management." |
| 0:12 | **Pivot** | "However, the study that's used to support this claim didn't show or investigate anything close to that." |
| 0:18 | **"Here's what actually happened"** | Walks the real study design — groups, intervals, durations |
| 0:52 | **The real finding + mechanism** | "…not because squats are magic, it's because they moved more often and activated large muscles repeatedly." |
| 1:14 | **The limitation** | "They didn't look at fat loss, they didn't look at fitness, they didn't look at long-term health." |
| 1:21 | **Stronger evidence, hard number** | "people who walk at least 8,700 steps a day have up to 60% lower mortality risk" |
| 1:35 | **The payload** | The soleus muscle pumping blood back to the heart — the "I didn't know that" beat |
| 1:49 | **Corrected protocol** | "move every 30 to 60 minutes for at least one to two or three minutes" |

No intro. No "hey guys." No channel branding. The first words are the claim.

### Cross-checked against a second transcript

[`data/transcript-cardio-myth.json3`](data/transcript-cardio-myth.json3) — #3, *Don't Believe the
Cardio Myth*, 62K views, 1:45. A second, independent myth correction. The beat map above survives it
intact, and four things sharpen:

**1. The steelman has two forms.** In the squats video he steelmans the *viral claim* ("sounds
amazing… the best deal in the world"). Here he steelmans the *skeptic*: "Yes, people who do a lot of
cardio are usually thinner, but that's because it's their sport." Either way the move is identical —
**concede what the other side gets right, and give the reason, before turning.** Never dismiss first.

**2. De-hyping is not one slot — it recurs.** He de-hypes at 0:16, *before* making his own case
("Obviously, you should do both strength training and cardio, but when compared directly…"), and
again at 0:54 refusing the maximalist reading ("The combination… is better than either one alone").
It appears at least twice per video, and at least once *ahead* of his own claim.

**3. The payload beat is a number nobody else is citing.** In the squats video it's a study figure
(8,700 steps, 60% lower mortality). Here it's his own body — "my VO2 max was 60, which is very high
not only for my age, but also in terms of my physique." Study number or personal number, the slot is
the same and it sits at 75–88% of runtime.

**4. The protocol is sometimes counted out loud.** "First, do strength training regularly. Second,
consume enough calories and protein… And third, do cardio." The squats video closes on a single
corrected rule instead. **One rule or three numbered steps — both work; vagueness doesn't.**

He also closes on a personal arc rather than a CTA: "As I improved my cardio, I also started to
enjoy it a lot more, and it didn't ruin my physique." No subscribe ask, no link.

### And a third, from a different archetype

[`data/transcript-kiwi-listicle.json3`](data/transcript-kiwi-listicle.json3) — #5, *Why Kiwis Are a
GOATED Fruit*, 49K views, 2:03. Not a debunk, so it tests the map rather than repeating it. **The
listicle runs a different structure**, and it is worth having both:

- **No steelman, no pivot.** There is nothing to correct, so those two beats simply don't exist. The
  hook states the claim and promises enumeration: *"Here are seven human research-backed reasons
  why."* Note the evidence tier is declared **inside the hook** — "human research-backed."
- **The de-hype moves inside every item** instead of occupying one slot. Four of the seven carry
  their own caveat, including the very first and strongest one: *"This wasn't a controlled trial, but
  other studies have found similar results"* · *"in adults who had low vitamin C levels"* ·
  *"slightly more than eating an apple"* · *"although it doesn't reliably prevent infections."*
- **Every item carries a dose and a duration.** "Two kiwis before bed", "two golden kiwis per day",
  "three kiwis a day for eight weeks". Never a bare claim — always a quantity and a time.
- **Then the specific numbers:** 35% faster to sleep, 13% longer.

**This also corrects a line in the section below.** He *does* use an outro CTA on YouTube — this one
ends on "take the health assessment in our top 1% health community, link in the description." The
two myth corrections close on a protocol and a personal arc instead. So an outro CTA is archetype-
dependent, not absent. The Instagram comment-keyword finding is unaffected.

> **Remaining gap.** Three of the top ten. YouTube rate-limited (HTTP 429) on the other seven and
> several rounds of backoff did not clear it — it is IP-level. Three transcripts across **two
> distinct archetypes**, plus 96 ranked titles, the observed visual grammar and 12 Instagram
> captions, is a sound base. Retry from another network if you want a fourth.

### Visual grammar

Observed directly by playing the videos.

- **On-screen receipts.** In #1 he overlays a screenshot of the actual National Cancer Institute page
  ("Chemicals in Meat Cooked at High Temperatures and Cancer Risk") on top of b-roll of meat on a
  grill. The source is *shown*, not cited.
- **B-roll matched to the noun being spoken.** Meat on a grill while discussing meat.
- **Burned-in captions**, bottom third, two lines, high contrast.
- **Tier list builds live.** In #9 a five-row colour-coded tier list ("Godtier / Good / Okay / …")
  occupies the left of frame while he talks on the right; items land as white cards ("NAC") one at a
  time. The board is a persistent scoreboard that holds retention between items.
- **The talking head is a cutaway**, not the opener.

---

## Instagram — what is reachable, and what is not

**Read this before using the ranking below.** Instagram serves a logged-out visitor only **12 posts**
of the 2,835 on the account, and `web_profile_info` returns `require_login: true`. **Like counts and
view counts are not publicly available at all.** Public mirrors (imgsed, picnob, imginn) are dead or
403. Search engines have not indexed his posts.

So an all-time top 10 by engagement **cannot be produced without logging into Instagram**, and I have
not done that. What follows is the 12 publicly reachable posts ranked by **comment count**, which is
the one public engagement number the embed exposes. It is a recent-window sample, not a career
ranking. Raw data: [`data/siimland-ig-captions.json`](data/siimland-ig-captions.json).

| # | Comments | Post | Type |
|---|---------:|------|------|
| 1 | 299 | Wedding announcement *(pinned, 2022)* | Personal — not a repeatable format |
| 2 | 212 | "I went from good metabolic health to elite metabolic health" | n=1 protocol |
| 3 | 149 | Heart stiffness, VO2 max and a 2-year RCT | Study + n=1 |
| 4 | 93 | "Do you need to megadose creatine for brain health?" | Myth correction |
| 5 | 70 | "Aging can happen in bursts" (Stanford, ages 44 and 60) | Study breakdown |
| 6 | 11 | The 24-hour circadian rhythm, hour by hour | Reference chart |
| 7 | 11 | "You're already consistent. The question is: with what?" | Mindset |
| 8 | 11 | Collagen synthesis needs glycine *(reel)* | Single-mechanism |
| 9 | 5 | Speed-of-processing training, ~25% lower dementia hazard | Study breakdown |
| 10 | 5 | Research-backed methods to improve sleep | Protocol list |
| — | n/a | "7 benchmarks" for metabolic health | Self-diagnostic |
| — | n/a | Longevity beyond food, fitness and supplements | Listicle |

**The ranking is thin but the pattern is not.** The top four non-personal posts (212, 149, 93, 70) are
all the same two things: *a study broken down honestly* or *his own numbers before-and-after*. The
mindset post and the reference chart sit at 11. On Instagram, **specific numbers out-pull good
advice** by roughly an order of magnitude.

### The caption architecture

All 12 captions run the same nine-part structure. From the 212-comment post and the "7 benchmarks"
post:

1. **`Save this post ✅️`** or a one-line claim, as the literal first line
2. **The claim**, one sentence — *"I went from good metabolic health to elite metabolic health."*
3. **The numbers, as a before → after block** — `HbA1c: 5.2% → 4.5%`, `Visceral fat: 359 → 54 grams`
4. **The counter-intuitive twist** — *"And I didn't achieve this by cutting carbohydrates. In fact, I
   went from around 100 grams of carbs to often 300+ grams per day."*
5. **The de-hype paragraph** — *"This doesn't mean everyone suddenly gets old at 44 or 60."* ·
   *"25% lower hazard is a relative comparison, not a 25% point reduction or guaranteed prevention."* ·
   *"you don't need to copy my exact diet."*
6. **Citations inline** — `(PMID: 39647778)`. Actual PubMed IDs, in an Instagram caption.
7. **The protocol**, as `→` or `-` bullets
8. **Comment-keyword CTA** — *"Comment TOP1% to join"* + a four-bullet list of what you get
9. **`@siimland` + 2–4 narrow hashtags** — `#vo2max #cardio`, not `#fitness #motivation`

Point 5 is the engine, and it is the part everyone copying him leaves out. He spends real caption
space arguing *against* his own headline. That is what buys him the one claim he does make.

---

## What he never does

Worth listing, because these are the defaults for the category he is beating:

- No "hey guys," no intro, no subscribe ask inside the short. *(An outro CTA to his community does
  appear on the listicle archetype — see the kiwi transcript above. The debunks close on a protocol
  instead.)*
- No urgency, no countdown, no scarcity
- No link in the caption — the CTA is a comment keyword, which keeps engagement on-platform
- No round numbers without a source
- No claim left un-caveated
