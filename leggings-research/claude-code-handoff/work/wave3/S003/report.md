# Wave 3 — reviewer S003 report

Reviewed 2026-10-12. Slice: `work/wave3/S003/assignment.json`, 15 contact sheets, 295 visual units,
13 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (entries) | 19 |
| Rejected | 276 |
| Opened at full size | 38 units (all 19 entries + 19 rejections) |

Every unit appears exactly once across `entries` and `rejections` in `classifications.json`
(verified programmatically: 295 unique codes).

### Entries by primary format

| Format | Count | Codes |
|---|---|---|
| 05 Product-focused hero | 11 | V6681, V6689, V6692, V6694, V6697, V6698, V6699, V6701, V6702, V6705, V6706 |
| 01 Features / benefits | 3 | V6685, V6686, V6687 |
| 03 Ingredients | 3 | V6680, V6691, V6693 |
| 08 Lifestyle | 2 | V11423, V11424 |

Secondary tags used: `23` problem/solution (3), `01` (2), `07` (1), `19` (1), `08` (1),
`carousel` (2), `22` viral-style UGC (2).

### Eligible brands in this slice: 2

- **CRZ YOGA** (listed `CRZ YOGA - US`) — 17 entries
- **Bo+Tee** (listed `godbless_jess`; destination `boandtee.com`) — 2 entries, and they are a
  duplicate pair (identical card media), so **1 distinct creative**.

This slice cannot contribute more than two brands to the 30-brand target.

## Best candidate per format

- **01 Features / benefits — V6686 (CRZ YOGA, Secretsculpt leggings, 1 recorded day).**
  Cut-out green leggings on a fabric ground with four quoted benefit boxes stacked beside it
  ("natural butt-lifting" / "no front seam" / "invisible scrunch" / "make your glutes pop").
  The cleanest 01 construction I saw: multiple explicit benefits physically attached to the product,
  nothing else competing. Runners-up V6685 and V6687 use the same three-line negative construction
  (No unibutt. / No camel toe. / No saggy booty.) over the garment.
- **03 Ingredients — V6680 (CRZ YOGA, Winter Leggings Fleece Lined, 50 recorded days).**
  Two of three panels are material callouts: a macro of the fleece inner face in three colourways and
  a cuff folded back to expose the lining, headed `WINTER LEGGINGS / Fleece Lined`. The construction,
  not the end benefit, organises the layout — the apparel analogue the guide asks for.
- **05 Product-focused hero — V6681 (CRZ YOGA, 13 recorded days).**
  Blue leggings fill a clean studio frame, waistband being pulled up, one short serif line
  (These Leggings / Show off your workout) and nothing else. V6705 is the next best
  (Buttery Soft / Squat Proof, deep purple, rooftop light).
- **08 Lifestyle — V11423 (Bo+Tee, 38 recorded days, live).**
  Nine creator cards of one black halter-bra-and-flare-legging outfit across a street, a cafe and a
  wood-panelled counter, with a flat-lay of her sandals and bag. The setting carries the ad.

## Formats found zero of — `not found in reviewed sample`

02 Benefits (Notes), 04 VIP list, 06 Simple product carousel, 07 Product drop (as a primary;
appears once as a secondary tag on V6693), 09 PR / review, 10 Review / testimonial,
11 Samples / trial / welcome kit, 12 Google screenshot, 13 Social proof, 14 Combination,
15 #1 best seller, 16 Product comparison, 17 Press / magazine, 18 Bundles,
19 Special offer (as a primary; a secondary tag on V6698), 20 Gift.

Nothing in this slice showed an aggregate review count, star row, customer total or trust badge over
a leggings image — **13 Social proof: not found in reviewed sample.** The only star rows I saw were
on Activeskin's acne-cream review carousel (V0613), which is skincare.

## Brand-verification catches

1. **`morgankilloren` (V16683–V16685) is WISKII Active, and the product is a bra.** The destination
   is `wiskiiactive.com/products/petal-cut-halter-bra` and card 2 of the carousel reads
   "Petal cut halter bra". The grocery-store cards show white outfits, but the advertised garment is
   the halter bra. Rejected.
2. **`Natalie Alvarado` (V17512) is NikeSKIMS.** Destination `skims.com/collections/nikeskims`.
   Both cards show a **one-piece black cami unitard** — continuous bodice to ankle, no waistband
   seam — which the brief excludes as a jumpsuit. The card copy "Everyone's wearing SKIMS" is an
   aggregate-adoption claim that appears **nowhere on the pixels**; it would have been a false 13.
3. **`guuttek` (V11611) is adidas.** Destination is a DoubleClick click-tracker to
   `adidas.pl/odziez-orig...`; the cards show men's loose three-stripe track trousers. Rejected.
4. **`godbless_jess` (V11423/V11424) is Bo+Tee** (`boandtee.com/collections/sweet-escape`). Counted
   under Bo+Tee, not as an extra brand.
5. **Pixels vs headline, eight times over.** V6678, V6679, V6681, V6683, V6690, V6693, V6705 and
   V6706 all carry the ad headline `15% Off First Purchase`. **No discount appears on any of those
   images.** Had I read the headline field, eight creatives would have been misfiled as 19. The only
   two CRZ creatives with a visible offer badge are V6698 and V6704 (`15% OFF First Order`).
6. **"Best Selling" is copy-only too.** V6693 and V6706 are described in the ad copy as
   "Best Selling Butterluxe Leggings". Neither image carries a bestseller badge or ranking, so
   neither is 15.

## Judgement calls I would like checked or overruled

1. **V6691 (CRZ YOGA, "HUGGED FEELING / MAX COMPRESSION") — I called 03; 05 is arguable.**
   A bordered fabric-macro panel takes about a quarter of the canvas and is captioned with the
   fabric's hand and construction class, with four colourway chips under it; the model's back view
   takes the rest. I read the composition callout as the organising device. A reviewer who treats the
   swatch as an inset on a product hero would call it 05. Confidence recorded as medium.
2. **V6693 — 03 over 07.** "New Color" is present but in small grey type below the fabric name; the
   circular knit macro and `BUTTERLUXE` are the loud elements. I tagged 07 secondary rather than
   making it the primary.
3. **V6690 (CRZ YOGA pink grid) — rejected, and it does contain leggings.** The 3x3 grid is five
   sports bras / crop tanks, two tennis skorts, one model-in-set shot and **one** leggings tile. I
   judged the leggings incidental to a colour-story collection grid and rejected it. If the project
   would rather keep any creative containing leggings, this is the one unit to move back in — it
   would be 05 or 14, not a strong reference either way.
4. **V6698 — 05 with a 19 tag, not 19.** The `15% OFF First Order Offer` roundel is real and on the
   pixels, but it is small and sits off-centre against three garment-led panels. Also note the hero
   garment is a **flare** maternity yoga pant, which the brief lists as eligible.
5. **V6696 and V6703 rejected although leggings are visible.** Both are maternity **tops** ads
   (bump-fit crop as the hero, destination = the maternity Tops collection); the leggings are
   styling. Consistent with the Halara precedent in the brief.
6. **V11424 is a duplicate of V11423** — byte-identical card media and identical card copy, run as a
   separate ad (21 recorded days vs 38). Both are recorded as entries per "keep everything", but they
   should count as **one** creative in any format set.

## Why the slice is so thin

210 of 295 units (71%) are **Columbia Sportswear**, and Columbia's advertising window here is
footwear, jackets, fleeces, rain shells, PFG fishing shirts, backpacks, caps, woven hiking trousers,
shorts and flat discount panels. I read every tile on all 15 sheets and opened five Columbia
carousels at full size (V5624, V5632, V5646, V5742, V5776). **Not one Columbia creative advertises
leggings or tights.** The closest calls are footwear ads where a runner or hiker happens to wear dark
tights (V5585, V5586, V5592, V5604, V5742) — in every case the shoe is the product, so they are
rejections under rule two.

The remaining non-eligible advertisers: Activeskin (men's acne skincare, 7), Junne Shapewear
(shaping **bodysuits** and shaping **briefs**, 11 — excluded silhouettes), Negative wear (Bulgarian
fashion e-shop: dresses, co-ords, denim, playsuits, 17), MOSSA Let's Move (on-demand fitness classes,
7), Motion Array (video-editing software, 4), Tom Lawless Roofing (home extensions, 2),
Tshirting.gr (a printed tee, 1).

## Evidence language

`days` and `live` in this file are the provider's **recorded run duration and status only** — never
spend, ROAS, purchases or profit. Everything here is labelled a **longevity-based candidate**.
Durations in my eligible set are short: 15 of the 17 CRZ YOGA entries show 0–1 recorded days, V6681
shows 13 and V6680 shows 50; the two Bo+Tee ads show 38 and 21 (the 38-day one still live). On the
project's own >=60-day screening preference, **none of my 19 entries clears the bar** — they are
format references, not longevity candidates.

Any shaping, "anti-cellulite", "tummy control", "butt-lifting" or pregnancy/postpartum wording
recorded here is **that advertiser's own source claim**, captured in each entry's `claim_warning`.
It is not verified, and it is not a claim Celeste may make.
