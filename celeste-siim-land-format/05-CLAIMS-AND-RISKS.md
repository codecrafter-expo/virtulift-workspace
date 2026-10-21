# Claims, gaps and risks

Read before shooting or publishing anything in [03-SHORTS.md](03-SHORTS.md) or
[04-INSTAGRAM.md](04-INSTAGRAM.md).

This method's entire advantage is that the receipts are real. That cuts both ways: borrowing the
*grammar* of evidence while standing on unverified claims is worse than making no claim at all,
because it invites the check.

---

## Safe to use — observed on the live PDP, 21 Oct 2026

Captured in mobile view (iPhone 13, 390×664) as `CelesteQAbot`. Raw:
[`data/celeste-pdp-facts.json`](data/celeste-pdp-facts.json).

| Fact | Where it comes from |
|---|---|
| $49.95, compare-at $119.90 | Price block + 50 variant offers in structured data |
| Buy 1, Get 1 Free | Announcement bar + on-page offer module |
| 30-day money-back guarantee; returns within 30 days | Delivery/returns block |
| XS (0/2) → 4XL (24/26) | Size selector |
| 7/8 and Full length; petite, regular, long, tall | Length selector + description |
| Triple-layer "sandwich" waistband | Product highlights + description |
| Two side pockets, phone-depth | Bullets + highlights |
| No front seam, double-layered gusset | Description |
| Four-way stretch, cool-touch, moisture-wicking | Fit & features |
| "Fits true to size — size up for more compression" | Size selector helper text |
| Fit split: 78% true size / 12% small / 10% large | Reviews module |
| Model is 5'9" wearing size S | Gallery badge |
| 6 colourways (black, brown, grey, navy, red, sage) | Swatches |

All three shorts and all three posts are built on this column only.

---

## Do NOT build a claim on these

### 1. Fabric composition — contradicted three ways

| Source | Claim |
|---|---|
| Live Celeste PDP | **68% nylon / 32% elastane** |
| Supplier listing *(per the Schwartz dossier)* | **92% / 8%** |
| Photographed garment label, review `R31XS6CEE96END` | **77% polyester / 23% spandex** |

The workspace's own research marks this disagreement as **unresolved**. No creative should state a
composition. None of the six pieces here does — Short 1 deliberately argues that opacity is a
*tension* property rather than a fabric-thickness one, which is both true and avoids the landmine.

### 2. "Perfected through over 50 tests"

Marketing copy in the PDP highlights block with no record behind it. Short 3 references the band as
triple-layer (structural, visible, demonstrable) and never cites the test count.

### 3. "1.5× the stretch of regular leggings"

No defined baseline, no method. Unusable as stated. If it is wanted, it needs a measured span against
a named comparison pair.

### 4. The review count — 4.6 from 10,837+

Per the workspace record, the provenance of this figure and the on-page review cards is **unbacked**,
with a standing instruction not to alter or remove them. Treat as display furniture, not as evidence.

**This also touches the fit split.** The 78/12/10 figure is derived from the same review set, and all
three of IG 1, IG 2 and Short 1 lean on it. It is the strongest usable number on the page and it is
internally consistent with the sizing advice — but **confirm it is computed from real review data
before it goes in a paid ad.** If it cannot be stood up, the scripts still work: cut the stat line and
keep the mechanism, which is the part that does the persuading.

### 5. Health, medical or body-change claims — hard stop

"Tummy control" is a garment category, not an outcome. Short 2 and all three captions state the limit
explicitly: *it redistributes and holds; it changes the contour line while worn; it does not change
your body.* Keep that line in. It is simultaneously the compliance guardrail and the trust mechanic —
which is the whole point of the method.

---

## Live-site copy that conflicts

**These were investigated on 21 Oct 2026 against the live store — see
[06-PDP-COPY-CONFLICTS.md](06-PDP-COPY-CONFLICTS.md) for the evidence and the exact change list.
Two of the flags below were wrong as first written and are corrected here.**

**Shipping threshold — corrected.** I first flagged this as the page over-promising free shipping. It
is the reverse. The store runs an **unconditional $0.00 Standard rate** for US orders at the location
this product ships from, so free shipping applies at any cart value. The announcement bar and the
PDP delivery widget (`FREE`, and `$9.99` for express) are **accurate**. What is stale is the
**`$75` threshold, which appears in six separate settings on the product template** and tells a
$49.95 shopper they do not qualify for a benefit they already have.

**"Free exchanges" — corrected.** This string is **not on this PDP.** The actual PDP line is
`Free Complimentary Shipping & Returns`, which says nothing about exchanges, and free returns is
defensible because the refund policy does provide a return label. The free-exchanges problem is
recorded against the **Klaviyo welcome series (E5/E7)** and was not verified in this pass.

**The real returns problem, found during that check.** The refund policy says verbatim *"We cannot
accept returns on sale items or gift cards."* This product sells at **$49.95 against a $59.95
compare-at** — a sale item — while the PDP promises a `Free 30 Day Money Back Guarantee` in three
places. Nearly every product in the store carries a compare-at price, so the published policy
contradicts the on-page guarantee catalogue-wide. The PDP also claims a **"fit guarantee"** that
exists in no policy and has no process behind it.

**The Shipping Policy page is wrong in four of five lines** — it lists Economy $4.99, Standard $7.99,
Express $25 and a $75 free-shipping threshold, none of which match the live rates.

**None of the six creative pieces in this set states a shipping threshold, a returns promise, an
exchange, or a guarantee.** That was deliberate, and it is why none of them needs rewriting now.

**Offer-string drift.** The offer is expressed in at least four places (the discount function, the PDP
pill, the announcement bar and a JS scrubber) and they have drifted before. **None of the six pieces
here hard-codes an offer** beyond the end cards. Verify live before adding one.

---

## Evidence base and its gaps

**YouTube — strong.** All 96 shorts on the channel pulled with view counts via the innertube
continuation API; the top 10 is a real ranking, not an estimate. One full transcript (the 2:00 debunk)
plus direct observation of the tier-list build and the on-screen-receipt technique.

**Transcripts — three, across two archetypes.** #8 (*Do 10 Squats Replace 30 min of Walking*, 2:00)
and #3 (*Don't Believe the Cardio Myth*, 1:45) are independent myth corrections running the same nine
beats. #5 (*Why Kiwis Are a GOATED Fruit*, 2:03) is a **listicle**, and it runs a different shape —
no steelman, no pivot, the de-hype distributed into every item, and a closing CTA. Both maps are in
[02-THE-METHOD.md](02-THE-METHOD.md); Short 3 runs on the listicle one.

The third transcript also **corrected a claim** made from the first two: an outro CTA is
archetype-dependent, not absent. That correction is marked in [01-TEARDOWN.md](01-TEARDOWN.md) and a
CTA beat has been added to Short 3.

YouTube rate-limited (HTTP 429) on the remaining seven and several rounds of backoff did not clear it
— it is IP-level, not a pacing problem. Three transcripts across two archetypes, plus 96 ranked
titles, the observed visual grammar and 12 Instagram captions, is a sound base. **Retry from another
network for a fourth**; it would most likely confirm rather than change.

**Instagram — genuinely limited, and it should be stated plainly.** Instagram serves a logged-out
visitor **12 of 2,835 posts**, and `web_profile_info` returns `require_login: true`. **Like and view
counts are not publicly available.** Public mirrors are dead or 403; search engines haven't indexed
the account. Comment counts from the embed are the only public engagement signal, so the "top 10" in
[01-TEARDOWN.md](01-TEARDOWN.md) is *12 recent posts ranked by comments*, not a career ranking — it is
labelled that way there too.

The caption *method* is not affected by this gap: all 12 captions run the identical nine-part
structure, so the formula is well evidenced even though the ranking is not. **To get a true all-time
top 10 would require logging into Instagram, which I have not done.** If that ranking matters,
the cleanest route is the account's own Professional Dashboard / Insights export, which gives real
reach and save numbers rather than inferred ones.

---

## Operational notes

- **Any script or automated browser that loads the storefront must tag as `CelesteQAbot`.** The PDP
  capture here imported `celeste_qa_ua`; untagged runs land in Shopify Analytics as real shoppers and
  drag the conversion rate. Note the Claude browser pane is *not* covered by the module.
- **Nothing here is published.** These are files on a branch. Shooting, posting and any spend are
  separate decisions — and the standing order is that no Celeste surface goes live without explicit
  approval.
- **Run organic before paid.** That is his loop, and it is the cheaper way to find out which of the
  three hooks actually holds.
