# Wave 3 - reviewer S013 report

Reviewed 2026-10-12. Slice: `work/wave3/S013/assignment.json`, 15 contact sheets, 295 visual units
across 14 advertisers.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings) - full entries | 20 |
| Rejected (non-leggings / no product advertised) | 275 |
| Units opened at full size | 58 |

Every unit appears exactly once across `entries` and `rejections`. `headline` and `primary` are
copied byte-for-byte from `assignment.json` (verified programmatically); missing values are `null`.

Eligible units by advertiser: Snag Tights 11, Peach Tights 4, Nouw.com/fasojo (-> Stronger) 3,
Outdoor Voices 2.

Formats found: 06 x14, 07 x2, 05 x1, 19 x1, 01 x1, 08 x1.

## Best candidate per format

- **01 Features / benefits** - `V25806` Snag. Six benefit callouts on dotted leader lines ringing one
  model in opaque yellow footless tights, under "Why Pick Footless Tights?". Clean 01 geometry.
- **05 Product-focused hero** - `V20173` Peach. Styled flat-lay on a clean beige sweep: pink "Noire
  Tights" laid flat beside the same set worn by the centre model; the labels are product names, not
  benefits.
- **06 Simple product carousel** - `V19111` Outdoor Voices. Four cards of one green seamless legging
  (waistband detail, front, side, back) on a plain studio sweep, zero on-image text. The single
  cleanest 06 in the slice. Runner-up `V19114` (same brand, five cards, two of which demo the pocket,
  so 26 secondary).
- **07 Product drop** - `V20171` Peach. "BIG restock" is the only on-image message, over two models in
  full-length blue and pink leggings. `V20172` is the second: four cut-out product cards each stamped
  "NEW IN".
- **08 Lifestyle** - `V25906` Snag. Untreated phone-camera photo of a woman mid-stride on a hedgerow
  path in purple calf-length footless tights; no text, badge or price anywhere.
- **19 Special offer** - `V20174` Peach. "KVINNODAGEN ... 15% RABATT PA ALLT- INKLUSIVE REA! DIN
  RABATTKOD: PEACH15" fills the top half above a four-model leggings line-up.

## Formats with zero examples in this slice

**not found in reviewed sample:** 02 Benefits (Notes), 03 Ingredients, 04 VIP list, 09 PR / review,
10 Review / testimonial, 11 Samples / trial / welcome kit, 12 Google screenshot, 13 Social proof,
14 Combination, 15 #1 best seller, 16 Product comparison, 17 Press / magazine, 18 Bundles, 20 Gift,
21 Founder story, 23 Problem / solution, 24 Value-based education, 25 Before & after,
27 Still-interested / reminder, 28 Urgency.

Notably **no format 13 at all**: not one eligible unit in this slice carries a review count, a star
row with a count, a customer total or a trust badge on the pixels. Snag's "98% of customers find
their perfect fit first time" appears only in `primary` text, never on an image.

## Brand-verification catches

- **`Nouw.com/fasojo` is not the advertiser's brand.** The page is a creator/blog page; all three
  carousels (`V18527`, `V18528`, `V18529`) point at `www.strongerlabel.com` and the copy carries the
  affiliate code `FASOJO20`. Recorded as **Stronger**, with the creator page as the running page.
  All three share byte-identical card media - one creative, three ad records.
- **`Peach Tights` renders on-image as `peach`** (lowercase wordmark plus a peach-fruit mark); the
  same mark appears on garment hips. Treated as one brand, "Peach".
- **`Andy Barre - SF Agent`** (17 units) is a car-insurance lead-gen page, not an apparel brand -
  stock portraits with "check your birth year" buttons. Rejected after looking at every tile.
- **`Firebrand Training`** (30 units) is an IT bootcamp provider; **`Moveis.pt`** (9) sells furniture;
  **`Fitness Worx`** (13) sells gym memberships; **`India Cooper`** is a personal blog running a
  body-lotion/swim creative; **`vinita_baravkar`** is a creator teasing wide-leg trousers;
  **`WorkoutHealthy`** runs like-bait fitness graphics with no product at all. All wrong-entity or
  no-leggings, all rejected only after viewing.
- **`Prime Shapewear`** (6) is a real shapewear brand, but its window here is bodysuits, corsets and
  waist trainers - shaping bodysuits/shorts, which the brief excludes.
- **`H2O Sportswear`** (2) is genuine outdoor apparel but both carousels are jackets, loose shorts and
  straight trousers.

## Judgement calls I want overruled or confirmed

**1. The Snag footless / capri "tights" class - 11 of my 20 entries.**
This single decision determines whether my eligible count is 20 or 9. Snag is a hosiery brand and the
brief excludes hosiery/pantyhose outright. But the pixels on these particular units show **opaque,
calf- or ankle-length legwear with no foot** - bare ankles and bare feet in jelly sandals, flats or
trainers - which is literally leggings-cut and reads as capri leggings. I resolved it with one rule
applied consistently across all 143 Snag units:

- **footed** tights (any denier), plus sheer, fishnet, striped, animal-print and patterned ->
  **rejected as hosiery** (about 55 units);
- **footless / capri** tights, opaque -> **accepted as leggings-cut** (11 units: `V25806`, `V25821`,
  `V25822`, `V25842`, `V25843`, `V25845`, `V25852`, `V25853`, `V25897`, `V25899`, `V25906`).

If the coordinator rules the whole Snag footless line hosiery, strike those 11 in one sweep; the flag
is repeated verbatim in every one of their `why` fields so they are trivially greppable. If the line
is accepted, note that the eight carousels collapse into **four distinct creatives** (groups
`snag-capri-A/B/C/D` in `duplicate_group`), not eight.

**2. Is a colour-variant carousel of customer-style photos really 06?**
The Snag capri carousels are five cards whose only variable is colourway - exactly what the guide
calls 06 ("across styles, colours, angles or variants") - but they are shot like customer photos in
gardens and on pavements, not "a straightforward product photo against a light background". I used 06
primary with 08 secondary. If a reviewer prefers 08 primary, only the primary flips; the eligibility
call is unaffected. The two Outdoor Voices 06s (`V19111`, `V19114`) and the Stronger one
(`V18527`-`V18529`) are studio / plain-background and are not affected by this.

**3. `V20172` (Peach "Bloom") - the creative mislabels its own garment.**
The bottom-left cut-out card shows a **flared full-length legging** but is captioned "BLOOM SHORTS".
I classified on the pixels (flared yoga pant = eligible, worn full length by the left model) and
ignored the label. The second model in the same image wears bike shorts, which are not eligible, so
this unit is eligible on the flare only.

**4. `V20173` (Peach flat-lay) - 05 vs 18.**
Seven labelled items on one beige sweep could read as a bundle, but there is no pack size, price or
savings message anywhere, so I kept 05. Medium confidence on the format; the leggings themselves are
unambiguous.

## Traps this slice contained (pixels overturning copy)

- **`V19060` Outdoor Voices** is a perfect format-01 construction - three benefit callouts on leader
  lines ("Custom-Fit Drawstring", "Zippers Along Outer Seams", "Mesh Panels for Extra Ventilation") -
  over a **wide-leg hiking pant**. Rejected on the garment. The clearest "textbook format, wrong
  garment" case in the slice.
- **`V19104` Outdoor Voices** reads as full-length leggings at thumbnail size; opened full size, the
  hem stops above the knee. Bike shorts. Rejected.
- **`V19115` / `V19116` / `V19118` Outdoor Voices** all show leggings on the model, but the advertised
  product is a Sun Shirt, a cardigan and a rugby shirt respectively (the last card of `V19118` is the
  shirt on a hanger). Leggings as an unadvertised base layer are not a leggings ad.
- **`V19114`'s** `primary` says "One Day Only Sale! Save 30% off"; nothing of the kind appears on any
  of the five cards. Classified 06, not 19.
- **`V19111`'s** `primary` is a customer quote ("These are so sculpting, I have 5 pairs!"); the pixels
  carry no text at all. Classified 06, not 10.
- **`V25856`-`V25860` / `V25885` Snag** (six ad records, one 7-card creative) do contain two cards of
  full-length leggings - but the other five are dungarees, a dress, a bra, patterned hosiery and a
  skirt. Rejected as a mixed brand-range carousel: leggings are present but are not the advertised
  product.
- **`V25897` / `V25899`** carry per-card headlines "Brand New Capri Colours! / Just Dropped!" in the ad
  record - a 07 reading - but nothing is rendered on the cards. Classified 06 from the pixels.

## Evidence limits

`days`, `live` and `started` are the provider's recorded run duration and status only. Every entry is
labelled **longevity-based candidate**; none of these fields evidences spend, ROAS, purchases or
profit. No claim-bearing on-image text was found in any eligible unit, so `claim_warning` is `null`
throughout - no health, medical or drug-comparison claims appear in this slice. Snag's size and
fit-rate figures and Peach's discount terms are those advertisers' own source claims, not verified
facts, and never claims Celeste may make.

Longest-running eligible units: `V25806` at 446 recorded days and still recorded live; the Snag capri
carousels at 378-383 recorded days (inactive); `V25906` at 375. The two Outdoor Voices 06s are short
runs (12 and 5 recorded days) and are kept for format quality, not longevity.

## Files written

- `work/wave3/S013/classifications.json`
- `work/wave3/S013/report.md`

No API calls, no network, no downloads, no image generation.
