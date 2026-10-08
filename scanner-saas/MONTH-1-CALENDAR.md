# Month 1 Calendar — August 2026

Owner: Mory
Companion docs: GAME-PLAN.md · SCAN-OUTPUT-SPEC.md · ARCHITECTURE.md · GLOSSARY.md
Month starts Saturday 1 August 2026.

---

## What this month is and is not

**Is:** licensing path decided, accuracy measured, demand tested with real
traffic, scanner + comp pipeline built, closed beta running with real resellers.

**Is not:** launch. The realistic build is 6–10 weeks. Anyone selling you a
30-day launch is selling you a comp engine that generates refund requests.

**End-of-month success looks like:**
- A written answer from a data licensor (yes or no — either is progress)
- A measured identification accuracy number nobody else in this category has
- A landing page with real waitlist signups from real creative
- A working scan → comps → score pipeline
- 10–20 real resellers using it and complaining specifically

**The compression nobody mentions:** you can test demand in Week 1 with your
render pipeline and a landing page, before the product exists. If the hook
doesn't pull, you learn it in seven days instead of six weeks.

---

## The three gates

Everything else is optional next to these. If you have five hours in a week,
spend them here.

| Gate | Why it blocks everything | Deadline |
|---|---|---|
| **Licensing answer** | Determines whether you have a legal spine or are 100% unlicensed scraping | Email Day 1, answer by Day 28 |
| **Eval set + accuracy number** | You cannot price, market, or debug without it. No competitor has one. | Measured by Day 14 |
| **Demand signal** | Tells you whether the creative pulls before you spend six weeks building | First data by Day 10 |

---

# WEEK 1 — Aug 1–7 · Foundations and the demand test

Theme: send the emails that take weeks to answer, and get creative in the water.

### Sat Aug 1 — Sourcing trip #1 (eval set) · 4–5 hrs
- Go thrift with your phone. **Photograph 60–80 garments**: full item, then the
  inner tag close-up. Log what you'd guess it's worth.
- Shoot **raw B-roll while you're there** — racks, hands flipping tags, the
  walk-in shot. You need unique footage per render (see Week 1 content note).
- Do not buy anything. You're collecting data, not inventory.
- **Done when:** 60+ item folders, each with 2+ photos, in a structured directory.

### Sun Aug 2 — Eval set labeling, part 1 · 3–4 hrs
- For each garment, find the real sold comps manually (eBay sold filter,
  Poshmark sold, Depop). Record: brand, era if determinable, actual sold median,
  n comps found, and whether you could identify it at all.
- **This is the ground truth.** It's tedious. It is the highest-value work in
  the entire month.
- **Done when:** 60 rows of labeled truth in a spreadsheet.

### Mon Aug 3 — The two emails + the entity · 2–3 hrs
- **Email PriceCharting** requesting written commercial redistribution
  permission. State plainly: consumer web app, you surface derived aggregates
  not raw rows, you'll link back. The $49/mo tier is not the deal — the written
  permission is.
- **Email one backup licensor** in parallel. Do not serialize this.
- **Form the LLC.** ~$300–800. The operating entity must never hold marketplace
  seller accounts.
- **Done when:** two emails sent, LLC filing submitted.

### Tue Aug 4 — Name and domain · 2 hrs
- Pick a vertical-specific name. Two syllables if you can.
- Check .com availability. **Run a USPTO search** — do not skip this.
- Buy the domain. Buy the obvious variant too (Polifly runs .io and .bet).
- **Done when:** domain registered, USPTO search clean.

### Wed Aug 5 — Landing page · 4–6 hrs
- One page. Single message. No product needed.
- Hero: three verbs. **"Snap the tag. Know the year. Know the price."**
- Below: the problem (a 1993 tee and a 2015 reprint look identical, differ 10–20x),
  three fake-but-honest screenshots of the result card, email capture.
- **Waitlist only. No payment, no promises of a date.**
- Vercel + a form → Supabase or a sheet. Ship it ugly.
- **Done when:** live at your domain, capturing emails, UTM params persisted.

### Thu Aug 6 — Creative batch #1 · 4–5 hrs
- Render **12 variants** through your existing pipeline. Format:
  `tag close-up → year callout → sold price reveal → score`
- **Vary genuinely**: different item, different B-roll, different hook, different
  score. TikTok's FYF standards demote near-identical output at the *account*
  level, and your accounts are behaviorally clustered.
- Hooks to test: the shock reveal ("$4 → $180"), the mistake ("everyone passes
  this tag"), the teaching ("this one stitch = 10x").
- **Zero dollar-earnings claims.** No "I made $400." Lead with the *decision*.
- **Done when:** 12 distinct renders, each with unique footage.

### Fri Aug 7 — Post + instrument · 2 hrs
- Post across accounts. Unique short link per account so you can attribute.
- Set up the metrics sheet: views, link clicks, waitlist signups, per account,
  per hook.
- **Done when:** posting live, tracking live.

**Week 1 minimum if time collapses:** the two emails (Mon), the eval-set trip
(Sat), the landing page (Wed). Those three.

---

# WEEK 2 — Aug 8–14 · Measure accuracy, build the scanner

Theme: find out whether this can work at all.

### Sat Aug 8 — Sourcing trip #2 · 4–5 hrs
- Another 60–80 garments. Target 150+ total. Deliberately include hard cases:
  no-tag items, faded tags, unbranded, damaged.
- More B-roll.

### Sun Aug 9 — Eval set labeling, part 2 · 4 hrs
- Finish labeling to 150+ rows.
- **Done when:** the eval set is complete and structured.

### Mon Aug 10 — Read Week 1 creative data · 2 hrs
- Which hook pulled? What was view→click? Click→signup?
- **Decision point:** if median views are in the low hundreds and clicks are
  near zero across all 12, the creative is wrong — fix the hook before building
  more product. This is the cheapest lesson available all month.

### Tue Aug 11 – Wed Aug 12 — The accuracy harness · 8–10 hrs
- Script: for each eval item, send the photo to Claude Haiku 4.5 with a forced
  tool-use JSON schema returning `{brand, model, category, era_signals,
  rn_number, search_query, confidence}`.
- Run the whole eval set. Compare against your labels.
- **Measure three numbers:**
  1. Identification hit rate (did it name the right thing?)
  2. RN/tag OCR success rate (can it read the tag at all?)
  3. Confidence calibration (when it says 0.9, is it right 90% of the time?)
- **Done when:** you have three percentages nobody else in this category has.

### Thu Aug 13 — Accuracy go/no-go · 2 hrs
- **If ID hit rate <50%:** the product does not work yet. Iterate the prompt,
  try a second model, or narrow the vertical further (e.g. branded vintage only)
  before proceeding.
- **If RN OCR <60%:** the tag wedge is weaker than assumed. Reconsider whether
  the moat is real.
- Write the number down. It becomes your marketing claim later — and it must be
  substantiated, because the FTC has acted on exactly this (98% claimed vs 53%
  actual).

### Fri Aug 14 — Creative batch #2 + shell start · 4 hrs
- 12 more renders leaning into whichever hook won.
- Start the app shell: Next.js, Supabase auth, R2 presigned upload.

**Week 2 minimum:** the accuracy harness. Everything else can slip.

---

# WEEK 3 — Aug 15–21 · The comp pipeline (the hard part)

Theme: this is where the time actually goes. Budget accordingly.

### Sat Aug 15 — Sourcing #3 + B-roll · 3 hrs
Keep the eval set growing. Keep the footage library growing.

### Sun Aug 16 — Rest or content · 2 hrs
Render batch #3. Do not build on Sundays every week — you will burn out and
you still have Celeste running.

### Mon Aug 17 — Vendor abstraction + two providers · 6 hrs
- One `CompProvider` interface. Two live implementations (SoldComps + an Apify
  actor as hot spare). Vendor swap must be a **config change**.
- **Done when:** you can flip providers with an env var.

### Tue Aug 18 — Cache layer · 5 hrs
- Cache key: `brand + garment_type + era + size`. **Not** unique item.
- 7–30 day TTL. Store derived aggregates permanently; raw rows expire.
- **Instrument cache hit rate from the first query.** This is a kill trigger.

### Wed Aug 19 — The statistics layer · 6 hrs
Pure code, no LLM:
- Regex-drop lots and bundles ("lot of 12", "bundle")
- IQR outlier trim
- Bucket by condition
- Flag Best-Offer-Accepted rows as upper bounds (they bias medians *high*, i.e.
  toward telling people to buy — your errors are not symmetric)
- **n < 5 → return "insufficient data."** Never guess.
- Output: median, p25, p75, n, date span

### Thu Aug 20 — Fee math + the RN chain · 5 hrs
- Fee calculator: eBay ~13.25–13.6% + $0.30/$0.40, Poshmark 20%, Mercari 10%,
  Depop 0% + 3.3% + $0.45, Grailed 9% + 2.9% + $0.30. Pure code, zero data cost.
- RN/WPL lookup against the FTC RN Query database → manufacturer + "not before"
  date. **This is the moat. Do not skip it to save a day.**

### Fri Aug 21 — Result card end to end · 5 hrs
- Wire it: photo → identify → comps → statistics → fees → score → card.
- Implement the degradation ladder from SCAN-OUTPUT-SPEC §7.
- **Done when:** you can scan a real garment and get a real, honest card.

**Week 3 minimum:** vendor abstraction + statistics layer. Without those you
have a demo, not a product.

---

# WEEK 4 — Aug 22–28 · Money, compliance, beta

Theme: make it chargeable and put it in front of strangers.

### Sat Aug 22 — Beta recruiting · 3 hrs
- Post in r/Flipping, r/ThriftStoreHauls, r/VintageFashion asking for 15–20
  beta testers. **Read each subreddit's self-promo rules first** — getting
  banned from your own audience on day one is a real and common own-goal.
- Offer free access for honest feedback. Not a discount. Free.

### Sun Aug 23 — Content + beta onboarding · 3 hrs
Render batch #4. Onboard whoever replied.

### Mon Aug 24 — Payments · 6 hrs
- **Merchant of record (Paddle or Lemon Squeezy)** as primary, or Stripe with an
  MoR standing by. Stripe's prohibited list names both halves of this model.
- Tiers: $19 / 200 scans, $39 / 500, $79 / 1,500, $0.12 overage.
- $1 for 7 days. **Force plan choice at signup.** **Hard-cap trial scans at
  10–15, server-side.**
- Annual option at ~20% off from day one.

### Tue Aug 25 — Compliance checkout · 5 hrs
Build to California AB 2863 as the spec (it also satisfies ROSCA and most state
ARLs):
- Price + renewal date in visual proximity to the pay button
- Express consent checkbox, separate from T&Cs
- Terms emailed at signup
- **Your own day-3 and day-5 reminders** (the processor's fires at signup on a
  7-day trial and is useless)
- Genuine one-click cancel, no retention interstitial
- Billing descriptor matching your brand name, under 10 characters

### Wed Aug 26 — Quota + abuse controls · 5 hrs
- Server-side quota check **before** the vision call
- Per-IP signup rate limits, email verification before checkout
- Fraud rules tightened — a $1 price point is the textbook card-testing profile
- Cost-per-scan dashboard. You need to see margin daily, not monthly.

### Thu Aug 27 — Disclaimers + counsel · 4 hrs
- Results-screen disclaimer (not buried in ToS — reliance forms when the verdict
  renders): enumerated prohibited uses, explicit concession it may misidentify
  the item entirely, no-reliance clause naming overpayment and lost profit.
- **Ban the word "appraisal" everywhere.** Ship "estimated resale range."
- Book 2–4 hours of licensed counsel (~$500–1,500) on: the trial/checkout flow,
  the disclaimer, and entity/seller-account separation.

### Fri Aug 28 — Beta live · 4 hrs
- Turn on beta access for the 15–20 recruits.
- Nightly accuracy canary against the eval set — alert on **drift**, not just
  HTTP errors. A parser that fails quietly is a liability engine.

---

# DAYS 29–31 — Aug 29–31 · Measure and decide

### Sat Aug 29 — Sourcing + watch beta usage · 3 hrs
### Sun Aug 30 — Read the numbers · 3 hrs

Pull every kill-trigger metric:

| Metric | Threshold | Status |
|---|---|---|
| Comp cache hit rate | <50% = the vertical dissent was right | |
| ID accuracy | <50% = product doesn't work yet | |
| Beta scans per user per week | <5 = not a habit | |
| Waitlist → beta activation | <20% = weak intent | |
| Cost per scan | above model = re-price | |
| Licensing answer | received? | |

### Mon Aug 31 — Month 2 plan · 3 hrs
Decide, in writing:
- Launch date (realistically mid-to-late September)
- Whether the vertical survives the cache-hit number
- Whether the price holds at $39
- Whether creative pulled well enough to fund paid amplification

---

## The weekly rhythm (every week, non-negotiable)

| Cadence | Task | Time |
|---|---|---|
| Sat | Sourcing trip — eval data + B-roll | 3–5 hrs |
| 2×/week | Render + post content batch | 4 hrs |
| Mon | Read last week's creative numbers | 1 hr |
| Fri | Update kill-trigger metrics | 30 min |
| Daily | Check cost-per-scan dashboard once live | 5 min |

---

## What to deliberately NOT do this month

Discipline is most of the value here.

- **No SEO.** A new domain does not rank on commercial queries in 90 days, and
  Underpriced already owns your keywords at $3/mo. Month 4+ asset.
- **No paid ads.** Not until you have a measured CAC and the $39 price live.
- **No cross-marketplace comp scraping.** Ship the fee *calculator* — 80% of the
  insight, zero extra legal counterparties. Poshmark has no API at all.
- **No second product.** The calorie tracker is dead. Leave it dead.
- **No eBay developer agreement.** Signing it converts arms-length exposure into
  willful breach of a contract you personally executed.
- **No horizontal expansion.** "Appraise anything" is how this product dies. One
  vertical for six months.
- **No feature you cannot defend in a 15-second video.**

---

## Honest time budget

Weeks 1–2: ~20 hrs/week. Weeks 3–4: ~25 hrs/week (the comp pipeline is heavy).

If you have less than 15 hrs/week, the month still works but slips ~2 weeks —
cut content batches to one per week and keep the three gates.

If you have less than 8 hrs/week, do only the gates: licensing email, eval set,
landing page + creative test. Those three answer whether the business is real,
and they cost about 20 hours total.
