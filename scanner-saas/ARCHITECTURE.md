# Architecture — Resale / Flip Appraiser

Status: draft v3 · 2026-07-30
(v1 "one site, two scanners" and v2 "two brands, one engine" are both superseded.
 The calorie product is dropped. One product, all focus.)

Owner: Mory
Companion doc: SCAN-OUTPUT-SPEC.md — the exact scan output contract

---

## 1. The product

One website. Screenshot a deal, get a verdict.

The user pastes or uploads a screenshot of any listing — eBay, Facebook
Marketplace, Poshmark, Mercari, Depop, OfferUp, a thrift-store price tag, a
clearance shelf — and gets back:

1. **Average market price** — what this actually sells for
2. **Resale value** — what they could get for it
3. **Over or under retail** — versus MSRP / current new price
4. **Is it a good investment** — margin, liquidity, demand trend
5. **A % score** — should you buy this, 0–100
6. **How to flip it** — which platform, at what price, for what net profit

The % score is the product. It is what makes the demo video work and what users
screenshot back to their friends. Everything else is justification for the
number.

Full output contract, score formula, and UI card: **SCAN-OUTPUT-SPEC.md**

---

## 2. Business model

Copied deliberately from the reference product:

- **$1 to start**, converting to a monthly subscription
- Acquisition via short-form video — creator-seeded and self-produced
- SEO layer underneath for compounding organic
- Trust layer early (reviews, visible comp counts) because this category
  attracts scam suspicion fast

Price point set in the game plan once the research returns cost-per-scan and
category churn benchmarks. Do not guess it now.

---

## 3. Site map

```
/                     LANDING. Single message, one audience.
                      "Snap it. Price it. Flip it."
                      All creator + paid traffic lands here.
                      This IS the conversion page.

/pricing              One plan. $1 to start.

/blog                 SEO silo — sourcing guides, "what is X worth" pages,
                      platform fee explainers, flipping playbooks.

/app                  Gated shell
  /app/scan             The scanner — paste, upload, or camera
  /app/history          Past scans, filterable, exportable
  /app/watches          Saved searches + sold-price alerts  ← retention hook
  /app/settings         Account, billing, export

/legal/terms
/legal/privacy
/legal/disclaimer     Valuation disclaimer. Non-negotiable. See §7.
```

---

## 4. Data model

```
users            id, email, created_at, stripe_customer_id,
                 plan, trial_ends_at

scans            id, user_id, image_url, result_json, confidence,
                 asking_price, score, created_at, cost_cents
                 -- cost_cents is not optional. Per-scan cost visibility is
                 -- how you catch a margin problem in week 2 instead of month 3.

watches          id, user_id, query, category, last_alert_at
                 -- the return trigger. Without it this is a one-and-done tool.

creators         code, name, channel, rate_paid
attributions     user_id, creator_code, landed_on, converted_at
                 -- know which creative actually paid for itself.
```

---

## 5. The build

**Stack** — confirmed against the research when it lands, but the default:
Next.js on Vercel, Supabase (Postgres + auth + storage), Stripe for the $1
trial, a vision model for identification, and a comp-data layer (the open
question — see §8).

**The hard part is not the AI.** Every competitor has the same vision model.
The hard part is:

1. **Comp data** — sourcing real sold prices, legally and affordably
2. **Retail/MSRP data** — a *separate* dataset, needed for the over/under-retail
   verdict. Newly scoped. If it can't be sourced, that verdict gets cut from the
   product and the marketing.
3. **Matching** — turning "blurry photo of a jacket" into "this exact item" well
   enough to pull the right comps. This is where thin wrappers fail.

**Cost metering from day one.** Every scan logs its inference + lookup cost.
A user doing 50 scans/month on a $12 plan has to stay profitable, and you find
that out by measuring, not modelling.

---

## 6. Build order

**Phase 0 — engine**
Auth, Stripe $1 trial, app shell, upload pipeline, vision-call layer with cost
metering, result-card component, history, legal pages.

**Phase 1 — the scanner**
Data layer, matching, scoring, the result card wired end to end. This phase
lives or dies on §5's three hard parts.

**Phase 2 — funnel**
Landing page, pricing page, onboarding into paywall, first blog cluster.
Instrument: landing → trial → paid, day-7 and day-30 retention, cost per scan.

**Phase 3 — content machine**
Existing render pipeline + accounts. Creator briefs. Attribution live before
the first dollar goes out, not after.

**Phase 4 — scale what works**
Paid ads open on this vertical (unlike the reference product, which is locked
out by its category). That is the real headroom.

---

## 7. The credibility rule

This category attracts scam accusations quickly — the reference product picked
up a high-risk scam thread within 13 days of registering its domain, and the
free AI appraisers all state confident numbers with nothing behind them.

The defence is built into the product, not the marketing:

- **Never print a score you can't back.** Below the confidence floor, show
  NOT ENOUGH DATA and the comps you did find. Spec §3.
- **Show the evidence.** "47 comps · tight spread" next to every number.
- **Estimates, not appraisals.** Language matters legally and reputationally.
  Disclaimer reviewed before launch, not after.

A tool that says "I don't know" when it doesn't know is the single strongest
differentiator available in this space, and it costs nothing to build.

---

## 8. Open — resolved by the research run in flight

- [ ] Sold-comp source: access, cost, legal standing
- [ ] Retail/MSRP source — or cut the over/under-retail verdict
- [ ] Cost per scan → gross margin at the candidate price point
- [ ] Which sub-vertical to lead with (general vs vintage clothing vs tools vs
      surplus) — decided on data availability × creator audience density
- [ ] Price point and trial mechanics, set against category churn benchmarks
- [ ] Creator rates and realistic CAC, vs self-produced content
- [ ] Kill-risks from the adversarial critics, with mitigations
