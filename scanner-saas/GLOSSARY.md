# Things You Need To Know

Owner: Mory · 2026-07-31
Companion to GAME-PLAN.md and MONTH-1-CALENDAR.md

Not a dictionary. These are the concepts that will actually change a decision
you make in the next 90 days, with the specific reason each one matters to
*this* business. The ones marked **⚠** are where founders in this category
most often lose the business.

---

## 1. Subscription economics

**MRR / ARR** — Monthly (or annual) recurring revenue. Your scoreboard. 500
subscribers at $39 = $19,500 MRR. Note MRR counts *active* subs, so churn shows
up here before it shows up in your bank account.

**ARPU** — Average revenue per user. Total revenue ÷ total users. Rises when you
raise price or upsell tiers; falls when you add a cheap plan.

**Churn** — The % of subscribers who cancel in a period. Monthly churn of 25%
means a quarter of your base leaves every month.

**⚠ Cohort** — A group of users who signed up in the same period, tracked over
time. This is the single most important analytical concept here. Blended
"we have 500 users" hides everything; a cohort tells you *month-1 users are at
40% by month 3*. **Without cohorts you will not see churn until it has already
killed you** — new signups mask departures for months.

**Retention curve** — What % of a cohort is still paying at month 1, 3, 6, 12.
For AI apps this is brutal: ~9.2% of monthly subscribers remain at 12 months.

**⚠ LTV (lifetime value)** — Total gross revenue one converted customer produces
before churning. At $39/mo and ~4 billed months, ≈$156. **Not** $39 × 12. The
most common founder error is modeling LTV as if subscribers stay a year.

**CAC (customer acquisition cost)** — What you spend to get one paying customer.
Includes creator fees, ad spend, and tooling — and should include your time if
you're honest.

**⚠ LTV:CAC ratio** — The number that decides whether a business exists. 3:1 is
the standard target. At $156 LTV your CAC ceiling is ~$52 per *converted
customer*, which at a 40% trial conversion is ~$21 per *trial start*. Confusing
those two units is how people convince themselves the math works.

**Payback period** — Months until a customer repays their CAC. Under 3 months is
healthy for consumer. If payback exceeds average lifetime, you are paying to
lose money.

**Activation** — The moment a user does the thing that predicts retention. Here:
scanning an item they *don't already own* while actually sourcing. Signups are
vanity; activations are the real funnel. **Measure CAC per activated user**, not
per signup.

**Resurrection / win-back** — Re-converting a churned user. Given a 4-month
lifetime and seasonal sourcing behavior, this is a first-class flow, not an
afterthought. Credit packs are the mechanism — a canceller downgrades instead of
disappearing.

---

## 2. Funnel and pricing

**Hard paywall** — Users must pay before using the product. Converts 10.7% at
day 35 vs 2.1% for freemium, with 8x revenue per install and *identical*
one-year retention. Use for creator traffic.

**Freemium / free tier** — Free forever with limits. Converts far worse, but
necessary for organic traffic that won't hand over a card cold.

**Action-unlocked free tier** — The smartest mechanic in this category. Free
scans earned by *doing things*: 1 on signup, +2 for recording a purchase price,
+5 for publishing a listing. Every unlock is simultaneously an activation event
and data lock-in.

**Opt-in vs opt-out trial** — Opt-in = no card required (converts 4–15%).
Opt-out = card required (converts 25–60%). Your $1 trial is a stronger version
of opt-out: it validates the card *and* creates a small sunk cost.

**⚠ Trial-to-paid** — % of trials that become paying. Your entire model is
sensitive to this and **no published benchmark exists for $1 paid trials
anywhere**. Plan 35–45%, but treat it as the largest unvalidated number in the
business and measure it in the first 500 trials.

**Trial length effect** — 3-day trials convert ~25.5%; 5–9 day convert ~45%.
Almost all the gain arrives between day 4 and day 5. Use 7 days. Also: 84% of
short-trial cancellations happen in the first 48 hours, which means your
conversion rate is really a measure of whether the *first scan* impressed them.

**Metered vs flat pricing** — Flat = one price, unlimited use. Metered = priced
per unit consumed. **⚠ Flat pricing on a usage-proportional product inverts your
margin curve**: heavy users cost the most and churn the least, light users are
pure margin and leave immediately. You subsidize your only loyal cohort. This is
why every operator in this space meters.

**Overage** — What you charge past the included quota. $0.12/scan is the
market-validated rate here.

**Quota enforcement** — Checking remaining scans **server-side, before** the
expensive API call. Client-side quota is not quota; it's a suggestion.

**Dunning** — Automated retry + email sequence when a card fails. Failed
payments cause ~14–31% of all cancellations. On web you own dunning, so this is
free recovered revenue that most solo founders never build.

**Involuntary churn** — Cancellations from failed payments rather than user
intent. Fixable with dunning; invisible if you don't separate it from voluntary
churn.

---

## 3. Payments — where this business most likely dies

**⚠ Chargeback (dispute)** — A customer asks their *bank* to reverse a charge
instead of asking you for a refund. You pay a $15 fee whether you win or lose,
plus $15 more to contest it. Merchants win only ~8.1% of disputes. **Prevention
is the only strategy.**

**Chargeback rate** — Disputes ÷ transactions. Subscription businesses run
0.90–2.0%. **Your processor's tolerance is 0.5–0.75%.** Cross it and you get
reserves, then termination. **This kills more subscription startups than churn
does**, and it kills them suddenly.

**Friendly fraud** — A real customer disputing a real charge, usually "I forgot
I subscribed." 70–79% of subscription disputes. The fix is a recognizable
billing descriptor and honest reminder emails, not fraud tooling.

**Representment** — Contesting a chargeback with evidence. 8.1% net win rate.
Do not build a strategy around it.

**Billing descriptor** — The text on the card statement. Matching it to your
brand name cuts "I don't recognize this" disputes by ~25%. Keep it under 10
characters — processors append trial-notice text and truncate the rest.

**Card testing** — Fraudsters validating stolen cards with small charges. **A $1
price point is the textbook attack profile.** Networks now charge up to $0.50
per excessive authorization retry, so an attack bills you directly. Mitigate
with email verification before checkout and per-IP signup limits.

**⚠ Merchant of record (MoR)** — A company (Paddle, Lemon Squeezy) that is
legally the seller. They handle tax, compliance, and disputes; you're their
supplier. Costs ~2 points more than raw Stripe. **Worth it here** — your primary
processor's prohibited-business list names both a "$1 reduced-price trial" and
"promises of fast and easy money" (i.e. your creator content), and they review
landing pages, not just checkout code.

**Negative option** — Any model where silence = consent to be billed. Your trial
is one. Heavily regulated; see §6.

---

## 4. The data layer

**Comp (comparable)** — A completed sale of a similar item. The atom of this
entire product.

**⚠ Sold vs active listing** — Active = what someone *asks*. Sold = what someone
*paid*. Only sold data is real. Several competitors quietly use active listings
discounted by a fixed %, which is guessing with extra steps. This distinction is
your quality claim.

**Best Offer Accepted** — An eBay sale where only the *asking* price is
disclosed, not what was actually paid. **These bias your medians high, which
biases your product toward telling people to BUY.** Your errors are not
symmetric. Flag them as upper bounds.

**Median vs mean** — Always median. One $900 outlier destroys a mean.

**p25 / p75 (percentiles)** — 25% of comps sold below p25, 75% below p75. The
gap between them is the real answer to "how confident is this?" Show it.

**IQR (interquartile range)** — p75 − p25. The standard outlier filter: drop
anything more than 1.5× IQR outside those bounds.

**n** — How many comps you found. **n < 5 means you don't know.** Say so.
Refusing to answer is your strongest credibility differentiator in a category
where every free tool states a confident number with nothing behind it.

**Variant collapse** — When one query blends colorways, years, sizes and
conditions that differ 3–5x in price. The median of that set is meaningless.
The main reason cheap scanners return garbage.

**Lot poisoning** — "Lot of 12 vintage tees" sitting in the same result set as
one tee. Regex it out.

**Sell-through rate** — % of listings that actually sold. Tells you *liquidity* —
how fast it moves — which is half of whether a flip is good. High price + low
sell-through = your money is trapped in a closet.

**⚠ Cache hit rate** — % of lookups answered from your own stored data instead
of a paid API call. **This single number decides your gross margin.** Cache on
`brand + garment_type + era + size`, never on unique item. Below 50% and your
data cost stays at full retail forever.

**TTL (time to live)** — How long cached data stays valid before refetching.
7–30 days here. Also a legal control: short TTL on raw rows, permanent storage
of *derived* aggregates only.

**Derived data** — Your computed median/p25/p75/n rather than someone's raw
listing rows. **Legally yours** — it's your computation, not their content. This
distinction is what makes an archive an asset instead of a liability.

---

## 5. AI product mechanics

**⚠ Forced tool use / structured output** — Making the model return strict JSON
matching a schema instead of prose. Non-negotiable for production. Free-text
parsing breaks silently and at 3am.

**⚠ The architectural rule: the model never produces a price.** Vision call
identifies. *Code* computes median, fees, margin, score. A second text call
narrates arithmetic it didn't do. This kills hallucinated prices, makes every
output auditable, and lets you show your work — which is simultaneously your UX
differentiator and your liability shield.

**Hallucination** — The model confidently inventing a plausible model number or
price. In this product it converts directly into someone losing real money at a
thrift store.

**Confidence gate** — Checking the model's self-reported confidence *before*
spending money on the comp lookup. Low confidence → ask for a better photo →
save the API call. Cost control and quality control in one.

**⚠ Eval set** — A labeled set of real inputs with known correct answers, used
to measure accuracy. **The most valuable and most-skipped asset in this
category. No competitor publishes an accuracy number**, which strongly suggests
none of them has one. Being the only tool with a substantiated figure is your
premium justification and your ad hook — but if you publish it, it must be true.
Regulators have acted on a company claiming 98% accuracy against 53% actual.

**Canary** — Re-running your eval set nightly to detect *drift*. When a scraper
silently starts returning wrong data, HTTP checks stay green while your product
lies to users. A parser that fails loudly is an outage; one that fails quietly
is a liability engine.

**Embedding / vector search / pgvector** — Turning an image into numbers so you
can find similar ones. Store image embeddings + confirmed identity from day one.
This accumulates into a proprietary matching corpus — one of only three moats
available to you.

**Token / visual token** — The billing unit. Images are billed by dimension:
downsampling to 1024px longest edge before upload is the single highest-leverage
cost lever you have.

---

## 6. Legal — the ones that bite

**⚠ USPAP / "appraisal"** — An appraisal is formally defined as a *human*
opinion of value. An automated tool definitionally cannot produce one. **Ban the
word.** Ship "estimated resale range." Free legal escape hatch — take it.
(Personal-property appraisal has no state licensing regime, so this is a
marketing-language problem, not a licensing one.)

**⚠ Reliance** — The legal concept that someone acted because you told them to.
A binary "BUY" *manufactures* reliance. A number plus a confidence band plus a
comp count does the same marketing job and manufactures far less. This is why
the verdict word goes and the % score stays.

**ROSCA / auto-renewal laws** — Federal and state rules on subscriptions:
disclose material terms before taking payment, get express consent, provide
simple cancellation. The federal "click-to-cancel" rule was vacated in July 2025
but state laws (California's is the strictest) and card-network rules bind you
regardless. **Build to the strictest state spec** — it satisfies everything else
and directly suppresses disputes.

**⚠ Terms of Service vs CFAA** — Scraping public pages is generally defensible
under computer-crime law. **Breach of contract is a separate and much easier
claim** — and terms bind *account holders*. The famous scraping case that won on
computer-crime grounds later *lost* on breach of contract. Practical rule: your
company entity must never hold marketplace seller accounts or authenticate to
any marketplace. If you personally resell, that's a different identity with no
infrastructure connection.

**Trespass to chattels** — An old doctrine about interfering with someone's
property. The one marketplace with a *won* anti-scraping injunction used it —
at ~1.5% of their traffic. **Scale is not a defense.**

**Nominative fair use** — You may name a competitor's brand to describe what you
work with. Plain text "works with eBay, Poshmark, Mercari" is fine. Their logos,
brand colors, "Official," or their name in your domain are not.

**Endorsement rules** — **You are liable for creators you pay**, including their
failure to disclose. Video requires disclosure that is on-screen *and* spoken;
a caption "#ad" is insufficient. You're expected to actively monitor them.

**⚠ Earnings claims** — "I made $400 flipping this" is the highest-converting
hook in this niche and the single most dangerous sentence in your business. It
triggers both processor termination and regulatory exposure — there are $20M+
judgments against AI-reselling income claims. **Ban dollar figures in every
creator brief.** Lead with the decision, not the outcome.

---

## 7. Distribution

**CPM / CPC / CPA** — Cost per 1,000 impressions / per click / per acquisition.
Benchmark CPA on TikTok is ~$32.74. **At $15/mo your allowable CAC is $4–6 —
paid is 6–9x underwater and can never be turned on. At $39 it becomes
reachable.** This is why the pricing decision *is* the distribution decision.

**⚠ FYF eligibility (For You Feed)** — Platform rules making content ineligible
for algorithmic distribution. "Reused or unoriginal content posted without
creative edits" and "minimally edited content" are explicitly named, **and it
escalates to the account level**. A single template rendering near-identical
output across accounts is the exact fact pattern.

**Correlated account risk** — Platforms link accounts by device, network, install
history, and behavior. Your accounts are not independent bets: **one enforcement
event takes the portfolio.** Separate devices and networks, genuinely vary each
render, publish the same files to Shorts and Reels so one platform isn't the
whole business.

**Spark Ads / whitelisting** — Paying to amplify a creator's *own* post from
*their* handle. Cheaper effective CPM than brand-account ads and reads as
organic. The correct use of your pipeline: a variant factory feeding paid
amplification, not an organic reach lottery.

**UTM parameters** — Tags on a URL identifying traffic source. **Persist them
into the signup row**, not just analytics, or you'll never know which creator
produced paying customers rather than views.

**Attribution window** — How long after a click a conversion still counts. Short
windows undercount; know yours before judging a creator.

**View-to-click** — % of viewers who tap the link. ~1% is optimistic. The number
that turns views into a business, and the one most founders never measure.

---

## 8. Resale domain vocabulary

**RN / WPL number** — A registered identification number on US garment tags.
Free public lookup gives manufacturer and a hard "not before" date for anything
US-made after 1959. **This is your moat** — structurally unavailable to an
image-similarity model like Lens.

**Single stitch** — One row of stitching on hems/sleeves, largely pre-mid-1990s.
A primary dating signal.

**Union label** — An American garment-workers union tag; reliable indicator of
US production before the late 1970s.

**Deadstock / NWT** — Never-worn vintage / New With Tags. Commands large premiums,
which is why condition bucketing matters in your statistics layer.

**BOLO** — "Be On the Look Out." Community shorthand for items worth grabbing.
An entire content genre, and a natural product feature.

**Sourcing** — The act of hunting inventory. Your users evaluate 300–500 items
per hour and buy 3–8 per trip. **Your product's job is to make the PASS decision
faster, not the buy decision.** That reframe should drive your UX: speed over
depth, and the content should feature mostly passes — they're funnier anyway.

---

## The five that matter most

If you remember nothing else:

1. **Cohorts, not totals.** New signups hide churn for months.
2. **Flat pricing on usage-proportional value inverts your margin curve.**
3. **Chargeback rate, not churn, is what gets you shut off — and it's sudden.**
4. **The model must never produce a price.** Code computes; the model identifies.
5. **Price determines whether you can buy traffic at all.** $39 isn't greed,
   it's the difference between having a distribution channel and not having one.
