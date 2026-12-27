# Phase 3 — Mass Desire (Breakthrough Advertising Ch. 1)

**Corpus: 12,687 reviews across nine brands. 1,943 of them 1–2★.**
Reproduce with `tools/desire_analysis.py`.

---

## Method, and its proxies

Schwartz scores a mass desire on three dimensions — **urgency**, **staying
power**, **scope**. Those are qualities of people, not of text, so each is
measured here through a declared proxy. Stating them makes the reasoning
checkable:

| Dimension | Proxy | Rationale |
|---|---|---|
| **Scope** | share of all reviews raising the theme | *"the number of people who share this desire"* |
| **Urgency** | share of **1–2★** reviews raising it | A theme people complain about when it fails is one they feel acutely |
| **Staying power** | share of a theme's mentions co-occurring with habitual/repeat language (*"every day"*, *"bought another"*, *"live in them"*) | Schwartz's test is whether a desire can be satisfied once and go quiet |

**Rates are computed only over brands whose widgets demonstrably surface
negatives** — Girlfriend, Set Active, AYBL, Gymshark. Pooling Halara's 0% or
CRZ Yoga's 0% into a denominator would silently understate every objection
(see [03-brand-corpus.md](03-brand-corpus.md)).

---

## ⚠ The segment changes the answer — so the pooled table is misleading

The first pooled run showed **opacity/squat-proof** dominating urgency at
40.1%, which would have been the headline. It does not survive a robustness
check:

| | Negatives | "Sheer" complaints |
|---|---|---|
| **Gymshark** | 1,798 | **687 — 38.2%** |
| **Everyone else** | 145 | **8 — 5.5%** |

A **7× gap**. Gymshark is **71% of the pooled corpus** and is a *training*
brand whose customers squat under gym lighting; its own README also warns that
*"Gymshark's squat-proof sub-rating is unreliable before 2024-10-21."*

So squat-proof is a real and severe desire **in the heavy-training segment**
and a minor one elsewhere. That is a Ch. 5 splinter-market fact, not a
market-wide one. Since the subject product is sold for *"Yoga, Pilates,
Workouts, Office/Commute, Travel"*, **the lifestyle cut is the relevant one**
and is used below.

---

## The scored table — lifestyle segment (n=3,619; 145 negatives)

| Mass desire | Mentions | Scope | Urgency | Staying | Score |
|---|---|---|---|---|---|
| **Comfort / softness** | 1,441 | **39.8%** | 11.7% | 8.5% | **0.628** |
| **Pockets** | 517 | **14.3%** | 9.7% | 11.6% | **0.465** |
| Feeling confident in them | 376 | 10.4% | 9.7% | 11.7% | 0.419 |
| **Compression that holds without squeezing** | 339 | 9.4% | **13.1%** | 9.1% | 0.413 |
| Fit / sizing confidence | 476 | 13.2% | **13.1%** | 5.0% | 0.379 |
| Waistband stays put | 252 | 7.0% | 11.0% | 7.9% | 0.337 |
| Value vs premium brands | 109 | 3.0% | 10.3% | 12.8% | 0.293 |
| Works beyond the gym | 272 | 7.5% | 1.4% | **30.5%** | 0.271 |
| Opacity / squat-proof | 122 | 3.4% | 6.9% | 9.0% | 0.236 |
| Durability / no pilling | 72 | 2.0% | 6.2% | 13.9% | 0.221 |
| **Tummy control / flat front** | 110 | **3.0%** | **2.1%** | 9.1% | **0.153** |
| **Shaping / visible lift** | 132 | **3.6%** | **2.1%** | 6.8% | **0.148** |

⚠️ With 145 negatives, urgency figures are **indicative, not precise**. Scope,
resting on 3,619 reviews, is solid.

---

## The finding that matters

**The product's headline promises rank last.**

Its name is *"High Waisted **Scrunch Butt Lifting Tummy Control Shaping**
Training Leggings **with Pockets**"*. Of those promises:

| Promise | Scope | Urgency | Rank of 12 |
|---|---|---|---|
| Shaping / butt lift | 3.6% | 2.1% | **12th** |
| Tummy control | 3.0% | 2.1% | **11th** |
| **Pockets** | **14.3%** | 9.7% | **2nd** |

And these are **stable across both cuts** — tummy control is 3.1% at Gymshark
and 3.0% elsewhere; shaping is 3.7% and 3.6%. This is not a segment artifact.

**Only *pockets* carries mass.** And pockets is the one promise buried at the
*end* of the product name.

### Independently corroborated

Two separate corpora, gathered months apart by different methods, agree:

- This corpus: pockets **14.3%** scope, second of twelve.
- `celeste-ad-workflow/REVIEW-RESEARCH.md`, keyword table over 300 reviews:
  **pockets 115** — the single largest theme, ahead of fit (106), exercise
  (78), softness (55).
- The `celeste-leggings-ads` skill states it outright: *"What they repeat:
  **pockets** above everything else."*

---

## ⚠ But tummy control is probably *displaced*, not absent

A low score here means **the words are rare**, not necessarily that the desire
is weak. Schwartz devotes much of Ch. 2 to desires that *cannot be put bluntly
into words* — his examples are deodorant and halitosis, where the direct
statement is unusable and the desire has to be reached sideways.

"This hides my belly" is exactly that kind of sentence. People do not write it.
They write **"flattering"** and **"confident"** — and *Feeling confident in
them* scores **10.4% scope / 9.7% urgency**, more than three times tummy
control's measured scope.

**So the correct reading is not "tummy control doesn't matter."** It is:

> Tummy control is a real desire that the market expresses as *confidence* and
> *flattering*, not as *tummy control*. A headline using the literal words is
> speaking a vocabulary buyers don't use about themselves.

That distinction is the difference between dropping the appeal and
**re-verbalizing** it (Ch. 4).

---

## Schwartz's classification

| Desire | Force type | Consequence |
|---|---|---|
| **Comfort** | Permanent — **Mass Instinct** | Never fades. But every brand claims it; *"buttery soft"* is exhausted |
| **Pockets** | Permanent — **unsolved technological problem** | *"Until the problem is finally solved, the customers will buy and try — buy and try again"* |
| **Fit / sizing confidence** | Permanent — **unsolved technological problem** | #1 objection (6.9%). Nobody has solved it |
| **Compression without squeezing** | Permanent — **unsolved technological problem** | Joint-highest urgency. *"Too tight"* is 5.5% of negatives *while* comfort is the largest theme — the market wants both and is not getting them |
| Tummy control / shaping | Permanent — Mass Instinct | Real, but verbally displaced into "confident" / "flattering" |
| Works beyond the gym | **Force of Change** | Highest staying power (30.5%) — the athleisure trend, still running |

---

## The dominant desire

> *"Your choice among these alternate desires is the most important step you
> will take in writing your ad. If it is wrong, nothing else that you do in the
> ad will matter."*

**Chosen: "holds me in without hurting" — the compression/comfort tension.**

Why it wins on all three dimensions at once:

- **Urgency — highest measured (13.1%).** The market is actively failing here:
  *"too tight / restrictive"* is 5.5% of negatives *at the same time* as comfort
  is the single largest theme at 39.8%. People want to be held and not squeezed,
  and are getting one or the other.
- **Scope — genuinely large.** 9.4% speak to it directly, but it sits on top of
  comfort's 39.8%, the biggest theme in the corpus. It is not a niche.
- **Staying power — recurring.** It is a property of every wear, not a problem
  solved once.
- **Unsolved.** Schwartz's most profitable condition — a mass technological
  problem nobody has cracked.

Crucially, **this is the desire the product's actual mechanism already
addresses.** Halara's own lead claim is *"Perfected through over 50 tests, the
triple-layer design delivers a **secure fit without the squeeze**."* That
mechanism is aimed squarely at the highest-urgency desire in the market.

> **The mechanism is well aimed. The vocabulary is not.** The product leads with
> "Tummy Control / Butt Lifting" — ranked 11th and 12th — while its own
> supporting copy already contains the stronger appeal.

### Strong secondary: pockets

Second-highest score (0.465), an unsolved practical problem, and the one promise
already in the product name with real mass. Likely a **splinter market** in its
own right (Ch. 5) — the "I need somewhere for my phone" buyer is not the same
person as the "hold me in" buyer, and deserves her own copy rather than a
shared headline.

### Explicitly rejected, and why

| Rejected | Reason |
|---|---|
| **Comfort alone** | Highest scope but **Stage 4–5 exhausted**. Every competitor says "buttery soft." A bare comfort claim is an Echo Ad |
| **Squat-proof / opacity** | 40.1% urgency pooled is a **Gymshark artifact** (38.2% vs 5.5%). Real for heavy training, minor for this product's stated uses |
| **Butt lift / shaping** | Last of twelve on both dimensions, stable across cuts |
| **Tummy control, literally worded** | 11th of twelve **as vocabulary**. Keep the benefit, change the words |
| **Value vs lululemon** | Decent urgency but only 3.0% scope, and it invites a price fight we cannot win at $39.95 against a $6.99 COGS story |

---

## The education test

> *"When it tries to create this desire, it is no longer advertising but
> education."*

The chosen desire passes. Nobody needs teaching that leggings either squeeze or
sag — **5.5% of unhappy buyers volunteer it unprompted**, and comfort is the
most-discussed subject in the corpus. The desire exists; it needs channelling,
not creating.

By contrast, "you should want a W-shaped butt-lift band" would be education —
the market is not asking for it in these words.

---

## What carries into Phase 4 and 5

1. **The headline must not lead with "tummy control" or "butt lifting."**
   Ranked 11th and 12th, stable across segments.
2. **The appeal is the comfort/compression tension**, expressed in the
   market's own words — *held*, *not squeezed*, *flattering*, *confident* —
   never the clinical phrases.
3. **Pockets deserves its own splinter campaign**, not a slot in a shared
   headline.
4. **"Confident" and "flattering" are the verbalization of tummy control.**
   That is a Ch. 4 problem, and it is where the shaping benefit should live.
5. **Sizing is the #1 objection (6.9%)** and the category's biggest unsolved
   problem — Ch. 10 Redefinition material, and possibly a mechanism opportunity.
