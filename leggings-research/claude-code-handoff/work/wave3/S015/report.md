# Wave 3 - slice S015 review report

Reviewer: **W3-S015** - reviewed 2026-10-12 - package root `leggings-research/claude-code-handoff`

## Counts

| | |
|---|---|
| Units assigned | **295** (the task text said ~294; `assignment.json` holds 295) |
| Units reviewed | **295** (15 contact sheets, tile by tile) |
| Eligible - full entries | **4** |
| Rejected | **291** |
| Opened at full size | **15 units** (every unit that could plausibly have been eligible or a scarce format, plus the four entries) |
| Distinct advertisers in slice | 14 |
| Distinct advertisers surviving | **1** (Manduka) |

This is a thin slice. Three advertisers account for 234 of the 295 units (Co-op 140, FIGS 63,
Sculpt Snatch Active 31) and none of the three sells leggings. I did not pad the result.

### Format counts (eligible entries only)

| Format | Count |
|---|---|
| 19 Special offer | 4 |
| every other format | 0 - **not found in reviewed sample** |

Formats **01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20** and the
closing-funnel tags **21-28**: *not found in reviewed sample* over an eligible garment. Several of
them were found in this slice over **ineligible** garments - see "Textbook formats over the wrong
garment" below, which is the useful finding from S015.

### Scarce-format candidates

**None.** Format 19 is not on the scarce list, and I am putting forward no 05 or 01 best examples
because the slice produced none. `scarce_candidates` is deliberately empty rather than filled with
the near-misses below.

## The four entries

All four are Manduka. All four are the same two seasonal sale campaigns in 1:1 and 9:16 cuts, so
they are two creative families, not four independent ideas - recorded that way on purpose.

| Code | Days / status | Why |
|---|---|---|
| **V16105** | 61d, not live, from 2026-08-11 | Best of the four. "Up to 45% off" is the loudest element; the hero panel is a full-body crescent lunge in a matching teal set, with the leggings running waistband-to-ankle and the Manduka badge on the bra. |
| **V16106** | 53d, not live, from 2026-08-19 | 9:16 cut of the same campaign; the vertical crop shows the legging better than the square does. |
| **V16111** | 18d, **live**, from 2026-09-24 | "Up to 40% off"; sage legging waistband and thigh in the bottom-right panel. Weakest of the four - one of three panels is a pure prop flat-lay. |
| **V16112** | 15d, not live, from 2026-09-26 | 9:16 cut of the 40%-off campaign; the legging occupies the left third of the top panel. |

All evidence is labelled **longevity-based candidate**: `days` and `live` are the provider's recorded
run duration and status only, never spend, ROAS, purchases or profit. No `claim_warning` on any of
the four - none carries a health, medical or drug-comparison claim.

## Judgement calls I would like overruled if a verifier disagrees

1. **The Manduka "is this a leggings ad?" line.** Manduka is primarily a yoga-prop brand that also
   sells apparel. I drew the line at the on-image text: where the creative says **"select apparel,
   yoga mats, and towels"** and the apparel pictured is a legging set, I kept it (V16105, V16106,
   V16111, V16112). Where the creative sells a named prop, I rejected it even though leggings are
   worn in frame:
   - **V16104** - a woman in printed full-length leggings on a foam roller, no on-image text at all,
     filling most of the frame. The copy and canvas destination sell the eKO travel-mat series.
     This is the single most reversible call in the slice. If the house rule is "pixels show
     leggings on a model, therefore eligible", V16104 becomes an eligible **08 Lifestyle** entry.
   - **V16103** - "your expansion"; two cork blocks are the hero objects, leggings worn.
   - **V16100 / V16101** - GRP Adapt mat carousel, 4 cards; the yogi wears shorts, so this one is
     clear-cut.
2. **V16111 / V16112 confidence.** Held at medium, not high, because a third of each layout is a
   cork-block / bolster / strap flat-lay. If a verifier wants only unambiguous apparel creatives,
   drop these two and keep V16105 / V16106.
3. **V23698** (Sculpt Snatch Active). The model wears seamed black skinny denim tucked into boots
   that could be argued as jeggings. I rejected it because the advertised product is the Braided
   Fringe crop top - the destination and the composition both put the top first.

## Brand-verification catches

- **Yaya Tshuma to Oner Active.** V31432 / V31433 are listed under a creator name. The 8 cards are
  titled "Oner Active" and point at `uk.oneractive.com` / `us.oneractive.com`. Still rejected: I
  opened two cards full size and the Euphoria set is a flowing elastic-waist **wide-leg trouser**
  with an overshirt, not leggings.
- **vyshnnevska to WISKII Active.** V29971 points at `wiskiiactive.com`; the product is the "Riviera
  Floral Halter Mock Neck Dress". A dress.
- **Inoran_htn to Bhumi.** V13292 is listed as a personal blog; the 8-card carousel sells Bhumi
  organic cotton bath towels at `bhumi.com.au`.
- **Sculpt Snatch Active to sculpttouch.com.** Every one of the 31 units resolves to just three
  products: the Corset Sculpt long jumpsuit, the Braided Fringe crop top and the Hourglass Cutout
  maxi dress.
- **Co-op** is the UK grocery co-operative, not an apparel brand; 140 units of grocery pricing, meal
  deals, Co-op Live ticket presales, AGM voting and staff recruitment.
- **HE fitness** (`hefitness.se`) is a Swedish gym-equipment retailer; **Monkey-Gym** sells
  children's indoor climbing frames; **Prime Lifts** sells height-increasing shoes; **Run India Run**
  runs free bootcamp events. All wrong-entity or wrong-category matches.

## Textbook formats over the wrong garment - the pixel-discipline catches

These are the strongest format constructions in the slice. Every one of them is rejected on the
garment, and each is worth keeping as a negative example for the format library.

- **V21287 / V21290 - Prime Lifts.** A clean green Trustpilot-style five-star row reading
  `4.7 based on 821 reviews` above a short, specific quote. As pure **format 13 Social proof**
  construction this is better than most of what waves 1 and 2 kept. The product underneath is a
  **height-increasing shoe**. (The review count is that advertiser's own source claim, not a
  verified fact and never a claim Celeste may make.)
- **V18661 - Odyssey Activewear.** An **MBUK masthead**, a four-star rating block, a "Value" award
  roundel and a pull quote attributed to *Mountain Biking UK* #408, laid over a folded garment with
  seven leader-line feature callouts - a near-perfect **17 Press/magazine** crossed with **01
  Features/benefits**. The garment is a long-sleeve **mountain-bike jersey**.
- **V20679 - Phalanx Athletics.** A 10-card carousel where *every single card* carries a
  `#1 BEST SELLING NO GI GEAR` banner - a clean **15 #1 best seller** executed across a **06**
  carousel. Every card pairs a rash guard with loose **fight shorts**; I opened the front and back
  cards of a second Phalanx unit (V20680) to confirm an elasticated drawstring waist and an
  above-the-knee hem. No spats or tights anywhere in the nine Phalanx units.
- **V9630-V9657 - FIGS.** Twenty-eight near-identical 3-card Black Friday carousels, one per
  colourway, each labelled `BEST SELLING`. Textbook **06 + 15**. The bottom garment is the
  **Zamora jogger scrub pant** - I opened a card full size: drawstring waist, zip cargo pocket,
  ribbed ankle cuff, relaxed through the leg. A jogger, not a legging.
- **V23681-V23707 - Sculpt Snatch Active.** Seventeen glossy single-image creatives that read as
  leggings at thumbnail size. Opening V23707 full size settles it: one continuous panelled piece
  from neck to ankle with no waistband seam, and the advertiser's own copy calls it a "catsuit".
  The destination is `/products/corset-sculpt-long-jumpsuit`. Jumpsuits and bodysuits are explicitly
  ineligible.
- **V9628 - FIGS.** A 2-card carousel whose second card is a poster for "THE WIDE LEG ISABEL".
  Wide-leg, explicitly ineligible.

## Carousels

123 of the 295 units are carousels and I judged each as a whole sequence rather than from card 1.
Card counts I inspected: Co-op meal-deal strips 3-6 cards; FIGS Black Friday strips 3 cards;
FIGS men's and KO-locale strips 4-5 cards; Manduka GRP Adapt 4 cards; Phalanx kits 10 cards and
front/back pairs 2 cards; HE fitness 10 cards; Bhumi towels 8 cards; Oner Active 8 cards; Sculpt
Snatch Halloween 3 cards and the maxi-dress pair 2 cards. None produced an eligible unit, so no
`carousel` secondary tag appears in the entries.

## Method notes

- Calibrated against `references/frames/1290.jpg` (05 Product hero) and `references/frames/1800.jpg`
  (13 Social proof) before classifying.
- Every one of the 295 units is recorded exactly once across `entries` and `rejections`.
- `headline` and `primary` on the four entries are copied byte-for-byte from `assignment.json` and
  verified programmatically against it.
- No API calls, no network, no downloads, no image generation. Everything came from local disk.
- Any review count, rating or endorsement quoted above is the advertiser's own source claim.
