# Wave 3 — reviewer S069 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S069/assignment.json`, 15 contact sheets, 294 visual units, 14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings, full entries) | 4 |
| Rejected (non-leggings / non-ad) | 290 |
| Opened at full size | 12 units (3 of them carousels; 12 individual card images opened) |
| Distinct eligible brands | 3 (WISKII Active, ICIW/ICANIWILL, Vuori) |

Every unit appears exactly once across `entries` and `rejections`; verified programmatically.

## What this slice actually contains

This is a low-yield slice. Of the 14 listed advertisers, **eleven sell no leggings at all** and one
(Body Sculptor X) sells shaping garments that stop at mid-thigh.

| Listed advertiser | Units | What the pixels show |
|---|---|---|
| Lift Down | 102 | Unbranded washed baseball caps and beanies. Headwear only. |
| Celeste Dór Curve | 76 | Wireless "JellyLift" bras, plus text-only sale cards and founder letters. |
| IMBŌDHI Activewear | 50 | One-piece jumpsuits and rompers (Bōdhi Jumper, Lila Romper, Hana Jumpsuit). |
| Social Heaven | 25 | German B2B agency selling UGC-ad production. No apparel. |
| Curvedream | 12 | Printed tops, sweaters, jackets, one maxi dress. |
| Comunidad LIFT | 10 | Spanish sports-science membership; text-slide carousels. |
| Body Sculptor X | 5 | Waist-sculpting shaping **shorts** and a shaping cami. |
| Athletic Club | 4 | Basque football club's Eskola school enrolment. |
| Curvena | 3 | Malaysian body-contouring clinic (Duo Detox treatment). |
| Nicole Finianos | 2 | Move With Us 6-week dumbbell **program**; model in bike shorts. |
| Lift The Label | 1 | Colorado opioid mobile-health-unit public service ad. |
| Arabella Chi | 2 | **Creator page running WISKII Active leggings.** Eligible. |
| Digitaalisen sisällön sisällöntuottaja | 1 | **Creator page running ICIW leggings.** Eligible. |
| Sienna Schmidt | 1 | **Creator page running Vuori bottoms.** Eligible (see judgement call). |

## Entries, per format

Only one format was found in this slice.

### 08 Lifestyle — 4 units, 3 brands

| Code | Brand verified | One-line reason |
|---|---|---|
| V1865 | WISKII Active | 3-card carousel of ivory and pink crossover-waist leggings shot in a working coffee bar and a pilates studio; zero on-image text, so the locations carry the ad. Best of the four. |
| V1866 | WISKII Active | Same three card images as V1865 under a second ad id (55 recorded days, not live) — keep as a duplicate-group member, not an independent creative. |
| V7632 | ICIW / ICANIWILL | 7-card carousel, one sage ICIW set in a green-panelled café booth with a matcha, varied angles and crops, no text overlay at all. |
| V25223 | Vuori | 2-card carousel, charcoal fold-over flare yoga pant in a street doorway with an iced coffee; 423 recorded days and recorded live. |

All four are **longevity-based candidates**: `days` and `live` are the provider's recorded run
duration and status only — never spend, purchases, CPA or return.

None of these creatives carries a review count, a rating, a customer total, a trust badge or a
health claim, so no `claim_warning` was raised on any entry.

## Formats found zero of

`not found in reviewed sample` for all of:
01 Features/benefits, 02 Benefits (Notes), 03 Ingredients, 04 VIP list, 05 Product-focused hero,
06 Simple product carousel, 07 Product drop, 09 PR/review, 10 Review/testimonial,
11 Samples/trial/welcome kit, 12 Google screenshot, 13 Social proof, 14 Combination,
15 #1 best seller, 16 Product comparison, 17 Press/magazine, 18 Bundles, 19 Special offer,
20 Gift, and closing-funnel 21-28.

This is a coverage statement about **leggings** creatives only. The slice is full of textbook
executions of these formats over the wrong garment, which is exactly the trap the brief names:

- **Format 12** executed cleanly twice (V4846, V4856) — Google results page, search bar, image
  tiles — over **bras**.
- **Format 16** executed cleanly once (V4847) — brand-vs-competitor checkmark table — over **bras**.
- **Format 25** (V4867) — before/after under a t-shirt — over a **bra**; and (V6952) weight
  before/after circles for a **clinic treatment**.
- **Format 15** (V4877, V4878) — "#1 BEST-SELLER WIREFREE PUSH UP BRA" — over **bras**.
- **Format 09/17** (V13215, V13252) — "LOVED BY: Forbes · SELF · USA TODAY · Motherly" masthead
  row — over **jumpsuits**.
- **Format 21** founder story (V4886, V4894, V4904, V4905, V4907, V13222) — over **bras** and
  **jumpsuits**.
- **Format 18/19** in volume across Lift Down (Buy 3 Get 1 Free) — over **caps**.

Every one of these is in `rejections` with its reason. None was allowed through on format strength.

## Brand-verification catches

Three of the four entries are filed under a **creator page, not the product brand**. In each case I
took the brand from the destination host plus on-garment lettering, not from the advertiser name:

- `Arabella Chi` → **WISKII Active** (`wiskiiactive.com/collections/ivory`; WISKII embroidered on
  the legging waistband in card 3).
- `Digitaalisen sisällön sisällöntuottaja` ("digital content creator", a generic Finnish page name)
  → **ICIW / ICANIWILL** (`icaniwill.fi`; ICIW printed on the bra band and on the left thigh).
- `Sienna Schmidt` → **Vuori** (`vuoriclothing.com/collections/womens`; card titles read
  "Women's Workout Clothes & Athletic Apparel | Activewear | Vuori"). No Vuori mark is legible on
  the pixels — the brand rests on the destination and the card title, which I have recorded.

Two further name traps worth logging for the coordinator:

- **Lift Down**, **Lift The Label** and **Comunidad LIFT** share the word "lift" with shaping-
  leggings vocabulary and are, respectively, a cap brand, a Colorado public-health campaign and a
  Spanish sports-science course. All wrong-entity matches.
- **Celeste Dór Curve** is an unrelated bra brand. It is not Celeste L'Amour and must not be
  aliased to it anywhere in the library.

## Judgement calls I would like overruled if the coordinator disagrees

1. **V25223 (Vuori) eligibility — the weakest call in my slice.** The garment is a charcoal
   soft-knit pant with a rolled fold-over waistband, fitted through hip and thigh and flaring from
   roughly the knee. I read that as a fold-over **flare yoga pant**, which the brief lists as
   eligible. A reviewer who reads it as a wide-leg lounge trouser should move it to `rejections`;
   the brief explicitly bars wide/straight-leg trousers and this is the silhouette closest to that
   line. Marked `confidence: medium` for this reason.

2. **All three carousels classified 08 Lifestyle rather than 06 Simple product carousel.** Each
   sequence does vary across colourways (V1865/V1866) or angles (V7632), which is the literal
   wording of the 06 test. I kept 08 because every card is a creator photograph in a real location
   — a working coffee bar, a pilates studio, a street doorway — and the lesson's 06 is "a
   straightforward product photo against a light background". If the coordinator wants 06 read more
   loosely, V7632 is the strongest candidate to flip (7 cards, one outfit, pure angle variation),
   then V1865/V1866 (colourway variation), and V25223 last (two poses of one look). I deliberately
   did **not** put any of them forward as a scarce-format candidate.

3. **V3784 (Body Sculptor X)** is the only Body Sculptor X creative whose hem is never in frame.
   I rejected it because the identical grey seamless product is shown as mid-thigh shaping shorts
   in its sibling creatives (V3785 and V3786, both opened at full size), so there is no positive
   leggings evidence. If anyone recovers a full-length view of that garment, re-check this one.

4. **V1866 is a byte-identical card set to V1865** (same three `media/` hashes) under a different
   ad id and a different recorded duration. I kept both as full entries per "keep everything", but
   they are one creative and should share a duplicate group rather than count as two references.

## Method notes

- Every one of the 15 contact sheets was read tile by tile before any classification.
- Twelve units were opened at full size: V1865 / V1866 (three card stills), V7632 (cards 3 and 5
  plus the full-size strip), V25223 (both cards), V3784, V3785, V17897, and the strips for V4910,
  V4912, V5948, V6952 and V13254 — the last five opened specifically to make sure a small thumbnail
  was not hiding a leggings card inside a carousel. None was.
- One card could not be reviewed: **V1865/V1866 card index 3 is a video** with a remote `video_url`
  and no stored still. No network calls were made, so that card is unreviewed and the fact is
  recorded on both entries.
- `headline` and `primary` were copied byte-for-byte from `assignment.json` and verified by
  comparison after writing. All four entries carry `headline: ""` and `primary: null` exactly as
  the source records them (carousel parents in this dataset have no parent-level copy). Card-level
  copy is preserved separately under `carousel.card_copy` and never merged into the parent fields.
- No API calls, no network, no downloads, no image generation.
