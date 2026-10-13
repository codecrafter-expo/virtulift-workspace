# Wave 3 - reviewer S033 report

Reviewed 2026-10-12. Slice: `work/wave3/S033/assignment.json`, 15 contact sheets, 295 visual units,
15 listed advertisers. Every unit appears exactly once across `entries` and `rejections` in
`classifications.json`.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings) entries | 48 |
| Rejected (non-leggings / non-apparel) | 247 |
| Opened at full size | 72 (48 entries + 24 rejections that turned on a waistband detail) |

Eligible units by advertiser: We are Pomme 38, POPFLEX Active 7, taygoodyfitness (Muscle Nation) 3.
Eleven of the fifteen listed advertisers produced **zero** eligible units.

Primary format spread across the 48 entries:

| Format | n |
|---|---|
| 01 Features / benefits | 12 |
| 05 Product-focused hero | 12 |
| 08 Lifestyle | 9 |
| 06 Simple product carousel | 8 |
| 07 Product drop | 3 |
| 26 Product demo | 3 |
| 13 Social proof | 1 |

## Best candidate per format found

- **13 Social proof - V21192 (POPFLEX).** The only true aggregate-proof lockup in the whole slice:
  a headline band reading `The Legging with a 31,000+ Waitlist` over a tight crop of the black
  Crisscross Hourglass legging. Opened full size; the leggings are unambiguous (crossover V
  waistband, side-pocket seam, full length). 29 recorded days, live. `claim_warning` set - the
  waitlist figure is POPFLEX's own source claim.
- **01 Features / benefits - V30344 (Pomme).** Full-length studio figure in green riding leggings
  ringed by five pill labels (`BREATHABLE FABRIC`, `HIGH WAIST`, `MOBILE POCKET`, `SCULPTING FIT`,
  `4-WAY STRETCH`) under `Riding Leggings, perfected`. 418 recorded days. V30348 is the 4:5 crop of
  the same build; V30359 / V30379 / V30417 are the same template in three other colourways.
- **05 Product-focused hero - V30414 (Pomme).** Plain pale-grey sweep, one figure, zero text, the
  legging and its fit the whole message. 379 recorded days.
- **06 Simple product carousel - V30313 (Pomme).** Five cards, all plain studio shots of one beige
  riding legging: front, side, thigh-pocket detail with a phone, back, side-with-boots. No text on
  any card. 569 recorded days - the longest-running clean 06 in the slice. V30345 / V30404 (Dark
  Forest, 5 cards) and V30431 (Crushed Berry, 4 cards) are the same construction.
- **08 Lifestyle - V27218 (Muscle Nation via taygoodyfitness).** Three cards of a coastal dune walk
  with a dog in olive leggings, no text. 158 recorded days and still live - the longest live
  lifestyle unit here.
- **07 Product drop - V30375 (Pomme).** `NEW DROP / Wendy Riding Leggings` stacked over an arena
  shot with a `BURGUNDY` colour tag. V30339 is the studio version of the same mechanic.
- **26 Product demo - V30377 (Pomme).** Macro of a hand sliding a phone into the hidden waistband
  pocket, captioned `New hidden pocket with room for your mobile`. V30418 (navy) and V30360
  (burgundy) are the same demo. Caveat recorded in each entry: these are **stills**, not motion, so
  they demonstrate the feature's existence rather than its performance.

## Formats found zero of in this sample

`not found in reviewed sample` for: **02 Benefits (Notes), 03 Ingredients, 04 VIP list,
09 PR / review, 10 Review / testimonial, 11 Samples / trial / welcome kit, 12 Google screenshot,
14 Combination, 15 #1 best seller, 16 Product comparison, 17 Press / magazine, 18 Bundles,
19 Special offer (as a primary), 20 Gift, 21 Founder story, 23 Problem / solution,
24 Value-based education, 25 Before & after, 27 Still interested / reminder, 28 Urgency
(as a primary).**

Three near-misses worth recording, all **over the wrong garment** and therefore rejected:

- V2595 / V2599 / V2603 (Aussie-Wear) are textbook 01 constructions - a green-tick benefit column
  beside the product - but the product is orthopaedic sneakers and sandals.
- V2600 (Aussie-Wear) carries a clean 13 lockup (`***** Trusted over 500.000 Australian women`)
  over a **bunion-corrector shoe**.
- V30351 and V30365 (Pomme) are benefit-labelled creatives in the same house style as the eligible
  01 set, but the garment is button-front breeches; V30365's own on-image label literally reads
  `Belt Loops`.

## Brand-verification catches

1. **`taygoodyfitness` is not a brand.** It is a creator page. Every card title reads
   `Muscle Nation` and all three eligible units land on `musclenation.org`. Recorded as
   `brand_verified: Muscle Nation`. Do not count taygoodyfitness as a distinct leggings brand.
2. **V30432 is a Pomme creative pointing at a different shop.** The four cards are identical to
   Pomme's Tradewind carousel (V30347 / V30403) but the destination host is
   `amikoandfriends.com`. Flagged in the entry rather than silently attributed.
3. **`AliceJoy`, `JP`, `brazilianjlo`, `Rachel Norstrom` and the stylised-unicode page are creator
   or affiliate pages**, not brands: they run for Bo+Tee, Peach Perfect, Feelingirl and
   PeachSkinSheets respectively. All rejected on garment anyway.
4. **Wrong-entity name matches in the slice:** `Fitnesskocken.com` (Swedish meal-box subscription,
   15 units), `La Barretina` (tapas restaurant, 2), `Swim & Move` (children's swim school, 9),
   `Sweet & Fitness` (Elastura skin supplement, 37), `Sculptix` (men's compression tank, 3),
   `Woof Wear` (horse tack, 6), `Aussie-Wear` (orthopaedic footwear and linen blouses, 21).
   149 of the 247 rejections come from these seven.

## The judgement call I most want overruled: equestrian breeches vs riding leggings

We are Pomme is 127 of my 295 units and sells **both** button-front breeches and pull-on riding
leggings, often photographed identically. I applied the brief's own jeggings test - *skin-tight,
no fly / belt loops* - to the whole category:

- **Eligible** when the waistband is a smooth pull-on band with no fly, no belt loops and no
  buttoned pockets (Pomme's Ines / Wendy seamless lines). 38 units.
- **Rejected** when a fly, belt loops or button-fastened welt pockets are visible (Nellie, Riley,
  Ava lines). 89 units.

This cut survived tests in both directions, which is why I trust it:

- V30346 and V30326 sit on `/riding-leggings/` and `/archive/` URLs but the pixels show a belt
  through belt loops and a buttoned rear welt pocket - rejected despite the URL.
- V30395 sits on a `/breeches/` URL but the pixels show a seamless pull-on legging - accepted
  despite the URL.

If the grader's line is that **no equestrian garment counts as leggings**, strike all 38 Pomme
entries and this slice drops to 10 eligible units. If the line is that **any skin-tight riding
breech counts**, add back roughly 60 more. I have stated the rule I used so either correction is
mechanical.

## Other judgement calls flagged for overrule

1. **Five Pomme discount-badge units logged as 05 + `19` secondary, not 19 primary**
   (V30327, V30331, V30332, V30337, V30389). Each is a full-figure product/fit photograph whose
   only text is a small `20% / 25% / 30% OFF` roundel. The brief says 19 is for when the offer is
   *the loudest element*; here the badge is a sticker occupying a few percent of the frame while
   the garment fills it. If the grader reads *any* visible discount as 19 primary, flip all five.
2. **Three POPFLEX `fleur d'amour` collection carousels logged as 06 with `low` confidence**
   (V21231, V21240, V21245). These are plain product photographs with no on-image text, so 06 is
   right on the pixels - but only 1 of 10 cards (2 of 10 for V21245) is actually a legging; the
   rest are a crop top, long-sleeve, skort, bike shorts, skirt and jacket. I kept them as entries
   because leggings are plainly among the garments sold, and disclosed the weakness in `why`.
   They are **not** put forward as 06 exemplars - V30313 is. If the grader requires leggings to
   dominate a carousel, move all three to rejections. V21232, the sibling creative in which no
   card shows leggings at all, is already rejected.
3. **V30317 and V30312 carry `low` confidence** because the waistband is obscured (by a gilet and
   by a saddle respectively). Nothing in the pixels contradicts riding tights, but the pull-on
   construction could not be confirmed.
4. **V30354 is a two-card creator carousel whose first card is a face-and-top selfie**; only card 2
   shows the legwear. Logged 05 / `low`.
5. **26 Product demo on stills.** V30360 / V30377 / V30418 are macro stills of a phone being slid
   into the waistband pocket. The format guide warns that a still photo is not proof of function;
   I judged the act being performed in-frame to be a visual demonstration rather than a claim, but
   a grader preferring 05 + `26` secondary would not be wrong.

## Evidence language

All `days` / `live` / `started` values in `classifications.json` are the provider's recorded run
duration and status only. Every entry is labelled **longevity-based candidate**. No spend, ROAS,
purchase or profit inference is made anywhere. The one adoption figure in the slice - POPFLEX's
`31,000+ Waitlist` - is recorded as that advertiser's own source claim in `claim_warning`, not as a
verified fact and not as anything Celeste may restate.

No health, medical or drug-comparison claim appears in any **eligible** entry. The Elastura set
(37 rejected units, `Sweet & Fitness`) is saturated with post-GLP-1 loose-skin and
collagen-versus-elastin claims; it is rejected on garment grounds so no `claim_warning` was needed,
but it is flagged here in case that advertiser resurfaces in another slice.

## Method notes

- Every sheet was read tile by tile; triage was leggings / not / needs a look.
- 72 units were opened at full size: all 48 entries, plus 24 rejections where the call turned on a
  detail a thumbnail hides - belt loops, a fly, a button-flap pocket, or which card of a carousel
  carried the garment.
- Carousels were judged as whole sequences from the filmstrips, plus individual card files where a
  detail mattered (card 2 of V21231 and card 2 of V21241 were opened on their own). Card counts are
  stated in each `why`.
- `headline` and `primary` are copied byte-for-byte from `assignment.json`, verified by a
  field-equality check after writing. Pomme's `primary` strings retain their original HTML entities
  (`&quot;`, `&#064;`, `<br />`) exactly as cached; they were not decoded.
- No network, no API calls, no downloads, no image generation. Only the two required files were
  written.
