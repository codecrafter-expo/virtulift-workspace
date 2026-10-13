# Wave 3 - reviewer S017 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S017/assignment.json`, 15 contact sheets, 14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 295 (the brief said ~294; the file holds 295) |
| Units reviewed | 295 |
| Eligible (leggings) entries | 102 |
| Rejected (non-leggings / length not verifiable) | 193 |
| Opened at full size | 158 units (102 entries + 56 rejections) |

Every unit appears exactly once across `entries` and `rejections` (asserted by the generator).

### Primary formats found

| Format | n |
|---|---|
| 07 Product drop | 20 |
| 06 Simple product carousel | 19 |
| 05 Product-focused hero | 19 |
| 08 Lifestyle | 18 |
| 01 Features / benefits | 9 |
| 14 Combination | 8 |
| 10 Review / testimonial | 3 |
| 15 #1 best seller | 3 |
| 19 Special offer | 2 |
| 13 Social proof | 1 |

### Brands behind the entries (verified, not as listed)

SHAPE Active 68, BARA Sportswear 16, AYBL 11, Born Primitive 3, Fanka 2, WISKII Active 1, Red Run 1.
Seven distinct product brands. Four of the fourteen listed advertisers were creator/affiliate pages
or wrong-entity matches (see brand-verification catches below).

### Formats with zero matches in this slice

`not found in reviewed sample`: 02 Benefits (Notes), 03 Ingredients, 04 VIP list, 09 PR / review,
11 Samples / trial / welcome kit, 12 Google screenshot, 16 Product comparison (as primary),
17 Press / magazine, 18 Bundles, 20 Gift.

Near-misses worth recording:

- **03** - SHAPE Active runs the format but not over verifiable leggings. `V24384` is a textbook
  composition card (`GET TO KNOW OUR FABRICS: Cloud` with SUPPORT / FEEL / SIZING rows) and the only
  fully identifiable garment is the Cloud Racer **Tank Top**; the bottoms crop at upper thigh.
  Rejected. `V24345` card 3 names `Tone Fabric` with its properties but is 1 of 4 cards, so that unit
  is 14 with 03 secondary.
- **16** - `V2876`/`V2877` card 1 is a genuine side-by-side (normal tights vs 360-reflective tights in
  the dark), but it is one card of five, so those units are 14 with 16 secondary. `V24403` stacks two
  colourways with an up/down vote; filed 05 with 16 secondary because it is a colour poll, not a
  tradeoff against a baseline.

## Best candidates per format

| Format | Code | Brand | Why | Recorded run |
|---|---|---|---|---|
| 01 | `V24291` | SHAPE Active | Seven leader-line callouts across a tank and the Cloud Legging; the only unit in the slice with a long recorded run AND a clean 01 construction | 167d, live |
| 01 | `V2873` | BARA Sportswear | Three callouts on one black tight (hold-in waistband, zip pockets, compression) plus a small -40% flag | 504d |
| 01 | `V24381` | SHAPE Active | Four products each with their own benefit labels; two are leggings, incl. the flared cut | 1d |
| 05 | `V2872` | BARA Sportswear | Tight product crop of faux-leather shape tights on a red track; zero competing text | 519d |
| 05 | `V2680` | AYBL | Lilac set against a plain wall, product dominant, no text | 145d |
| 05 | `V24336` | SHAPE Active | Navy flat-lay set with one positioning line | 5d |
| 06 | `V2663` | AYBL | Five cards, one legging in three colourways, no text at all; longest recorded run in the slice | 1,464d |
| 06 | `V19771` | Born Primitive | Eight cards, eight leggings colourways/prints, no text | 104d |
| 06 | `V24341` | SHAPE Active | Six clean studio cards on white across colourways and angles | 3d |
| 07 | `V24390` | SHAPE Active | `BACK IN STOCK PIECES` over a numbered line-up in which four items are leggings | 1d |
| 07 | `V24391` | SHAPE Active | `JUST RESTOCKED` with the full-length pair physically pulled off the rail | 1d |
| 08 | `V2869` | BARA Sportswear | Faux-leather tights styled with boots on a suburban street; the setting carries it | 666d |
| 08 | `V22238` | Red Run | Olive leggings on a city street with a tote; no text | see entry |
| 10 | `V24337` | SHAPE Active | One named five-star quote under a clean front/back legging shot | 5d |
| 10 | `V2871` | BARA Sportswear | First-person "to see what all the fuss is about" line driving the whole frame | 542d |
| 13 | `V24317` | SHAPE Active | The only strict 13 in the slice: centred `WITH OVER 1,000+ CUSTOMER REVIEWS / Rated 4.8/5 Sitewide` ringed by eight verified-review cards, over cream full-length leggings | 17d |
| 14 | `V2876` | BARA Sportswear | Comparison card + product card + UGC card + feature-callout card, genuinely co-equal | 264d |
| 15 | `V24369` | SHAPE Active | `BESTSELLERS RESTOCKED` as the dominant line over the Cloud Legging | 1d |
| 19 | `V24382` | SHAPE Active | `MID YEAR SALE UP TO 20% OFF SITEWIDE ... JUNE 5-7 ONLY`, discount loudest | 1d |

All run durations above are the provider's **recorded run duration and status only** -
**longevity-based candidates**. They are not spend, ROAS, purchases or profit. Every review count,
rating, bestseller label and customer quote recorded here is **that advertiser's own source claim**,
never a verified fact and never a claim Celeste may make.

## Brand-verification catches

- **Pau andrade** (`V19771`-`V19773`, listed category "Personal blog") is a creator/affiliate page.
  Every card links to `bornprimitive.com/collections/womens-fall-2024?...bottoms=Leggings`. Recorded as
  **Born Primitive**: three ad records of one creative.
- **olivia.inga** (`V18821`, "Profile") -> **WISKII Active**: all cards link to `wiskiiactive.com` and
  card copy names the High-Waist Vigor Scrunch Legging.
- **in_shape_with_mya** (`V13281`, `V13282`, "Profile") -> **Fanka**: all cards link to `fanka.com`.
- **Bend: Stretching & Flexibility** - 63 units, 21% of my slice. A stretching **app**, not apparel.
  Models wear leggings in many frames, but no leggings product is advertised. All 63 rejected.
- **Glamour Scrunchie** (16) hair accessories, **PeachyStore.ro** (7) wall panels / pest repellers /
  sandals, **Curve Project** (7) plus-size coats and dresses, **ISA Bodywear** (1) an in-store
  underwear event, **Wake Up & Squat** (1) a wellness-event ticket, **Yoga4all** (2) a studio
  timetable. 97 units rejected as wrong-entity or no-leggings advertisers, after looking.

## The trap that fired in this slice

`V24352` (SHAPE Active) carries a perfect format-13 lockup - `5 stars, over 1,000+ reviews` plus three
verified review cards - over an **olive tank top and bike shorts**. Rejected. It is the same failure
mode the brief flags for Cellumove and Girlfriend Collective. `V24318`, `V24325`, `V24348`, `V24372`
and `V2675`/`V2681`/`V2684` are the same shape: textbook format construction, wrong garment
(straight-leg pants or bike shorts).

## Judgement calls I would accept being overruled on

1. **Garment-length rule.** I only marked `leggings: true` when a leg is visibly covered past the
   knee, or a full-length silhouette/hem is visible on a flat lay, hanger or product cut-out.
   SHAPE Active runs many torso crops that end at or above mid-thigh, and the same campaigns contain
   mid-thigh bike shorts, so those crops are genuinely ambiguous. Rejected as not verifiable:
   `V24330`, `V24383`, `V24384`, `V24301`, `V24319`, `V24334`, `V24376`, `V24329`, `V24339`.
   Two borderline ones I kept with lowered confidence: `V24349` (crop at mid-thigh, no hem) and
   `V24403`. If the parent prefers a looser rule, those nine are the set to revisit - and `V24384`
   would then become the slice's only format **03**.
2. **`V2870`** (BARA) - one customer's entire BARA wardrobe laid out and annotated (`20 pairs`,
   `15 bras` ...). Filed **05** because the product fills the frame and the counts are the only device.
   It is not aggregate adoption (so not 13) and carries no quote on the pixels (so not 10). Low
   confidence.
3. **SHAPE colour moodboards** (`V24307`, `V24310`, `V24311`, `V24327`, `V24338`, `V24380`) - nine-tile
   grids with only a colour word set across them. Filed **05 + 08 secondary**, consistently, all at
   low confidence. An argument for 08 primary is reasonable.
4. **`V24362`** - four occasion kits (Mat Pilates, Morning Walks, Matcha Run, Brunch Date) with
   numbered product keys. Not variants of one product, so not 06; no benefit or offer device. Filed
   05 + 24 secondary, low confidence.
5. **`V24292`** - filed 06, but 2 of its 4 available cards are behind-the-scenes shoot frames rather
   than product cards. Low confidence.
6. **Carousel 14s** (`V2875`/`V2878`/`V2879`/`V2880` and `V2876`/`V2877`) - I used Combination rather
   than stretching a primary, per the brief's boundary rule. A reviewer who weights the final card
   could argue 10 for the first group.

## Truncated carousels

Several strips carry fewer cards than the ad has. Where that happened I classified only what is
visible and said so in `why`. The worst are `V24320` (1 of 7), `V24416` (1 of 5), `V24417` (1 of 3),
`V24404`/`V24425`/`V24427` (2 of 5), `V24423` (2 of 6), `V24366`/`V24367` (2 of 4). `V24320`,
`V24416` and `V24417` are entries classified on a single card and are marked low/medium confidence.

## Duplicate groups

- `V2663` = `V2664` = `V2665` = `V2666` (AYBL Pulse carousel, byte-identical strips)
- `V19771` = `V19772` = `V19773` (Born Primitive Fall 2024 carousel)
- `V2881` = `V2882` = `V2883` = `V2885` (BARA 8-card legging carousel)
- `V2875` = `V2878` = `V2879` = `V2880` (BARA 3-card hold-in carousel)
- `V24341` = `V24342` = `V24343` = `V24344` (SHAPE 6-card studio carousel)
- `V24361` = `V24420` (SHAPE Holiday Drop 01 preview)
- `V24303` = `V24304`; `V24306` = `V24308`
- Rejection groups: `V24404` = `V24425` = `V24427`; `V24426` = `V24428`; `V24412` = `V24415`

Each duplicate is kept as its own entry/rejection, as instructed, with the group named in `why`.

## Files written

- `work/wave3/S017/classifications.json`
- `work/wave3/S017/report.md`

Nothing else was written. No network, API, download or image-generation call was made.
