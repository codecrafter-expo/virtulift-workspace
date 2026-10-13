# Wave 3 - reviewer S008 report

Reviewed 2026-10-12. Slice: `work/wave3/S008/assignment.json`, 15 contact sheets, 295 visual units
across 13 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings) entries | 21 |
| Rejected (non-leggings / non-apparel) | 274 |
| Opened at full size | 66 (all 21 entries + 45 rejections) |

Every unit appears exactly once across `entries` and `rejections`. `headline` and `primary` are
copied byte-for-byte from `assignment.json`; empty strings are recorded as `null`.

Eligible units by listed advertiser: SQUATWOLF 12, Vuori 7, whatalicia_likes (-> WISKII Active) 2.
Ten of the thirteen advertisers in this slice produced **no** eligible unit:
Alo Moves, Curver Webshop, Gymglamour.lt, HN (adidas Originals), Madam Peach, Move Bikes,
MYF - Move Your Fit, No Fight Tights, No Sweat, Urban Gym.

## Format coverage in this slice

| Format | Count | Units |
|---|---|---|
| 05 Product-focused hero | 4 | V26183, V26184, V26185, V26223 |
| 06 Simple product carousel | 2 | V26198, V26239 |
| 07 Product drop | 5 | V29825, V29891, V29924, V29934, V29960 |
| 08 Lifestyle | 4 | V29803, V29937, V30659, V30660 |
| 19 Special offer | 6 | V26189, V26213, V26217, V26221, V26222, V26230 |

**Not found in reviewed sample:** 01 Features/benefits, 02 Benefits (Notes), 03 Ingredients,
04 VIP list, 09 PR/review, 10 Review/testimonial, 11 Samples/trial/welcome kit,
12 Google screenshot, 13 Social proof, 14 Combination, 15 #1 best seller, 16 Product comparison,
17 Press/magazine, 18 Bundles, 20 Gift, 21 Founder story, 23 Problem/solution,
24 Value-based education, 25 Before and after, 26 Product demo, 27 Still-interested/reminder.

Two closing-funnel approaches appear only as secondary tags, never as a primary:
28 urgency (V26230, "LAST CHANCE TO BUY") and 22 viral-style UGC (V30659/V30660).

No format-13 construction exists anywhere in this slice over a legging. The only aggregate-trust
devices found are a Trustpilot "RATED 4.8" card inside SQUATWOLF's **B2B reseller recruitment**
carousel (V26207, rejected - it sells a partnership programme, not leggings) and Vuori's
"Best Selling. Buttery Soft." line on V29866, which sits over **bike shorts** (rejected).
Both are exactly the trap the brief describes.

## Best candidate per format

- **05 - V26184 (SQUATWOLF, 471 d):** yellow high-waist legging fills a clean grey studio sweep,
  waistband to ankle, with nothing but a small "PREMIUM GYM WEAR / FREE SHIPPING*" lockup.
- **05 runner-up - V26183 (SQUATWOLF, 471 d):** same construction, back view, berry colourway;
  useful as the rear-fit counterpart.
- **06 - V26239 (SQUATWOLF, 177 d):** six cards, one legging (CORE AGILE ACT LEGGINGS 27")
  photographed identically in six colourways on the same grey sweep - the purest
  carousel-of-variants in the slice.
- **06 runner-up - V26198 (SQUATWOLF, 436 d):** five cards, Code Run The City Leggings back view in
  five colourways, each card headline naming only the colour.
- **07 - V29825 (Vuori, 175 d, live):** "Introducing / French Roast" over a tight crop of the
  BlissBlend legging hip and thigh, woven vuori tab in frame; a colour drop carried entirely by
  fabric and seam detail.
- **08 - V29803 (Vuori, 247 d):** four untitled cards of plum leggings worn with a puffer around a
  sunlit doorway and cobbled street; no type at all, the setting does the whole job.
- **19 - V26213 (SQUATWOLF, 397 d):** "UP TO 70% OFF" set huge in red above a black legging hero -
  the clearest discount-leads-product construction in the slice.

## Brand-verification catches

- **whatalicia_likes -> WISKII Active (V30659, V30660).** The listed advertiser is a creator
  profile. Zooming the third card shows "WISKII" printed on both the top and the legging waistband,
  and `link_url` is `wiskiiactive.com/products/...`. Recorded under WISKII Active, not the creator
  page.
- **HN -> adidas Originals (V12619, rejected).** Listed brand "HN", provider category "Athlete";
  the destination is an adidas.cz DoubleClick redirect and all 13 cards are adidas Originals
  menswear. Rejected on the garment, but the brand label is wrong either way.
- **Madam Peach is a multi-label boutique (V15788-V15796).** Its carousels advertise third-party
  labels - Lady Day Amsterdam, Mi Piace, Aime Balance - not a Madam Peach product line.
- **Alo Moves is not Alo Yoga apparel (V1122-V1138).** Same visual language, but the destination is
  `alomoves.com/surveys/onboarding` and the offer is a free 21-day Pilates class series.

## Judgement calls I want overruled if the verifier disagrees

1. **Alo Moves (17 units) and MYF - Move Your Fit (3 units) rejected although leggings are worn.**
   Both advertise a digital product - a Pilates class subscription and an 8-week home glute
   programme - not apparel. I applied the rule "the advertised product must be leggings", not merely
   "leggings are visible". If the sweep wants every creative whose pixels contain leggings, these 20
   units flip to eligible (Alo Moves would be 11 Samples/trial, MYF would be 19/23).
2. **No Fight Tights V18240 rejected as hosiery.** Full size shows the foot encased in every panel -
   footed opaque school tights - which the slice rules exclude. The branded elastic waistband makes
   it look leggings-like at thumbnail size.
3. **Vuori V29814 "The Daily Form Ankle Pant" rejected.** A low-rise drawstring cropped flare in a
   drapey knit, loose through thigh and calf. The eligibility list admits cropped-flare yoga pants;
   I read this one as a lounge flare rather than a flare legging. Genuinely borderline.
4. **Vuori V29885 "The Halo Low Rise Slim Flare Retro Pant" rejected** for the same reason - a
   drawstring DreamKnit sweat flare, loose from the thigh down on the worn card.
5. **SQUATWOLF V26187, V26211, V26212 rejected.** In each the long-sleeve crop top is the hero and
   the bottom is cropped at mid-thigh, so leg length cannot be read. The brand runs the same
   colourways in both leggings and bike shorts, and V26219 in this very slice proved the point: at
   thumbnail size it reads as white leggings, at full size it is a white **bike short**.
6. **Vuori V29903 / V29938 rejected.** BlissBlend flat-lays where the fold hides the leg; every
   other execution in that campaign (V29859, V29866, V29868, V29888, V29904) is bras and bike
   shorts.
7. **Vuori V29922 rejected but V29924 accepted.** Both are "Just Dropped / New Arrivals For Her"
   grids. V29922 shows wide-leg trousers, bike shorts and one legging frame; V29924 gives two of its
   three photographs to the purple legging, including a dedicated waistband close-up.
8. **V29937 and V29960 carry a `claim_warning`.** "Kaia Gerber / Vuori Partner" is the advertiser's
   own on-image statement about a paid partner - not an independent endorsement, and not a
   format-13 aggregate signal.

## Evidence language

`days` and `live` are the provider's recorded run duration and status only. Every entry is labelled
**longevity-based candidate**; nothing here evidences spend, ROAS, purchases or profit. The longest
recorded runs among eligible units are V26183/V26184/V26185 (471 d), V26198 (436 d),
V26189 (460 d), V26213 (397 d), V26217 (393 d) and V29803 (247 d). Seven of the 21 entries were
still recorded live at snapshot (V26189, V29825, V29891, V29924, V29934, V30659, V30660). Any review count,
rating or endorsement visible inside a competitor creative is that advertiser's own source claim and
may never be restated as a Celeste claim.

## Media notes

- V30659 and V30660 are the **same creative** (identical card media and card copy) listed twice;
  counted as two units, flagged as one creative in both `why` fields.
- V30659/V30660 card 2 of 4 has no local image; I judged the 3 cards that do.
- V12619 is recorded as 13 cards with 9 shown; cards 5, 6 and 11 have no local media.
- V1130 is `fmt: carousel` in the assignment but carries no `carousel` object; judged as the single
  stored image.
- V29964 has no recorded duration (`days: null`).
