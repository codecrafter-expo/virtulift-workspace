# Wave 3 - reviewer S028 report

Reviewed 2026-10-12. Agent `W3-S028`.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 (every tile on all 15 contact sheets) |
| Eligible (entries) | **4** |
| Rejected | 291 |
| Opened at full size | 22 |
| Distinct advertisers in slice | 15 |
| Distinct brands among entries | 3 (Aeon Athletics, Bondi Active, Vuori) |

Format counts among entries: **07 Product drop - 2**, **08 Lifestyle - 2**. Secondary tags used:
19, 08, carousel, 22.

This is a thin slice. Twelve of the fifteen advertisers sell nothing that could be leggings
(lifting belts, compression socks, work boots, body jewellery, health insurance, pilates class
passes, a wellness app, coaching programmes, lingerie, a fitness rope). The 130-unit GYMREAPERS
block and the 66-unit Studio Pilates block alone are two thirds of the slice.

## Entries, best candidate per format

### 07 Product drop

- **V0760 - Aeon Athletics** (`media/c90b6c0dd9f5c70143a8e39f3371837d40a61e375f21784a8ceee0654a194a80.jpg`,
  100 recorded days, live, started 2026-07-04). Best entry in the slice. Flat grid of a four-colour
  launch: top row is four ankle-length high-waist scrunch-seat seamless leggings, then matching
  shorts, then matching bras. "JUST DROPPED" plus "LAUNCH OFFER" carry the ad; the "UP TO 40% OFF"
  badge is the second device (tagged 19). The Czech headline and primary text played no part in the
  call.
- **V3843 - Bondi Active** (`media/389e59493f2c907cf02b6e39c110dadacb6bb2dd173a7a752686d5b3c0da6a02.jpg`,
  3 recorded days, not live, started 2025-09-04). "NEW ARRIVALS" over a large "Sport Club" script;
  left-hand model in ribbed navy full-length leggings, right-hand model in white bike shorts.
  Short run - a reference, not a longevity candidate.

### 08 Lifestyle

- **V13950 - Vuori** via the Kateri Dion advertiser page
  (`media/strips/strip_W93lEBEe4jZto8Uzsho3.jpg`, 41 recorded days, live, started 2026-09-01).
  Nine-card beach carousel; cards 1, 3, 5, 7 and 9 are full-length navy/black leggings with a
  white-and-navy outside-leg stripe, cards 2, 4, 6 and 8 a pale-blue bike-short set. Card 5 opened
  at full size.
- **V13951 - Vuori** (`media/strips/strip_TukSpldSPqYeNTZWvF8m.jpg`, same dates). **Near-duplicate of
  V13950**: byte-identical nine card images and identical card copy under a different ad id. Counted
  once as a creative group - do not treat the pair as two independent references.

## Formats found zero of

`not found in reviewed sample`, for leggings creatives, in this slice:

01, 02, 03, 04, 05, 06, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19 (as primary), 20, 21, 23, 24,
25, 26, 27, 28.

No scarce-format candidate is put forward. **The returned `scarce_candidates` list is deliberately
empty.**

### Textbook format constructions that exist here but sit over ineligible garments

Recorded so a later pass does not re-open them hoping for leggings:

- **13 Social proof** - Crazy Compression V6619 and V6620, "6000+ 5-STAR REVIEWS" over
  Facebook-style comment cards. Over knee-high compression socks.
- **12 Google screenshot** - Crazy Compression V6626, a clean search pill reading
  `cute & comfy compression socks` centred over a four-up grid. Opened at full size: every cuff ends
  below the knee. Socks.
- **01 Features / benefits** - Crazy Compression V6618 ("The Crazy Compression Difference", four
  leader-line benefits) and V6631 (five bullet claims including "HELP PREVENT BLOOD CLOTS"). Socks,
  and the blood-clot line is a medical claim.
- **16 Product comparison** - GYMREAPERS V11969, an "OLD BELT" against GYMREAPERS cross/tick table. A
  belt. Studio Pilates V26672, a "STUDIO PILATES DIFFERENCE" tick/cross table. A franchise pitch.
- **10 Review / testimonial** - GYMREAPERS V11942, V11964, V11966, V11976, V11986, V11990 and Crazy
  Compression V6622, V6625, V6628. All belts, tees or socks.
- **18 Bundles / 19 Special offer** - GYMREAPERS strength kits and 6-for-$125 tee packs; Crazy
  Compression "3 PAIRS FOR $55"; Curve Gear "UP TO 50% OFF SALE". No leggings in any of them.

## Brand-verification catches

1. **Kateri Dion is not a brand.** V13950 and V13951 run on a personal advertiser page but every card
   links to `vuoriclothing.com/collections/daily-collection` and every card title reads "Daily
   Collection: Women's Leggings, Sports Bras & More - Vuori". Recorded under Vuori as the promoted
   brand. Caveat: **no logo is legible on any garment in the pixels**, so the attribution rests on
   the destination, not on the image. If another reviewer already holds Vuori, dedupe on brand.
2. **Suban Mohamed is not a brand either** - four carousels linking to `ae.com` Aerie new arrivals,
   with byte-identical card images across all four ad ids. Rejected on the garment (loose wide-leg
   sweatpants), not on the affiliate relationship.
3. **jordankeennn** links to `shecurve.com` and sells a lace bra. Rejected.
4. **The Bondi Active headline does not match the pixels.** The record's headline is "10% OFF First
   Purchase"; nothing resembling a discount appears anywhere on the image. Classified 07, not 19.
   Same trap as the AYBL "5,000+ 5 star reviews" case in the brief.
5. **ALO Wellness Club is not ALO Yoga's apparel arm.** All 35 of its units land on
   `wellnessclub.aloyoga.com`, a free app and programme sign-up.
6. **Seamless Health** is a wrong-entity match outright - USCIS announcement cards, political stock
   photography, a Telemundo-style news frame and a kitten. No apparel at all.
7. **Curve Gear** is South African workwear (leather safety boots, polos), not activewear.

## Judgement calls I want overruled or confirmed

**This is the one call that materially changes my output.**

I required an entry to satisfy **both** tests: (a) the pixels show leggings, and (b) the creative is
an advertisement for apparel that includes that garment. Where the advertised product was something
else, I rejected even when a model plainly wears leggings. Reasoning: the library is for leggings
*ads*; the recorded run duration attaches to the advertised product; and labelling an
app-acquisition ad a "longevity-based candidate" for leggings would mislead. The brief's own line -
"many real apparel brands with no leggings in their window. Reject them" - reads to me as a test of
what is being sold, not only of what is worn.

If the coordinator applies a garment-only test instead, these are the units to reinstate. Listed so
the reversal is one step:

- **ALO Wellness Club, 13 units with full-length leggings in frame:** V1139, V1140, V1141, V1142,
  **V1146**, V1148, V1149, V1150, V1153, V1161, V1167, V1170, V1171.
  The strongest is **V1146** (opened at full size, 32 recorded days, live): white high-waist
  ankle-length leggings filling the lower two thirds of a styled cream arch set, "FREE WELLNESS AT
  YOUR FINGERTIPS / START NOW" the only text. On composition alone it is a textbook 05 hero. The
  product it sells is a free wellness app.
  V1139 and V1140 ("21-Day Pilates Strong", brown set, 106 and 104 recorded days, both live) would
  be 05 or 08. V1149 and V1150 ("THE HOURGLASS METHOD") would be 08.
- **Studio Pilates, 12 units with leggings in frame:** V26662, V26665, V26669, V26670, V26671,
  V26673, V26684, V26691, V26695, V26701, V26713, V26718. All are class intro-offer creatives
  ("6 CLASSES FOR 60", "2 FREE CLASSES"); on a garment-only test most would be 19, a few 08.

Two smaller calls I would also accept being reversed on:

- **V0760 Aeon Athletics - 07 or 19?** "THIS IS YOUR SUMMER PALETTE" is the largest type and
  "JUST DROPPED" / "LAUNCH OFFER" give it the newness frame, so I made it 07 with 19 secondary. A
  reviewer who weighs the red "UP TO 40% OFF" badge higher would call it 19, or 14 if they read the
  two devices as co-equal. Confidence medium.
- **V13950 / V13951 - 08 or 06?** Nine cards do walk through two outfits across several angles,
  which is carousel-ish. I kept 08 because they are casual beach photographs of one creator, not
  product photography against a plain ground, and the brief reserves 06 for straightforward product
  cards.

## Method and limits

- Read all 15 contact sheets tile by tile; calibrated first on `references/frames/1290.jpg` (05) and
  `references/frames/1800.jpg` (13).
- Opened at full size, 22 units: the 4 entries (plus card 5 of the Vuori carousel); 12 GYMREAPERS
  images and strips where a woman's bottoms were ambiguous at thumbnail size (V11962, V11998,
  V12010, V12012, V12013, V12020, V12027, V12031, V12032, V12033, V12034, V12035); Crazy
  Compression V6616, V6624 and V6626 to rule out full-leg compression tights; the Suban Mohamed
  strip V26728; Sam Hook Booty V23240; and ALO V1146 for the disclosure above.
- **V12033 is the closest miss**: the GYMREAPERS Infinity Seamless Bra carousel, 8 cards, of which
  cards 3 and 4 show the model in full-length blue and black leggings. Six of the eight cards are
  bra close-ups and the advertised garment is a sports bra, so it is a rejection on the garment -
  "sports bras alone" is explicitly not eligible.
- No network calls, no API calls, no downloads, no image generation. Everything read from local disk.
- All `days` and `live` values are the provider's recorded run duration and status only. Every entry
  is labelled **longevity-based candidate**. No spend, ROAS, purchase or profit inference is made
  anywhere in this slice.
- No review count, rating or customer total appears in any of the four entries, so no competitor
  source claims are carried forward; `claim_warning` is null on all four. The one medical claim seen
  in the slice (Crazy Compression "HELP PREVENT BLOOD CLOTS", V6631) sits on a rejected unit and is
  recorded here rather than in a `claim_warning` field.
- Copy fields are byte-for-byte from `assignment.json`. The two carousel units have no parent
  headline or primary text and are recorded as `null`; their card-level titles are quoted in
  `brand_evidence` and attributed to the cards, never merged into the parent copy.
