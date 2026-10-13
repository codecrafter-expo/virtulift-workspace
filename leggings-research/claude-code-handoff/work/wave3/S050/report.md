# Wave 3 - reviewer S050 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S050/assignment.json`, 15 contact sheets, 294 visual units, 14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 (every tile on all 15 sheets looked at) |
| Eligible (entries) | 31 |
| Rejected | 263 |
| Opened at full size | 41 (31 entries + 10 rejections) |

Every unit appears exactly once across `entries` and `rejections`; this was asserted in the
generator before the file was written.

### Format counts (primary)

| Format | n | Codes |
|---|---|---|
| 01 Features / benefits | 11 | V4335 V4336 V4337 V4339 V4372 V4373 (Stretch With Softness) / V4338 V4342 V4356 V4374 V4346 (Second Skin) |
| 06 Simple product carousel | 6 | V4340 / V4344 V4376 V4377 V4378 V4379 |
| 19 Special offer | 6 | V4363 V4365 V4366 / V4370 V4371 / V4375 |
| 15 #1 best seller | 4 | V4341 V4343 V4367 V4368 |
| 05 Product-focused hero | 4 | V4355 V4358 V4362 V4369 |

Every eligible unit in this slice is **Buffbunny Collection**. The other thirteen advertisers
produced zero eligible creatives.

### Formats found zero of - `not found in reviewed sample`

02 Benefits (Notes), 03 Ingredients, 04 VIP list, 07 Product drop (as a primary - see judgement
calls), 08 Lifestyle, 09 PR / review, 10 Review / testimonial, 11 Samples / trial / welcome kit,
12 Google screenshot, 13 Social proof, 14 Combination, 16 Product comparison, 17 Press / magazine,
18 Bundles, 20 Gift, 21 Founder story, 22 Viral-style UGC, 23 Problem / solution,
24 Value-based education, 25 Before & after, 26 Product demo, 27 Still interested? / reminder,
28 Urgency (as a primary).

Notably there is **no 13 Social proof anywhere in this slice**: not one creative in 294 carries a
review count, star row, rating, customer total or trust badge on the pixels. The closest thing is
the word BESTSELLERS on the Buffbunny grid card, which is a sales ranking (15), not aggregate
adoption.

## Best candidates per format

- **01 - V4346** (`media/f13b271a...jpg`, 20 recorded days). The cleanest features/benefits diagram in
  the slice: eight leader lines on a white ground, FORM SEAMLESS SPORTS BRA labelled top-left and
  FORM SEAMLESS LEGGING bottom-right with four colourway swatches, legging worn and visible past the
  knee. Opened at full size.
- **01 - V4335** (`media/strips/strip_qdB1C8b9bF6ad5uUkwFT.jpg`, 62 recorded days, the longest run of
  any eligible unit here). Same construction for POSHKNIT V SCRUNCH LEGGING. Carousel card 1 is a
  video that was not captured locally; card 2 was reviewed at full resolution.
- **05 - V4362** (`media/483d33d9...jpg`, 10 days). Plum leggings fill the frame in a deep squat under
  a barbell, one four-word line (`squat-tested. never sheer.`). Minimal text, product dominant.
- **05 - V4355** (`media/d456fea4...jpg`, 13 days). Zero-text styled flat lay: bra, tank and
  full-length legging on a black mat. Useful reference for a text-free hero.
- **06 - V4340** (`media/strips/strip_Thg3DEQmeMNta4Dyoiak.jpg`, 39 days). Four straight product cards
  across colourways; card 4 `MADE FOR EVERYBODY` carries the clearest full-length leggings.
- **15 - V4341** (`media/strips/strip_6c0XyQ6zBSNzlGHR0wPG.jpg`, 34 days). `BESTSELLERS / RESTOCKED`
  over a 4x4 named product grid, then two product closeups.
- **19 - V4375** (`media/56644b7c...jpg`, 5 days). `BLACK FRIDAY` badge plus an 80% OFF SITEWIDE slab
  over three models in teal/pink full-length leggings.
- **19 - V4370** (`media/5cb85c0a...jpg`, 6 days). Veteran's Day lockup over a red-on-red look; the
  cleanest single-model offer layout.

All evidence here is **longevity-based candidate** only: `days`, `live` and `started` are the
provider's recorded run duration and status, never spend, ROAS, purchases or profit. Every offer
percentage, bestseller claim and product name quoted above is **Buffbunny's own source claim**.

## Brand-verification catches

- **Sara Vauhkonen (V23380)** - the listed advertiser is a personal/athlete page; the pixels and card
  titles are **ICIW Sportswear**. Rejected on the garment anyway (white wide-leg drawstring
  sweatpants), but the brand attribution is wrong-entity.
- **Killer Kurves Shapewear (V14116)** - provider category "fashion", and the model does wear
  leggings; the advertised product is a **clip-and-zip waist trainer at $44.99**. Rejected.
- **AZ FLEX, a.s. (V2696-V2701)** - listed categories "communication service" / "work clothing"; the
  pixels are **Helly Hansen Workwear** hi-vis. Co-branded, not an own-brand apparel line.
- **WATCH WEAR (114 units)** - listed as one advertiser but it is a Baltic multi-brand retailer whose
  creatives are Rains, Le Specs, Chimi, Veja, Inuikii, Samsoe Samsoe, Colorful Standard, Secrid,
  Les Deux and Nikben. Zero leggings in all 114.
- **Harna: Pilates (70 units)** - categories read "Fitness Program", "Health Supplement",
  "Wall Pilates". Nine of the seventy put a model in leggings, but the product sold is a 28-day
  wall-pilates / calisthenics weight-loss plan. All rejected; the leggings are styling.
- **FitnessHOMEbg (23 units)** - V10297 shows two models in full pink activewear sets, but they are
  holding supplement boxes; the product is sports nutrition.
- **Top Run (V28272-V28274)** - a real Brazilian compression-wear brand, but the three units in this
  slice are two mid-thigh compression **shorts** and one compression **bra top**.

## Judgement calls I want overruled if you disagree

1. **Crops rejected for an unresolvable hemline.** V4347, V4350 and V4357 show skin-tight high-rise
   bottoms cut off above any hem. In the same Buffbunny window V4349, V4351, V4352 and V4360 are
   unambiguously bike shorts, so "fitted bottom, no hem" genuinely cannot be resolved here. I
   rejected rather than record `leggings: true` on a guess. V4347 and V4350 are the two most likely
   to be real leggings - I brightened V4350's lower crop and still could not call it.
2. **V4364 called a unitard.** The black garment runs from scoop neck to ankle with no waistband
   break, which reads as a one-piece. If it is in fact a tank over leggings, this becomes a seventh
   format-19 entry.
3. **V4344 / V4376-V4379 kept as 06 with only one legging card.** Five cards: hat, legging, cargo
   pant, sports bra, snap-side pant. Three of five garments are ineligible and card 2's hem is out
   of frame; I kept them as entries because the sequence is a straightforward product carousel and
   one card is a legging, but a stricter reader could reject all five. Confidence recorded as medium.
4. **BESTSELLERS RESTOCKED called 15, not 06 or 07.** `BESTSELLERS` is the largest text on card 1 and
   is a sales-ranking claim; `RESTOCKED` is tagged secondary as 07. If you read the grid as simply a
   product carousel these four move to 06.
5. **28 tagged secondary on the three SUMMER SALE units only.** They print `JUNE 28TH - JULY 7TH`, a
   real window. The Veteran's Day and Black Friday units carry no date on the pixels, so I did not
   tag urgency there.
6. **The 01 carousels are judged on one card.** V4335/36/37/39/72/73 and V4338/42/56/74 are 2-card
   carousels whose first card is a video that was not downloaded. I classified the captured diagram
   card and said so in each `why`; if the video card changes the read, these eleven are affected.
7. **Pilates / supplement / coaching ads rejected wholesale.** Models in leggings appear in Harna,
   FitnessHOMEbg and Killer Kurves creatives, but the product sold is a plan, a powder or a waist
   trainer. I treated "what is being sold" as the eligibility test, consistent with the brief's
   garment list.

## Dedup groups inside the eligible set

The 31 entries are only **twelve distinct creatives**:

| Creative | Codes | Recorded days |
|---|---|---|
| Stretch With Softness diagram (sha `caa6a936...`) | V4335 V4336 V4337 V4339 V4372 V4373 | 62, 62, 58, 58, 5, 5 |
| Second Skin diagram (sha `f13b271a...`) | V4338 V4342 V4356 V4374 V4346 | 58, 32, 13, 5, 20 |
| Inner Light 4-card carousel | V4340 | 39 |
| Bestsellers Restocked 3-card carousel | V4341 V4343 V4367 V4368 | 34, 26, 7, 7 |
| 5-card priced product carousel | V4344 V4376 V4377 V4378 V4379 | 22, 3, 3, 1, 1 |
| Pink flat lay | V4355 | 13 |
| Made for every body | V4358 | 12 |
| Squat-tested, never sheer | V4362 | 10 |
| Your new go-to set | V4369 | 7 |
| Summer Sale 80% (three layouts) | V4363 V4365 V4366 | 9, 9, 9 |
| Veteran's Day 20% (two layouts) | V4370 V4371 | 6, 6 |
| Black Friday 80% | V4375 | 5 |

Treat the duplicate rows as one reference each when building the per-format 15-ad sets - this slice
contributes **one brand**, not 31.

## Files written

- `work/wave3/S050/classifications.json`
- `work/wave3/S050/report.md`

No API calls, no network, no downloads, no image generation were performed.
