# Game Plan — Resale / Flip Appraiser

Status: v1 · 2026-07-30
Owner: Mory
Based on: 6 research agents + 3 adversarial critics, 1.3M tokens, 414 tool calls
Supersedes the open items in ARCHITECTURE.md and SCAN-OUTPUT-SPEC.md

---

## 0. Bottom line

**Build it — but not the version described.** Three findings invert the plan:

1. **At $12–15/mo the business cannot buy traffic.** TikTok's 2025 benchmark CPA is
   $32.74 against an allowable CAC of $4–6 at that price. Paid is 6–9x underwater
   and can never be switched on. At $39/mo allowable CAC becomes $12–30 and paid
   is reachable. **The pricing decision is the distribution decision.**
2. **Do NOT apply for eBay API access.** Counterintuitive, but eBay's API License
   Agreement (24 Jun 2025) bars using eBay Content to model or suggest prices, and
   bars feeding "Restricted API" data into third-party generative AI. Signing it
   converts arms-length exposure into willful breach of a contract you personally
   executed. Not having access is legally safer than having it.
3. **Flat pricing inverts your margin curve.** Value is usage-proportional; a flat
   plan means your most-retained users are your least-profitable. Both operators
   who actually run this business (Underpriced, Flippr) meter scans. That is not
   a coincidence.

Kill triggers are in §10. Take them seriously — they are pre-committed for a
reason.

---

## 1. The vertical: vintage / secondhand clothing

**Decision made against one dissent. Read the dissent.**

**Why it wins:**

| Factor | Clothing | Next best |
|---|---|---|
| Scan recurrence | 300–500 items/hr, 3–5 store visits/wk | Tools: 1–2 per estate sale |
| Audience | r/ThriftStoreHauls 4.1M, r/VintageFashion 1.7M, r/Flipping 501k | r/Tools 994k |
| Creator genre | #thriftflip ~14B views (unverified but directionally huge) | #furnitureflip 810K posts |
| Incumbents | Shovelware — Revalue has **19 ratings** | PriceCharting owns games (free app) |
| Identification | Multi-signal inference — Lens structurally cannot | Tools: OCR a nameplate (no moat) |
| Market | US secondhand apparel → $78.8B by 2030, 4x retail growth | — |

**The wedge is the TAG, not the garment.** Every competitor answers "what is this
worth." None answers "what YEAR is this, and does that change the price." A 1993
single-stitch tee and a 2015 reprint look identical and differ 10–20x in value.

Pipeline: photo of inner tag → OCR the RN/WPL number → resolve against the
**FTC RN Query database** (free, public, covers US goods post-1959, gives
manufacturer + a hard "not before" date) → layer construction signals (single
stitch, union label, metal zipper, Made in USA) → then fetch comps.

That database is free, public, and structurally unavailable to an
image-similarity model. It is the only real moat on the table.

**The dissent (from the unit-economics critic, and it is serious):** clothing is
chosen *because* items are unique and unbranded — the same property that drives
comp-cache hit rate toward zero, keeping data cost at full retail forever.
Hard-identifier verticals (games, TCG, LEGO, cards) cache beautifully.

**Why I overrode it:** that is a *cost* problem, solved by metered pricing (§3)
and archetype-level caching. The alternative has a *demand* problem —
PriceCharting ships a **free** barcode-scanning app with full sales history in
exactly those verticals. Competing with free, run by the data owner, is not
solvable at any price. Cost problems are.

**Kill signal:** measure real cache-hit rate in beta week 1. Cache on
`brand + garment_type + era + size`, not on unique item. **Below 50%, the
dissent was right** — re-price to pure metered or reconsider the vertical.

---

## 2. Product changes

Your six verdicts survive, with two changes.

**The % score stays.** It is the product, the demo, and the screenshot-back
moment. Keep it.

**The verdict WORD goes.** Replace binary BUY/PASS with a numeric margin
estimate + confidence band + comp count. A verdict word is what manufactures the
legal reliance claim. The number does the same job in video and carries none of
the exposure.

**Ban the word "appraisal" entirely.** USPAP defines an appraisal as a *human*
opinion of value — an automated tool definitionally cannot produce one. Ship
"estimated resale range." Free linguistic escape hatch; take it.

**"Over/under retail" needs rethinking for this vertical.** A 1993 tee has no
current retail price. Replace with **over/under market** — which you already
have from the comps, and which needs no second dataset. This resolves the
retail/MSRP open item by removing the need for it.

**Architectural rule, non-negotiable: the LLM never produces a price.**
- Call 1 (vision) → identification fields only, forced tool-use JSON
- Deterministic code → lot regex-filter, IQR outlier trim, condition bucketing,
  fee math, median/percentiles
- Call 2 (text) → narrates arithmetic it did not compute

Kills hallucinated prices, makes output auditable, and showing the comps is both
the UX differentiator and the liability shield.

**Hard floor: n<5 comps → "insufficient data."** Never guess. Also flag
Best-Offer-Accepted rows as upper bounds — eBay discloses only asking price on
those, which biases medians *high*, i.e. systematically toward telling people to
buy. Your errors are not symmetric.

---

## 3. Pricing — metered, and higher than planned

| Tier | Price | Scans/mo | Notes |
|---|---|---|---|
| Starter | **$19** | 200 | Entry, sits at top of observed band |
| Pro | **$39** | 500 | The target tier. Saved searches, alerts, CSV |
| Business | **$79** | 1,500 | Bulk, API, multi-user |
| Overage | **$0.12/scan** | — | Market-clearing rate Underpriced already validated |
| Credit packs | $0.99–$90 | never expire | Churn escape valve — cancellers downgrade instead of leaving |

Set tier scan counts so COGS ≤20% of tier revenue at 100% quota on worst-case
uncached cost. **Enforce quota server-side before the vision call**, not in the
client.

**Annual prepay from day one at ~20% off.** Even accepting ~72% year-1 annual
churn, you collect cash on day 0 — roughly 2.5–3x realized monthly LTV. Largest
free lever available.

**Trial: $1 for 7 days. Not 3.**
- 3-day trials convert 25.5%; 5–9 day convert ~45%. Nearly all the gain arrives
  between day 4 and day 9.
- **Force the paid-plan choice at signup** (the ZIK Analytics pattern) so there
  is no second decision to lose at trial end.
- **Hard-cap trial scans at 10–15, server-side.** The $1 nets $0.671 after
  Stripe's 32.9% take on a $1 charge; 20 uncapped scans eat half of that.

**Two funnels, not one:**
- **Creator/paid traffic → hard paywall.** Show the identified item and comp
  count, blur the price range and margin, then paywall. Hard paywalls convert
  10.7% vs 2.1% for freemium at Day 35, with 8x revenue per install and
  *identical* 1-year retention.
- **Organic/SEO traffic → action-unlocked free tier.** 8 scans, no card: 1 on
  signup, +2 for recording a purchase price, +5 for publishing a listing. Each
  unlock is an activation event *and* a data-lock-in event.

---

## 4. Payments — do not run raw Stripe

Stripe's prohibited-business list names **both halves of this plan verbatim**:
"reduced price trials with unclear or hidden pricing" and "get rich quick
schemes… sites that promise fast and easy money." Stripe reviews landing pages
and ad creative, not just checkout.

**Run a merchant of record (Paddle or Lemon Squeezy) as primary, or stand one up
as a live day-one backup.** Costs ~2 points of margin (~$0.30/user/mo at $39)
and shifts negative-option and chargeback exposure off you. Cheapest insurance
in the plan.

**Dispute rate is the #1 operating metric.** Subscription verticals run
0.90–2.0%; Stripe's practical tolerance is 0.5–0.75%; Visa's VAMP merchant
threshold dropped 2.20% → 1.50% on 1 Apr 2026. Merchants win only 8.1% of
representments — prevention is the only strategy.

Pre-launch controls, all cheap:
1. Billing descriptor matching brand name (~25% fewer disputes)
2. Express-consent checkbox separate from T&Cs, price + renewal date in visual
   proximity to the pay button — build to **California AB 2863**, which also
   satisfies ROSCA and most state ARLs
3. Your own day-3 and day-5 reminder emails (Stripe's fires at signup on a
   7-day trial and is useless)
4. Genuine one-click cancel, no retention interstitial
5. Instant no-argument refunds, budget 3% of revenue
6. Lower Radar threshold below 75, per-IP signup limits, email verification —
   a $1 price point is the textbook card-testing profile, and Mastercard now
   charges $0.50 per excessive auth retry

---

## 5. Data — the part that decides everything

**There is no compliant self-serve route to eBay sold comps.** Marketplace
Insights is closed to new users; `findCompletedItems` was decommissioned 4 Feb
2025; Browse returns active listings only; robots.txt disallows `/sch/`; the
User Agreement effective 20 Feb 2026 explicitly names "LLM-driven bots."

**Do not sign the eBay developer agreement.** See §0.

**What to actually do:**

1. **Week 1, before any code: send the licensing email.** Request written
   commercial redistribution permission from PriceCharting. Their ToS restricts
   data to internal business purposes — the $49/mo tier is not the deal, the
   *written permission* is. Free to ask, 1–4 weeks for an answer. Budget
   $500–2,000/mo for a real licensed alternative if they decline. A licensed
   vendor at $500/mo beats a free one who indemnifies himself against you.
2. **Two live comp vendors behind one interface from commit #1.** SoldComps
   Growth ($29/mo, bills per *search* not per result) + an Apify actor as hot
   spare. Vendor swap must be a config change.
   - Note what you're buying: SoldComps' own terms admit live scraping, disclaim
     all warranties, cap liability at **$79**, and contain a *reverse* indemnity
     making you pay if eBay comes. No corporate identity disclosed. Price that in.
3. **Synthetic monitor**: 20 known-answer queries hourly against both vendors,
   page on >15% divergence or n-collapse. A parser that fails loudly is an
   outage; one that fails quietly is a liability engine.
4. **Archive derived data only.** Persist
   `{item_key, date_bucket, median, p25, p75, n, source_count}`. Raw rows on a
   7–30 day TTL. **Never store listing photos or seller descriptions** — that
   adds a copyright claim on top of a contract claim. The derived archive is
   your computation, compounds forever, and survives losing the vendor.
5. **Cut the cross-marketplace comp feature at MVP.** Ship the *fee* calculator
   instead — fee math is public, free, and pure code (eBay ~13.25–13.6% + $0.30/
   $0.40, Poshmark 20%, Mercari 10%, Depop 0% + 3.3% + $0.45, Grailed 9% +
   2.9% + $0.30). Captures ~80% of the insight with zero additional legal
   counterparties. Scraping Poshmark/Mercari/Depop for comps multiplies your
   contract exposure by four — Poshmark has no API at all.
6. **LLC before launch.** The operating entity must never hold marketplace
   seller accounts and never authenticate to any marketplace. If you personally
   resell, that is a separate identity with no network or infrastructure
   connection. Terms bind account holders — hiQ won on CFAA and *lost* on breach
   of contract.

---

## 6. Distribution — the honest math

**Your organic-only plan is short by 3–5x.** Run it hostilely:

500 subscribers → 1,250 trial starts (at 40% conversion) → 25,000 landing visits
(at 5%) → **2,500,000 views** (at 1% click-through) in 90 days. Your capacity at
5 posts/day across 4 accounts for 90 days is 1,800 posts, requiring **~1,390
median views per post**. New faceless accounts posting templated content sit in
the low hundreds.

**Two consequences:**

**A. Price at $39 so paid becomes reachable.** At $15, break-even needs a 0.22%
impression-to-trial rate at TikTok's $13.26 CPM. At $39 it needs 0.07–0.09%,
which is achievable. Then use creators for **Spark Ad authorization** (~$3.54
effective CPM on authorized handles vs $4.73 average) and run your pipeline as
the *variant factory* behind those handles — creative testing, not an organic
reach lottery.

**B. Your templated pipeline is sitting on a demotion trigger.** TikTok's For You
Feed Eligibility Standards make "reused or unoriginal content posted without
creative edits" and "low-quality or minimally edited content" FYF-ineligible —
and escalate to making the **account** ineligible and harder to find. Device, IP,
install and behavioral clustering makes the risk *correlated*: one enforcement
event takes the portfolio, not one account.

Mitigations: genuine per-render differentiation (different item, B-roll, hook,
verdict); buy **raw unedited** sourcing B-roll on Upwork at $50–100 (10% take vs
Fiverr's 20%) so each render has unique footage; separate devices/networks per
account cluster; treat 5/day as a ceiling not a target; publish the same renders
to YouTube Shorts and Reels at zero marginal cost; work Reddit manually
(r/Flipping 501k, r/ThriftStoreHauls 4.1M) as a channel the pipeline can't serve.

**Remove SEO from the 90-day plan.** A new domain does not rank on commercial
queries in 90 days, Underpriced already ranks for your exact targets at $3/mo,
and "what is X worth" is the query class Google Lens is absorbing. Keep it as a
6–12 month asset, pointed at what Lens *cannot* answer: what it actually **sold**
for and what you **net after fees** per marketplace.

**Qualify in the creative.** Thrift content is mass entertainment; the product
only has value for people who source. CTA must be sourcing-specific ("bring this
to the thrift store Saturday"), never curiosity-specific ("find out what your
stuff is worth"). Instrument a first-session activation event and report **CAC
per activated user**, not per trial start.

**Ban dollar-denominated earnings claims in every creator brief.** No "$400
profit," no "passive income," no before/after screenshots. Lead with the
*decision*, not the *outcome*. This is simultaneously the Stripe-termination
risk and the FTC risk — Operation AI Comply produced $20M+ judgments against
Click Profit for AI-powered reselling income claims, and action against Workado
for claiming 98% accuracy against 53% actual. Require in-video disclosure
(on-screen AND spoken); caption-only #ad is insufficient for video, and the
advertiser is liable for endorsers it hires.

---

## 7. Unit economics

**Stack:** Next.js on Vercel Pro ($20) + Supabase Pro ($25, Postgres/Auth/RLS/
pgvector) + **Cloudflare R2** for images (free egress vs Supabase's $0.09/GB) +
**Claude Haiku 4.5** (2.5x cheaper than frontier, standard-tier image tokens).
Fixed: **$45/mo**.

Downsample client-side to 1024px longest edge before upload — highest-leverage
cost lever available.

**Marginal cost per scan (SoldComps stack):** ~$0.0135
- Vision, Haiku 4.5 two-call: $0.0078 ($7.75 per 1,000 scans)
- Comps at ~1.8 queries/scan: $0.0052
- Storage: ~$0.0005

On SerpApi instead: ~$0.026/scan. **Breakeven at $39/mo: ~2,780 scans (SoldComps)
or ~1,440 (SerpApi). 80% gross margin holds to ~556 scans/mo.** Metered tiers keep
margin invariant to usage.

**LTV reality — plan for a 4-month annuity, not an annuity:**
AI apps earn 41% more per payer but churn 30–36% faster; 12-month monthly-plan
payer retention is 9.2%. At ~4 billed months and $39: **~$156 gross year-1 per
converted payer**. Allowable CAC at 3:1: **$12–30 per trial start**.

To hold 1,000 subscribers you must replace ~90% annually. Design **resurrection**
(win-back + credit packs) as a first-class flow, not an afterthought.

**Retention is gated on the right axes.** Meter *scans* to monetize acquisition;
meter **saved inventory and alerts** to monetize retention — that is revealed
preference from two profitable incumbents (Market Movers gates 25/250/unlimited
items and 5/20/unlimited alerts; CollX gates collection size). Build order:
inventory tracking with cost basis and realized P&L **first** (a user with 400
items and six months of margin history cannot leave), then saved searches with
price alerts, then a weekly digest. Daily digests last — they train unsubscribes.

---

## 8. Build sequence (6–10 weeks, realistic)

**Week 0 — before any code**
- Send the PriceCharting licensing email. Go/no-go gate, not a parallel task.
- **Build a 200–500 photo labeled eval set with known sold prices.** Unglamorous
  manual work, the highest-value pre-build task, and the one everybody skips. No
  competitor publishes an accuracy number, which suggests none of them has done
  this. Being the only tool with a substantiated figure is your premium
  justification *and* your ad hook. If you publish it, it must be substantiated.
- Form the LLC.

**Weeks 1–2 — shell**
Auth, R2 presigned upload, single Haiku vision call, results page. Demo-able.

**Weeks 3–5 — the comp pipeline**
Vendor abstraction + two providers, cache layer, lot filtering, IQR trim,
condition bucketing, fee math, RN-number lookup chain. **This is where the time
actually goes and nobody budgets it.**

**Week 6 — money**
MoR/Stripe, Trial Offer API on a pinned version, quota enforcement server-side,
customer portal, one-click cancel, AB 2863-compliant checkout, descriptor under
10 chars.

**Week 7 — abuse + observability**
Radar rules, IP rate limits, email verification, scan caps, cost-per-scan
dashboard, nightly accuracy canary against the eval set.

**Weeks 8–10 — accuracy iteration on real thrift photos**
Non-negotiable and always underestimated. Shipping at week 4 yields a comp engine
that generates refund requests.

**Attribution before the first dollar of creator spend.** Unique short link +
promo code per source, UTMs persisted into the signup row. Rewardful (~$49/mo,
Stripe-native) or Tolt (~$29/mo).

---

## 9. Moats — the only three that compound

Everything else is copyable in a month.

1. **The derived archive.** Every appraisal stored permanently as your own
   computation. This is the WorthPoint play and why WorthPoint blocks automated
   access to its archive.
2. **Photo-to-SKU accuracy in one vertical**, trained on your own labeled
   submissions. Store image embeddings + confirmed identity in pgvector from day
   one. Mercari's own engineering writeup shows the unlock was fine-tuning on
   proprietary marketplace data, not the base model.
3. **The outcome loop.** Prompt the user 14 days later: what did it actually sell
   for, and where. That is ground truth no data vendor and no incumbent has.

---

## 10. Kill triggers — pre-committed

Stop and re-plan if any of these fire:

| Metric | Threshold | When |
|---|---|---|
| Trial → paid | **<25%** | after 500 trial starts |
| CAC per trial start | **>$6** at $19 / **>$15** at $39 | rolling, per creator + per account |
| Comp cache hit rate | **<50%** | beta week 1 — the dissent in §1 was right |
| Median scans, paying user | **>400/mo** on any flat plan | monthly |
| Dispute rate | **>0.5%** | weekly — Stripe terminates before Visa does |
| PriceCharting licensing | declined, no alternative found | week 4 |

Kill individual creators above the CAC threshold immediately. Do not average
across them.

---

## 11. This week

1. Email PriceCharting for written commercial redistribution permission.
2. Start the 200–500 photo labeled eval set. Nothing downstream is real without it.
3. Form the LLC; keep it structurally separate from any personal seller account.
4. Decide the name. Vertical-specific is fine now. Check .com + run a USPTO search.
5. Book 2–4 hours of licensed counsel for: the trial/checkout flow, the results-
   screen disclaimer, and the entity/seller-account separation. ~$500–1,500.
   This is the one place an hour of counsel materially changes exposure.

---

## Appendix — what I overrode, and why

Recording this so it can be revisited if reality disagrees.

- **Vertical:** two agents said hard-identifier categories for cache economics.
  I chose clothing on demand grounds (§1). Kill signal set at <50% cache hit.
- **Price:** the build and funnel agents said $14.99–19. I took the distribution
  critic's $39 because it is the only figure that makes paid acquisition
  possible, and organic alone is short 3–5x.
- **Trial length:** your reference product uses 3 days. Research says 7. Took 7.
- **BUY/PASS:** your spec wanted it; I kept the number and dropped the word.
- **Over/under retail:** cut for this vertical — vintage has no current retail.
  This closes the retail/MSRP data gap by removing the requirement.
