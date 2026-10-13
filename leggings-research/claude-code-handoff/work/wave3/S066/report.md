# Wave 3 - reviewer S066 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S066/assignment.json`, 15 contact sheets, 294 visual units, 14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 (every tile on all 15 sheets) |
| Eligible (entries) | 28 |
| Rejected | 266 |
| Opened at full size | 58 units (own full-resolution image or carousel filmstrip), plus 14 individual carousel cards |
| Carousel units in slice | 88 |

Four further units (`V1436`, `V30503`, `V30504`, `V30510`) are byte-identical card sets to strips I did
open at full size, so they carry `reviewed_full_size: true` without being counted in the 58.

### Eligible by primary format

| Format | n | Codes |
|---|---|---|
| 02 Benefits (Notes) | 1 | V30499 |
| 05 Product-focused hero | 5 | V30454, V30455, V30456, V30478, V30481 |
| 07 Product drop | 4 | V30492, V30505, V30507, V30511 |
| 08 Lifestyle | 12 | V25173, V30438, V30448, V30457, V30460, V30461, V30468, V30482, V30495, V30496, V30497, V30501 |
| 16 Product comparison | 3 | V0261, V30490, V30498 |
| 19 Special offer | 2 | V14669, V30509 |
| 20 Gift | 1 | V30447 |

### Eligible by brand

WE ARE TALA 25 - Active Basics 1 - LiCi Fit 1 - Athleta (via the creator page "Shirey Daniels") 1.
Four distinct product brands only: this slice is dominated by one advertiser plus a long tail of
wrong-entity matches.

## Best candidate per format

- **02 Benefits (Notes) - V30499, WE ARE TALA, 13 recorded days.** Eight carousel cards, every one
  drawn as an iPhone Notes screen (back chevron + "Hanna's Notes", the circled `...` and `Done`
  control, note title "A Week in TALA", and the real Notes bottom toolbar). Monday is full-length
  black leggings, Wednesday black flares, Thursday black leggings. The only format-02 construction in
  294 units.
- **05 Product-focused hero - V30454, WE ARE TALA, 153 days.** Brown seamless legging, rear
  three-quarter on a plain studio sweep, zero competing text. Runner-up V30478 (93 days) is the same
  idea with one positioning line.
- **07 Product drop - V30492, WE ARE TALA, 23 days.** Eight cards of an Iris Blue collection closing
  on "Launching 12pm GMT, 06.MAR.25 / Sign up for early access"; card 4 is a full-length SkinLuxe
  legging named on the card.
- **08 Lifestyle - V30460, WE ARE TALA, 143 days.** Brown leggings on a Pilates reformer inside a real
  BLOK studio, phone-shot, no on-image text. V30448 (179 days, home mirror selfie in flares) is the
  longest-running lifestyle unit here.
- **16 Product comparison - V30498, WE ARE TALA, 14 days.** Six cards; three of them put two flare
  styles side by side with their own price (GBP64/GBP48, GBP55/GBP56, GBP64/GBP64), matched feature
  rows, colour swatches and size range, closing on a full-range grid. **V0261 (Active Basics, 276
  recorded days)** is the longest-running comparison in the slice: a single frame splitting
  "INVISIBLE SCRUNCH" vs "VISIBLE SCRUNCH" into six positive and five negative aligned rows over the
  same leggings. **V30490** is the third, a seven-card "Find your flares." guide.
- **19 Special offer - V30509, WE ARE TALA, 4 days.** A birthday-sale dinner-party conceit: the menu
  card reads "3 OR MORE FOR 30% OFF" and lists a bra, DayFlex flares and a bodysuit as
  starter/main/dessert, each then shown on its own place setting with a cart quantity badge.
  **V14669 (LiCi Fit, 58 days)** is the plain version: "FOURTH OF JULY SALE / 50% OFF SITEWIDE" over
  two models in leggings.
- **20 Gift - V30447, WE ARE TALA, 209 days.** "TALA Gift Guides" over a ~25-item product wall.
  Flagged below; leggings are only 2 of the items.

## Formats not found in reviewed sample

03 Ingredients - 04 VIP list - 06 Simple product carousel - 09 PR / review - 10 Review / testimonial -
11 Samples / trial / welcome kit - 12 Google screenshot - 13 Social proof - 14 Combination -
15 #1 best seller - 17 Press / magazine - 18 Bundles (as a primary):
**not found in reviewed sample.**

Two near-misses worth recording rather than stretching:

- **13 Social proof.** The only aggregate-trust devices I saw over leggings were a bare five-star row
  with no number (V30455) and a best-seller sentence buried in body copy (V30498 card 3). Neither is
  a count, a rating figure or a badge, so neither was labelled 13. See the brand-verification catch
  below for the one headline that claims otherwise.
- **06 Simple product carousel.** 88 carousel units, and not one is a straight run of product
  photographs across styles, colours or angles. Every TALA carousel is doing something else - a
  guide, a day-in-the-life, a launch, an offer menu - so each was classified by that device with
  `carousel` tagged secondary.

## Brand-verification catches

1. **V30438 (WE ARE TALA) - headline "OVER 10,000 FIVE STAR REVIEWS", nothing on the pixels.** No
   review count, star row, rating or trust badge appears anywhere in the image; it is a model in
   flares in a styled living room. Recorded as 08 Lifestyle with a `claim_warning`. Same failure mode
   as the AYBL example in the brief, and it would have become a false format-13 reference if
   classified from copy.
2. **"msgigiparis" (V17404, V17405) is Vuori.** The advertiser name is a personal handle; both
   carousels link to `vuoriclothing.com` collection pages and the card titles read "... | Vuori".
   Both rejected on the garment anyway - wide-leg pinstripe trousers and loose sweatpants.
3. **"Shirey Daniels" (V25173) is Athleta.** Creator page; destination `athleta.gapcanada.ca`, card
   titles "Shop Women's New Arrivals | Athleta". Entry recorded under Athleta.
4. **Wrong-entity / no-leggings advertisers, rejected only after looking:** Contour Digital
   (missed-call answering service, 3 units), Demand Curve (marketing course and paid-media agency, 6),
   Edson's Movers (removals, 25), PEACH JOHN Taiwan (lingerie, 8), Rogue Fitness (gym equipment, 104),
   Shine Labs (sleep supplement, 48), Troy Flex (hair tools, 13), deucemcb11 (men's basketball
   apparel, 1), Amelia (crochet beachwear, 2). That is 210 of the 266 rejections.
5. **Rogue Fitness has leggings on models but never sells them.** Three Rogue units show a woman in
   leggings - V22845 (Monster Bands), V22857 (2K row e-book), V22846 (HWPO subscription cards). The
   advertised product is a band, a PDF and a subscription, so all three were rejected with that
   reason rather than counted as leggings creative.

## Judgement calls I would like overruled if the verifier disagrees

1. **V30499 classified 02.** The lesson's format is named "Benefits (Notes)" and this note is a
   seven-day outfit diary, not a list of reasons to buy. I went with the brief's stated
   identification test ("a recognisable iPhone Notes interface ... is the defining visual"), which
   this satisfies on all eight cards. If the verifier wants content as well as chrome, this drops to
   08 with a `notes-ui` tag and format 02 becomes *not found in reviewed sample*.
2. **V30461 called a capri legging.** The hem sits below the knee on the calf. I read that as a capri
   legging (eligible) rather than a long bike short (not eligible). Lowest-confidence eligibility
   call in the set.
3. **Hero-garment rule I applied, stated so it can be checked.** Where leggings are visible but the
   advertised garment is unmistakably something else and the leggings occupy a small share of the
   frame, I rejected: V30452 and V30476 (double-layer vest), V30462 (cocoon hoodie), V30484
   (outerwear guide), V30494 (blazer coat), V30489 (gilet/bodysuit/shorts retrospective). Where the
   leggings fill a substantial share of the frame I kept it even though the copy pushed a top -
   V30457 (ribbed leggings fill the lower half under an open hoodie). A reviewer applying a stricter
   or looser line will move those seven units.
4. **V30447 (20 Gift) and V30505 / V30507 (07 Product drop) are thin on garment share.** The gift
   guide shows leggings as 2 of ~25 products; "Your Serve" has a flared yoga pant on 1 of 7 cards;
   "Summer of TALA" has a legging on 1 of 8. All three are honest format examples but weak leggings
   references, and V30505 / V30507 carry `confidence: low` for exactly that reason.
5. **V30445 rejected for an unprovable hemline.** Sports-bra hero with a high-waisted bottom cropped
   at mid-hip. Probably leggings, but nothing in the pixels establishes it, so it went to rejections
   rather than into the library on an assumption.
6. **Crop and record duplicates kept as separate units, flagged in `why`.** V30478 / V30481 are two
   crops of one Sculpt Seamless frame; V30495 / V30501 are byte-identical five-card sets;
   V30488 / V30502 / V30503 / V30504 / V30510 are one wide-leg-trouser card set running under five
   records (all rejected). Do not count any of these groups as independent creatives.
7. **V30511 is an incomplete read.** Card 1 of 4 is a video asset not present in the local cache; the
   07 call rests on the three image cards.

## Evidence language

`days` and `live` in every entry are the provider's **recorded run duration and status only** - never
spend, ROAS, purchases or profit. Everything is labelled **longevity-based candidate**. Figures and
product claims quoted in `visible_text_ocr` (prices, "our best-seller", "there's a reason these are a
best-seller", "OVER 10,000 FIVE STAR REVIEWS", "LIMITED EDITION") are **that advertiser's own source
claims** - not verified facts, and never claims Celeste may make. No health, medical or
drug-comparison claims were found over any eligible unit, so `claim_warning` is null throughout
except on V30438, where it records the unsupported review-count headline.
