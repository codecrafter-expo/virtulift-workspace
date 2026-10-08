# Week 1 Kit — ready to use

Owner: Mory · 2026-07-31

Everything here is meant to be used as-is or lightly edited. Fill the
`[BRACKETS]` and send.

---

## 1. The licensing email — send Monday Aug 3 (or now)

This is the highest-leverage 10 minutes of the month. It takes 1–4 weeks to get
an answer, so it must go out before anything else. Send **both** versions to
**both** targets in parallel — do not serialize.

**Why it's written this way:** licensors reject vague requests and requests that
sound like reselling their data. This one states the use case precisely, makes
clear you surface *derived* values rather than redistributing their database,
offers attribution and link-backs, and asks a single yes/no question. Easy to
approve, easy to price.

### Version A — PriceCharting

> **Subject:** Commercial licensing enquiry — displaying derived price data in a
> consumer app
>
> Hi,
>
> I'm building a web app that helps secondhand resellers evaluate items while
> they're sourcing — you photograph an item, it identifies it and shows an
> estimated resale range so you can decide whether to buy.
>
> I'd like to license your price data for this, and I want to be upfront about
> exactly how it would be used, since I understand the standard subscription is
> limited to internal business purposes.
>
> **What I would display to end users:**
> - A derived estimate (median and a range) for an identified item
> - Attribution to PriceCharting as the data source on every result
> - A link back to the relevant PriceCharting page
>
> **What I would not do:**
> - Redistribute raw records, offer bulk export, or expose an API over your data
> - Allow users to browse or search your catalog directly
> - Reproduce your images or page content
>
> Volume would be modest at launch — low thousands of lookups per month — and I'd
> cache aggressively to keep request volume down.
>
> Is there a commercial tier or written permission that would cover this? I'm
> happy to work within whatever constraints you need on attribution, display
> format, rate limits, or volume caps, and to sign a written agreement.
>
> If this isn't something you license, I'd appreciate knowing that too so I can
> plan accordingly.
>
> Thanks for your time,
> [NAME]
> [COMPANY LLC] · [EMAIL] · [DOMAIN]

### Version B — generic second licensor

Same email, with the second paragraph swapped to:

> I'd like to license your sold-price data for this. I want to be upfront about
> how it would be used, and to work within whatever display and volume
> constraints you need.

**Targets to try, in order:** PriceCharting (catalog spine) → any category-specific
price-guide provider in vintage apparel → a commercial marketplace-data vendor
with an identifiable corporate entity and a real contract.

**⚠ Do not email eBay's developer program asking for API access.** Their license
bars using their content to model or suggest prices and bars feeding it to
third-party AI. Not having that agreement is safer than having it — signing it
converts arms-length exposure into breach of a contract you personally executed.

---

## 2. Eval set — schema and protocol

The eval set is the asset. Build it before the product.

### Directory structure

```
eval-set/
  items/
    0001/
      full.jpg          ← whole garment
      tag.jpg           ← inner tag, close, in focus
      tag2.jpg          ← optional second tag / care label
    0002/
      ...
  labels.csv
```

### labels.csv columns

| Column | What goes in it |
|---|---|
| `item_id` | 0001, 0002, … matches the folder |
| `brand` | as printed on the tag; `UNKNOWN` if illegible |
| `garment_type` | tee / fleece / jacket / denim / knit / … |
| `size` | as tagged |
| `rn_number` | the RN/WPL digits, or blank |
| `true_era` | your best determination, e.g. `1990s`, `2010s`, `UNDATABLE` |
| `era_evidence` | `rn` / `single-stitch` / `union-label` / `made-in` / `none` |
| `sold_median` | actual median from manual comp research |
| `sold_n` | how many real comps you found |
| `sold_source` | ebay / poshmark / depop / grailed |
| `identifiable` | `yes` / `partial` / `no` — could YOU identify it from photos alone |
| `difficulty` | `easy` / `medium` / `hard` — be honest |
| `notes` | anything odd |

### Protocol

1. **Photograph before you research.** Otherwise you'll unconsciously only
   photograph items you can already identify, and your eval set will be easier
   than reality. This is the most common way an eval set lies to you.
2. **Include failures deliberately.** Target ~20% `identifiable = no`. Faded
   tags, cut tags, unbranded, damaged. Your product will meet these constantly
   and you need to know how it behaves.
3. **Research comps manually** — sold filters only, never active listings.
4. **Record `sold_n` honestly.** Items where you found fewer than 5 comps are
   exactly the cases where your product must say "insufficient data." They're
   data, not failures.
5. **Target 150–200 items** before running the harness. Fewer than 100 and the
   accuracy number isn't meaningful.

### The three numbers to measure

| Metric | How | Threshold |
|---|---|---|
| **ID hit rate** | model's brand+type matches your label | **<50% = stop and fix** |
| **Tag OCR rate** | model extracts the RN when one exists | **<60% = the moat is weaker than assumed** |
| **Confidence calibration** | when it says 0.9, is it right ~90%? | miscalibrated = confidence gate won't work |

Also compute **accuracy by difficulty band**. A model that's 80% on easy and 15%
on hard is a very different product than one that's 50% flat — the first one
ships with a confidence gate, the second doesn't ship.

---

## 3. Beta recruiting post — Week 4

**⚠ Read each subreddit's self-promotion rules before posting.** Getting banned
from r/Flipping on day one costs you the audience permanently. Several of these
subs require you to be an established participant. Start commenting *this week*
so you're not a zero-history account asking for something in three weeks.

> **Title:** Built a tool that dates vintage garments from the tag — looking for
> 15 resellers to break it
>
> I've been working on something that reads the tag on a garment, pulls the RN
> number to date it, and shows what comparable items actually sold for, so you
> can make the pass/buy call faster while you're sourcing.
>
> It's not finished and I'd rather find out what's wrong with it from people who
> actually source than from my own testing. Free access, no card, no catch — I
> just want honest feedback, especially about where it gets things wrong.
>
> Mainly useful for US-made vintage right now since the dating relies on RN
> lookup. If you thrift regularly and want to try it, comment or DM.
>
> Happy to share what I've learned about tag dating either way.

**Rules for yourself:** no dollar-earnings claims, no "make money" framing, no
link in the post body unless the sub explicitly allows it. Offer the knowledge
first. If it reads like an ad, it will be removed and you'll have burned the
sub.

---

## 4. Creative brief template — for any creator you pay

Contractually binding. Attach to every engagement.

**Required:**
- Disclosure **on-screen and spoken** within the first 3 seconds ("paid
  partnership with [BRAND]"). Caption-only #ad is insufficient for video and
  leaves you liable, not just them.
- Show the actual product doing the actual thing.
- CTA is **sourcing-specific**: "take this with you Saturday" — not "find out
  what your stuff is worth." Curiosity CTAs bring entertainment viewers who
  cancel on day 0.

**Prohibited — non-negotiable, termination clause:**
- Any dollar earnings figure ("I made $400", "this paid my rent")
- "Passive income", "easy money", "side hustle that prints"
- Before/after profit screenshots
- Any accuracy claim not supplied by us in writing
- Claiming the tool guarantees or appraises value

**Why:** these phrases trigger payment-processor termination and regulatory
exposure simultaneously. There are $20M+ judgments against AI-reselling income
claims. Lead with the **decision**, never the **outcome**.

---

## 5. Metrics sheet — start it Day 1

One tab, one row per week. Filling this in is the discipline that separates
this from a hobby.

| Week | Views | Link clicks | View→click % | Waitlist | Click→signup % | Best hook | Notes |
|---|---|---|---|---|---|---|---|

Add once beta is live: trial starts, trial→paid %, scans/user/week, cache hit %,
cost per scan, dispute count.

**Per-account and per-creator rows, always.** Blended numbers hide the one
channel that's working and the three that aren't.
