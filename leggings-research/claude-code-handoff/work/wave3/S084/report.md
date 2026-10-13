# Wave 3 - reviewer S084 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S084/assignment.json`, 15 contact sheets (`sheets/sheet-01.jpg` ... `sheet-15.jpg`).

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 4 |
| Rejected (non-leggings / non-apparel) | 290 |
| Units opened at full size | 13 |

Every one of the 294 codes appears exactly once across `entries` and `rejections`.

## What this slice actually contains

The slice is dominated by three advertisers that sell no leggings at all:

| Brand as listed | Units | What the pixels show |
|---|---|---|
| F45 Training | 95 | Gym studio membership, 14-day trial, Challenge / PEAK500 / Games Day signup, FIT House of Brands franchise sale |
| Feelingirl | 81 | Wireless bras, bodysuits, shaping briefs and fajas, camis, waist trainers, lace teddies, bodycon dresses, swimwear |
| Year & Day | 55 | Ceramic plates and bowls, flatware, glassware, table linens |

Those three are 231 of 294 units (79 percent). The remainder: CDL Training (14, printed bus-driver training flyers), Quality of Sweden (20, travel seat cushion / mite vacuum / razor / food gadget), Liftor CZ/SK (10, standing desks and office chairs), Drink AG1 (5, greens powder), FlexScreen (3, window screens), Rebel Athletic Cheer (2, cheer bra+skirt and cheer shoes), summer_7195 (1, body-care flat-lay), Margaux btn (1, Everlane shirt and loose trousers).

Only four creatives in the whole slice put leggings on the pixels, and all four come from creator / public-figure pages rather than from the brand's own page.

## Entries, with the one-line reason each

### 06 Simple product carousel

- **V8443 - Oner Active** (listed as "Emily Ratajkowski") - 9 cards, one black halter-bra and black flare-legging set against a bare plaster wall, shot front / close back detail / three-quarter / standing / portrait / aircraft interior / side full-body, with zero on-image text, offer or proof device. *Best 06 candidate in this slice.*

### 08 Lifestyle

- **V7923 - Bo+Tee** (listed as "E.S.") - 10 cards of a creator in a brown/pink "Soft Serve" bra-and-capri-legging set photographed on a sidewalk, against a pink wall, in a car and outside a shopfront, closing with a flat-lay of the set. *Best 08 candidate in this slice; 109 recorded days and still flagged live.*
- **V7924 - Bo+Tee** - identical 10-card set to V7923 (same card image hashes, different ad id); recorded separately but it is one creative group with V7923, not a second reference.
- **V5298 - Alo Yoga** (listed as "cindymello") - 6-card creator day-in-the-life; full-length black leggings in the gym mirror selfie (card 2) and the home mirror selfie (card 5), but one card sells skincare and card 4 is a video with no stored still.

## Formats found zero of

All of the following are **not found in reviewed sample** for this slice: 01, 02, 03, 04, 05, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, and closing-funnel 21, 23, 24, 25, 26, 27, 28.

That is a true finding rather than a gap in effort. The slice contains plenty of textbook examples of several of these formats - Feelingirl's BOGO / 70%-off statics are copybook 19, Quality of Sweden's SOFTBONE run is copybook 13 (a `4.7/5 (31,234 kunder)` star row) and 10 (named customer quotes), Liftor has a clean 16 side-by-side comparison, Year & Day has 15 "BEST SELLER" badges and 07 "NEW ARRIVALS" drops - but **every one of them is over a non-leggings product**, so under rule two they are rejections, not format references. This slice is a good illustration of why format strength must never pull a garment through.

## Brand-verification catches

Four of the 14 listed "brands" in this slice are creator or public-figure pages, not the advertiser whose product is being sold. Destination host plus on-garment wordmark resolved each one:

| Listed | Verified | Evidence |
|---|---|---|
| cindymello | Alo Yoga | `aloyoga.com`; `alo` wordmark on the half-zip, sock cuffs and skincare bottles |
| E.S. | Bo+Tee | `boandtee.com/collections/soft-serve` and `/knitwear` |
| Emily Ratajkowski | Oner Active | `us.oneractive.com`; `ONER` printed on the bra band and legging waistband in card 2/9 |
| Margaux btn | Everlane | `everlane.com/collections/womens-clothes-shoes-fall-edit-001` |

Two further listed brands are wrong-entity-flavoured name matches that a keyword pass would have kept: "F45 Training" and "Rebel Athletic Cheer" are both fitness / athletic entities with no legging in their window, and "Quality of Sweden" is a gadget seller.

Also worth flagging: the provider `product_category` field is unreliable here. V8722 (an F45 Games Day signup carousel) is recorded as `music production`; V5297 / V5298 (Alo Yoga) are `unknown`.

## Judgement calls I want overruled if the verifier disagrees

1. **V8443 garment - flare legging or wide-leg trouser?** Card 8/9 shows the leg widening below the knee. I called it a flared legging, eligible under the brief's "flared/cropped-flare yoga pants", because cards 1, 2, 4 and 8 all show the bottom skin-tight from waistband to mid-thigh with a contoured back yoke and inner-leg seam (card 2 is a close product shot of exactly that). **No hem is visible in any of the nine cards.** If the verifier reads it as a wide-leg trouser, this entry falls and my only 06 goes with it.
2. **V8443 format - 06 or 05?** 4 of the 9 cards are face / upper-body crops where the leggings are not visible, and 2 are shot in vehicle interiors. I used 06 because the sequence is product photography across angles with no competing device, and the brief reserves "classify something else" for benefit-per-card / comparison / before-after sequences, none of which this is. A verifier could reasonably call it 05 with a `carousel` tag.
3. **V5298 eligibility.** The carousel mixes leggings (2 cards) with an alo skincare flat-lay (1 card) and a video card with no stored still. I kept it because the leggings are genuinely worn and full-length in two cards, but it is the weakest of the four and I would not defend it as a best example.
4. **V7924 as a separate entry.** Its ten card images are byte-identical to V7923's. The brief says to record every unit, so I entered it rather than rejecting it, but it should be deduplicated into one creative group before any 15-reference set is built - counting both would be double-counting one Bo+Tee creative.
5. **F45 Training (95 units) rejected wholesale.** Several F45 statics do show women training in leggings (V8736, V8743, V8762). I rejected all 95 because the advertised product is gym access or a franchise, not apparel, and no legging is presented as a purchasable item. If the project's eligibility test is "leggings visible on the pixels" rather than "leggings are the product", roughly a dozen F45 units would flip to eligible 08. I read the brief's Cellumove / Halara precedents as making the garment-being-sold the test, so I rejected.
6. **Feelingirl waist-trainer UGC (V9453, V9455) rejected.** The creator wears black leggings while demonstrating the Triple Wrap Waist Trainer. Same reasoning as F45: incidental wardrobe, not the advertised garment.

## Evidence language

`days` and `live` in every entry are the provider's recorded run duration and live flag only - never spend, ROAS, purchases or profit. Every entry carries `evidence_label: "longevity-based candidate"`. No competitor review count, rating or customer total appeared on any eligible creative in this slice, so no source claims are carried forward and no `claim_warning` was raised on any of the four entries. (Quality of Sweden's `4.7/5 (31,234 kunder)` and `30 000+ NOJDA KUNDER VARLDEN OVER` are that advertiser's own source claims about a travel cushion and are recorded only as rejections.)

## Method notes

- All 15 contact sheets read tile by tile; triage recorded per tile.
- Opened at full size: every carousel I considered classifying, plus the carousels whose thumbnails were too small to rule on - V5297, V5298, V7923, V7925, V8443, V8722, V9466, V9483, V9484, V16152 strips, and individual cards from V5298 (2), V7923 (2) and V8443 (4). V7924 and V7926 were resolved by card-image hash identity with V7923 and V7925.
- No API calls, no network, no downloads, no image generation. Everything above came from files already on local disk.
