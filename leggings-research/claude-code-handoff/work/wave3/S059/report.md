# Wave 3 — reviewer S059 report

Reviewed 2026-10-12. Slice: `work/wave3/S059/assignment.json`, 15 contact sheets, 294 visual units,
14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 (every tile on all 15 sheets) |
| Eligible (leggings) entries | 40 |
| Rejected (non-leggings / non-apparel) | 254 |
| Units opened at full size (own asset) | 32 |
| Further units judged from a byte-identical card set already opened | 61 |

Format mix of the 40 entries: **19 Special offer ×28**, **08 Lifestyle ×7**, **05 Product hero ×3**,
**09 PR/review ×2**.

Every eligible unit in this slice belongs to one of two advertisers: **Nimble Activewear** (39) and
**Vuori** (1, via an affiliate page). The other twelve advertisers sell nothing eligible.

## Advertiser triage

| Advertiser | Units | Outcome |
|---|---|---|
| WYR Wear | 111 | Reject — men's essentials (wyrwear.com): tees, henleys, hoodies, boxer briefs, chinos, 5" shorts. No leggings in any unit. |
| Nimble Activewear | 73 | 39 eligible, 34 rejected (bike shorts, wide-leg and no-iron trousers, knit shorts, jackets, bras). |
| TinyFetch | 43 | Reject — interactive dog toys and canine joint supplements. |
| JDU Athletics | 27 | Reject — speed/boxing jump ropes. |
| Gourdy's Pumpkin Run | 11 | Reject — virtual-race sign-ups, medals, lanyards. |
| Upbra | 11 | Reject — push-up/strapless bras, bikinis, nude shaping briefs. |
| Ox Sweat Sauna | 5 | Reject — portable wood-fired sauna tents. |
| Body Contour & Spa | 3 | Reject — body-contouring treatments and a training class. |
| Cassidy Rhodes | 3 | 1 eligible (V4801), 2 rejected — affiliate page for **Vuori**. |
| ActiveWellness | 2 | Reject — walking pads / treadmills (metadata says "Danish tableware"; it is neither). |
| Movemedical | 2 | Reject — B2B inventory software. |
| CurveShe | 1 | Reject — seamless tank top, frame crops at the waistband. |
| Lanaamoudii | 1 | Reject — affiliate page for **FIGS** medical scrubs. |
| Seamless SMSF | 1 | Reject — Australian superannuation audit services. |

## Best candidates per format

**05 Product-focused hero** — all three opened at full size; all Nimble Activewear.
- **V18196** (13 recorded days, ended) — single full-body of the black In Motion cropped flare pant
  against a bare concrete wall, one positioning line (`The flare petite girls have been waiting for`)
  and a `Shop Cropped Flare` link. Cleanest 05 construction in the slice.
  `media/862a7f25c8788d4abe4573b5b88ded1d97c6174479cba5533ad39d5aa3fd730b.png`
- **V18190** (15 days, ended) — same product as a two-panel split: knee-down close crop beside the
  full body. Useful as a hero variant that proves hem and flare at the same time.
- **V18198** (11 days, ended) — black full-length leggings on a seated pilates model, grey studio wall,
  one line of copy. Weakest of the three because the studio could be read as a setting (08).

**08 Lifestyle** — 7 entries, 2 distinct creatives.
- **V18174 / V18175** and their four re-runs (V18178, V18179, V18191, V18192) — cream flared yoga
  pants on a beach at dusk, two cards, zero overlay text. The whole persuasion is the place.
- **V4801** (41 days, **live**) — Vuori BlissBlend brown leggings on a creator, sunlit brick wall,
  two frames. Longest-running eligible unit in the slice.

**09 PR / review** — the one genuinely scarce find here.
- **V18186 / V18187** (17 and 16 days, ended) — Nimble's 4-card `Pilates instructor approved leggings`
  carousel: a cover card, then three quote cards each attributed by name **and role** to a different
  identified reviewer (Alex – Pilates instructor; Nia-Lydia – Pilates Instructor; Amy – Reformer
  Instructor), over leggings imagery on every card. Those endorsements are Nimble's own source claims.
  `media/strips/strip_odTQk0MFg7c0VytwdKhI.jpg`

**19 Special offer** — 28 entries, but only 8 distinct creatives (two art directions × four card counts).
- **V18202** (9 cards, product crops) and **V18210** (8 cards, lifestyle photos) are the two
  representatives worth keeping; the other 26 are re-runs of the same June-2024
  `SALE IS COMING / WEDNESDAY 12 JUNE – 7AM / Up to 50% off*` announcement.

## Formats found zero of

**not found in reviewed sample**: 01, 02, 03, 04, 06, 07, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20.
Closing-funnel approaches 21, 22, 23, 24, 25, 26, 27 likewise **not found in reviewed sample**; 28
appears only as a secondary tag on the 28 sale carousels, never as a primary.

Worth stating explicitly for the coordinator:
- **No 13 Social proof at all.** Not one eligible unit in this slice carries a review count, a star
  row with a number, a customer total, a "trusted by N" line or a trust badge on the pixels.
- **No 06 Simple product carousel.** Every eligible carousel is doing something else — a sale
  overlay, a quote per card, or a two-frame lifestyle shoot. None is a plain styles/colours/angles walk.
- **No 01 Features/benefits over leggings.** Nimble's benefit-callout creatives exist (V18168,
  V18173, V18193) but every one of them is over wide-leg trousers.

## Brand-verification catches

- **Cassidy Rhodes → Vuori.** All three units link to `vuoriclothing.com`. The product brand is Vuori;
  "Cassidy Rhodes" is a creator/affiliate page. Recorded as `brand_verified: "Vuori"`.
- **Lanaamoudii → FIGS.** The single unit links to `wearfigs.com/collections/purple-pulse-scrubs-womens`.
  Medical scrubs, rejected on the garment regardless.
- **ActiveWellness** carries `product_category: "Danish tableware"`; the pixels are walking pads and
  treadmills. The metadata is wrong in both directions.
- **WYR Wear** units are tagged `women's clothing` on seven records (V31183, V31189–V31191, V31218,
  V31219). Every one is men's tees or men's sale creative. Category metadata is unreliable here.

## Headline-vs-pixels traps caught (the rule-one cases)

- **V4799 / V4800 (Vuori).** Every card's own headline reads
  `Daily Collection: Women's Leggings, Sports Bras & More` — and all four cards are **mid-thigh bike
  shorts**. Rejected.
- **V18167 / V18195 (Nimble).** Destination is a comparison guide; the cards say
  `Find your perfect Bike Short`. Rejected — and note that the sibling creative V18186 links to
  `/collections/leggings` and *is* leggings, so the link path alone decides nothing either.
- **V18225 (Nimble).** A perfect **format 17** construction: `marie claire` masthead, rule, pull-quote,
  brand mark. The garment underneath is a **sports bra**, with only a waistband visible below the frame.
  Rejected on the garment, exactly as the brief's Cellumove / Girlfriend Collective cases require.
- **V18188 (Nimble).** Copy is all stretch-and-comfort language (`Crease-free`, `Soft, breathable
  fabric`); the pixels are loose straight-leg travel trousers with hand pockets.

## Judgement calls I want overruled if the coordinator disagrees

1. **The 28 "SALE IS COMING" carousels are mixed-range.** I marked them eligible because specific
   named cards show full-length leggings (black, taupe and ochre crops in one art direction; white,
   rust-flare and charcoal on models in the other), but each carousel also sells bras, a shirt, knit
   shorts and bike shorts. If the standard is "leggings must be the subject", all 28 move to
   rejections and my eligible count drops from 40 to 12. They are also only 8 distinct creatives
   behind 28 units, so they add little to a format library either way.
2. **V18182 — rejected, arguably eligible.** Nimble's overhead group running shot. At least one model
   is in full-length black legwear, but it is foreshortened, and the garments that read clearly are a
   tennis dress and running shorts. I rejected it as a mixed-range activewear ad. V18181 is the same
   campaign and the same call.
3. **V18198 — 05 vs 08.** The pilates studio is spare enough that I read it as a backdrop, not a
   scene. A reviewer who weights the mat and the ball could reasonably call it 08.
4. **V18186 / V18187 — 09 vs 10.** Three different named instructors across three cards, so no single
   customer drives it; the role attribution is what makes them reviewers rather than anonymous
   customers. If the coordinator treats paying customers who happen to be instructors as customers,
   this becomes 10. It is **not** 13 under either reading — there is no aggregate anywhere on the pixels.
5. **The beach flare pants (6 units).** Cream, high-rise, fitted to the knee, slight flare to a
   cropped ankle. I read them as flared yoga pants, which the brief lists as eligible. If they are
   judged a loose linen trouser, all 6 move to rejections.

## Evidence language

`days` / `live` / `started` in `classifications.json` are the provider's recorded run duration, live
flag and first-seen date and nothing more. Everything here is labelled **longevity-based candidate**;
none of it evidences spend, ROAS, purchases or profit. The `Pilates instructor approved` endorsement,
the `marie claire` quote and the `Up to 50% off*` terms are the respective advertisers' own source
claims — not verified facts, and not claims Celeste may repeat. No `claim_warning` was raised: no
eligible unit in this slice carries a health, medical or drug-comparison claim. (TinyFetch's IVDD and
joint-supplement creatives do carry veterinary claims, but every one of them was rejected as a pet
product before that mattered.)

## Method notes

- No network, no API calls, no downloads, no image generation. Everything read from local disk.
- `headline` and `primary` are copied byte-for-byte from `assignment.json`; empty strings and nulls
  are preserved as they appear there. Carousel card copy was never merged into the parent fields.
- Carousel strips collapse byte-identical cards, so `cards_shown` can be lower than `cards_total`;
  each entry's `why` states how many cards I actually saw.
- `reviewed_full_size` is true only for units whose own asset I opened. Where a unit shares a
  byte-identical card set with one I did open, `full_size_note` names that sibling.
