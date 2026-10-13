# Wave 3 reviewer S060 - report

Reviewed 2026-10-12. Slice: `work/wave3/S060/assignment.json`, 15 contact sheets, 294 units.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 7 |
| Rejected (non-leggings / non-apparel) | 287 |
| Opened at full size | 22 (7 entries + 15 rejections) |
| Distinct creatives behind the 7 entries | **1** (same artwork, 7 locale / card-order variants) |

Every unit appears exactly once across `entries` and `rejections`.

## What this slice actually contains

Fourteen advertisers, and almost none of them sell leggings.

| Brand (as listed) | Units | Verdict |
|---|---|---|
| SHEIN CURVE | 109 | 7 eligible, 102 rejected |
| Digesti Fit | 73 | all rejected - printable chair tai-chi / chair-yoga weight-loss PDF |
| Lyfta - Gym Workout Tracker | 47 | all rejected - workout-tracking app |
| GymQueen.de | 23 | all rejected - sports-nutrition powders and shakes |
| Sneak n' Run | 14 | all rejected - sneaker retailer |
| Home Run Marketing | 8 | all rejected - B2B lead-gen for painting contractors |
| Contour Clinics | 6 | all rejected - cosmetic clinic |
| The Web Flex | 5 | all rejected - baseball practice nets |
| Vibro Sculpt Mexico | 3 | all rejected - handheld body-sculpting device |
| miike.gee | 2 | all rejected - men's tapered chinos (Rhone) |
| B E T H a N S O W E R B Y | 1 | rejected - white tennis dress / skort |
| daddyandrews99 | 1 | rejected - men's adidas track trousers and baggy jeans |
| Legend Gym | 1 | rejected - gym membership |
| Sedona the Australian Shepherd | 1 | rejected - pet content linking to PeachSkinSheets bedding |

## Best candidates per format

### 06 Simple product carousel - the only format found

**V25087 - SHEIN (listed as SHEIN CURVE)** - `media/strips/strip_hFAeX9J3TGIyQ9L8WePM.jpg`
Eight cards, one high-waist flare legging photographed hip-to-ankle, recoloured across eight
colourways and doing nothing else. English-locale version and the cleanest card order of the
seven variants. Opened at full size, including a single card at
`media/72628c6e47993072602738d924ee7ddc9e25d3883c05583e332daaf265a43794.jpg`.

The six others - V25091, V25092, V25093, V25094, V25097, V25098 - are the same artwork in
different locales (GBP / EUR; English, Spanish, Italian bands) and different card orders.
They are kept as full entries per the keep-everything rule, but they are **one** creative,
not seven. Do not count them as seven references in any 30-reference set.

### Formats found zero of

01 Features/benefits, 02 Benefits (Notes), 03 Ingredients, 04 VIP list,
05 Product-focused hero, 07 Product drop, 08 Lifestyle, 09 PR/review,
10 Review/testimonial, 11 Samples/trial, 12 Google screenshot, 13 Social proof,
14 Combination, 15 #1 best seller, 16 Product comparison, 17 Press/magazine,
18 Bundles, 19 Special offer (as a primary), 20 Gift, and closing-funnel 21-28:
**not found in reviewed sample** on leggings. Several of these devices do appear in this
slice, but on ineligible garments or on non-apparel products - see below.

## Brand-verification catches

- **Provider labels are not the promoted brand on three advertisers.**
  `Sedona the Australian Shepherd` is a dog account whose ad links to `peachskinsheets.com`
  (bedding). `daddyandrews99` and `miike.gee` are creator pages running ads for adidas
  Originals and Rhone respectively. All three are rejections anyway, but the listed brand is
  not the advertiser.
- **`SHEIN CURVE` vs `SHEIN`.** The on-image wordmark on all seven eligible units reads
  `SHEIN`, not `SHEIN CURVE`, and the destination is SHEIN's own app-store listing
  (`play.google.com/store/apps/details?id=com.zzkko` / `itunes.apple.com/app/id878577184`).
  Recorded `brand_verified: "SHEIN"`. Deduplicate against any SHEIN entries filed by another
  reviewer.
- **`Vibro Sculpt Mexico` is not activewear.** Product category reads "body sculpting device";
  the pixels confirm a handheld massager, model in a sports bra and loose sweatpants.

## Format devices present in this slice but on the wrong garment or product

Logged so the next reviewer does not reopen them hoping for a match.

- **10 Testimonial / 25 Before-after / 28 Urgency, on an info product.** Digesti Fit runs
  dozens of quote-led creatives ("I lost 30 lbs", "My mom is 62...", "-Tami", "-Julia",
  "-Olivia"), a 28-day calendar grid, before/after chair figures, and repeated urgency bands
  ("LAST DAY FOR FREE CHAIR YOGA PDF"). Textbook construction, selling a printable PDF. No
  garment. Rejected on eligibility, per rule two.
- **16 Product comparison, on supplements.** GymQueen's `ZUM VERGLEICH` ad aligns sugar /
  protein / calorie rows against an iced caramel macchiato. Clean 16 layout, wrong product.
- **26 Product demo and social-post pastiches, on an app.** Lyfta's library is
  hand-holding-phone demos plus two social-post screenshots (an X/Twitter thread and a
  "Post" screen). Not apparel.
- **Leggings worn but not sold.** V14505 (Legend Gym membership), V15732 and V15736 (Lyfta
  app) and V7583 (Digesti Fit, an AI illustration in patterned leggings) all put leggings on
  screen while selling something else. All rejected.

## Judgement calls I want overruled if the verifier disagrees

1. **The garment call on the seven SHEIN units.** I read the crop as a high-waist **flare
   legging / flare yoga pant**: skin-tight over seat and thigh with the leg contour readable,
   no fly, no belt loops, no pockets, flaring only from just below the knee. The brief lists
   "flared/cropped-flare yoga pants" as eligible and "wide-leg or straight-leg trousers" as
   not. If a verifier reads the knit as a soft wide-leg jersey trouser instead, these seven
   become rejections and my eligible count drops to **zero**. The crop never shows the
   waistband, which is the detail that would settle it - hence confidence `medium`, not high.
2. **06 vs 19.** Every card carries a persistent band: `HOT SALE / SHOP NOW / Starting at
   GBP 9.99` (or `OFERTAS ... Desde 11,52 EUR`, `SALDI POPOLARI ... A partire da 11,52 EUR`).
   It takes roughly the bottom quarter of each card and the price is set large. I called
   **06** primary because the only card-to-card variation is colourway - exactly the 06
   definition - and tagged 19 secondary. The counter-argument is that the band is the loudest
   single element, which would make these 19 with `carousel` secondary. I would not fight that
   re-read. It is an entry price, not a discount, which is why I did not lead with 19.
3. **Seven entries or one.** I filed seven entries (keep-everything) but put all of them in one
   `duplicate_group`. If the integrator prefers one entry plus six duplicate rows, V25087 is
   the one to keep.
4. **Whether these belong in the library at all.** Recorded run duration is 1 day on all seven
   and all are `live: false`; the destination is an app-install listing, not a PDP. Against
   the project's >=60-day screening preference these are weak longevity candidates. They are
   logged because the format fit is real, not because the evidence is strong.

## Evidence language

`days` and `live` are the provider's recorded run duration and status only - never spend,
ROAS, purchases or profit. Everything above is a **longevity-based candidate** at best, and on
these seven the recorded duration is 1 day, which is no longevity evidence at all. No price,
rating, review count or claim seen in any creative in this slice is a verified fact or a claim
Celeste may repeat. No `claim_warning` was needed on the eligible entries. Noted separately:
the **rejected** Digesti Fit set is saturated with health and weight-loss claims ("I lost
30 lbs", "13,6 kg abgenommen", "cortisol belly", "reduce cellulite", BMI-over-25/30/35
targeting) that would need a claim warning if anything were ever promoted out of that
rejection pile.

No API calls, no network, no downloads and no image generation were performed. Only
`work/wave3/S060/classifications.json` and this file were written.
