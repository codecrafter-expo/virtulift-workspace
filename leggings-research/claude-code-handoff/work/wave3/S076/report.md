# Wave 3 reviewer S076 - report

Reviewed 2026-10-12. Slice `work/wave3/S076/assignment.json`, 15 contact sheets, 294 visual units,
14 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 12 |
| Rejected | 282 |
| Opened at full size | 43 |

Every unit appears exactly once across `entries` and `rejections`.

Format distribution of the 12 entries: **05** x8, **19** x2, **06** x1, **08** x1.

Where several units share one identical creative (same card images, byte-identical local files), the
creative was opened once at full size and every unit in that group is marked `reviewed_full_size: true`.
The groups are: V21448/V21450/V21452/V21453/V21454 and V21449/V21451/V21455 (two crops of one shot),
V8580/V8581, V8582-V8585, V8607-V8611, V10268-V10270.

## This slice is overwhelmingly off-category

Three advertisers account for 231 of 294 units and none of them sells leggings:

- **The Flex Company** (99 units) - menstrual discs, cups, pads. Textbook examples of 13, 16, 10 and 19
  sit here, over a period disc. Three units (V27525-V27527) show a model in leggings doing a movement
  pose, but the advertised product is the disc box occupying the centre of the frame; rejected.
- **Novels Lover** (55 units) - a romance-fiction reading app (GoodNovel watermark). AI story
  illustrations, not apparel.
- **Everlane** (77 units) - a real apparel brand with essentially no leggings in this window: denim,
  sweaters, dresses, underwear, boots, linen, tailoring. Exactly one unit of 77 contains a legging.

## Best candidate per format

- **05 Product-focused hero - V21448** (NikeSKIMS, 64 recorded days, live, started 2026-08-09).
  Full-length mauve leggings and matching bra against a bare concrete wall, zero on-image text; the
  garment is the entire message. V21449 is the same shot in a 9:16 crop and is the better vertical cut.
- **06 Simple product carousel - V8589** (Everlane). Five cards, one straightforward product photo each:
  The Cardigan / The Underwear / The Legging / The T-Shirt / brand endcard. Clean 06 construction, but
  leggings are only card 3 of 5.
- **19 Special offer - V5196** (Chiara Wear). Black ruched-waist leggings hero on the left, a full-height
  -20% on the right; the cleanest discount-led leggings creative in the slice.
- **08 Lifestyle - V7858** (duoFIT Maternity Activewear). Only lifestyle leggings frame found, and a weak
  one - see judgement calls.

## Formats found zero of - `not found in reviewed sample`

01, 02, 03, 04, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, and closing-funnel 21, 22, 23, 24, 25,
26, 27. (28 appears once, only as a secondary tag on V5196.)

This is worth stating plainly for the aggregator: **no format-13 social-proof leggings creative exists in
this slice**, and no 01 features/benefits leggings creative either. The slice's abundant 13/16/10/19
constructions are all over menstrual-care products.

## Brand-verification catches

1. **"Priscilla Ricart" is not the brand.** All 8 units on that advertiser page (V21448-V21455) point to
   `skims.com/collections/nikeskims` and every carousel card carries the title/headline `NikeSKIMS`. The
   listed name is a person's page. Recorded as **NikeSKIMS (SKIMS)**, with the caveat that the pixels
   carry *no* logo - the brand is metadata-derived, not pixel-derived.
2. **"fitnessby_al" is Oner Active.** V10268-V10270 point to `uk.oneractive.com` with card title
   `Oner Active`. Rejected anyway: all three cards are purple **mid-thigh bike shorts**, not leggings -
   a real activewear brand with no eligible garment in its window, the Cellumove pattern.
3. **"LITB Activewear"** (V15127) is LightInTheBox and the creative is a Nightmare Before Christmas
   advent calendar. Category name, no activewear.
4. **"Peach Pit"** is the band, not an apparel label - a tour poster and a merch carousel.
5. **"Bike Athletic"** is a jockstrap/underwear brand, not cycling apparel.
6. **"FIT"** is a Brazilian womenswear label (fitloja.com.br) - dresses and resortwear, not fitness.
7. **"Sport"** (V26141) is an Arabic-language sneaker reseller.

## Traps checked and cleared

- Everlane **"The Dream Pant"** (V8568) reads legging-adjacent in copy and thumbnail. At full size it is a
  loose tapered trouser with an elastic waist, side pockets and a pressed crease. Rejected.
- Everlane **Gifts Under $100** carousels (V8582-V8585) have a card that thumbnails as black leggings. At
  full size it is black tailored trousers with belt loops. Rejected.
- **PROGRESS** V21519 card 3 shows black tights under jackets; the carousel is a jacket and bike-kit sale
  and card 4's female model is in loose MTB shorts. Rejected.

## Judgement calls I would like overruled if the verifier disagrees

1. **V21521 (PROGRESS, 19)** - kept. The female model is in genuine full-length black athletic tights and
   they are the only full-leg garment in the frame, but this is a range-wide "functional clothing at
   super prices" sale, not a leggings ad. Confidence set to **low**. If the standard is "the ad must be
   selling leggings", drop it.
2. **V7858 (duoFIT, 08)** - kept. Black maternity leggings are unambiguous from hip to knee, but the
   slogan tank is the dominant garment and the only element carrying text, and the leggings are cropped
   at the knee. Confidence **low**.
3. **V8589 (Everlane, 06)** - kept. A real 06 construction and a real legging card, but leggings are 1 of
   4 product cards. Useful as a *format* reference, not as a leggings hero. Confidence **medium**.
4. **V5196 secondary tag 28** - the boxed ONLY 1.09 is my reading of a Polish D.MM date, i.e. a one-day
   constraint. If that reading is wrong, drop the 28 and keep 19 alone. I did **not** put this forward as
   a format-28 scarce candidate, because 28 is only a secondary tag here.
5. **The eight NikeSKIMS units are one creative in two crops.** They are recorded as eight separate
   entries because each is a distinct unit with its own id, dates and run status, with the duplicate
   grouping spelled out in each `why`. They must not be counted as eight distinct 05 references, and the
   brand repeats across all eight.

## Evidence limits

`days` / `live` / `started` are the provider's recorded run duration and status only - never spend, ROAS,
purchases or profit. Everything here is labelled **longevity-based candidate**. No review count, rating,
customer total or endorsement appears on any of the 12 eligible creatives, so there is nothing in this
slice that could be mistaken for a transferable claim. `claim_warning` is null on all 12 entries; the
health and body-safety claims in this slice (lead/arsenic/PFAS/TSS, pH) are all on rejected
menstrual-care creatives.

No network calls, downloads or image generation were performed. Only
`work/wave3/S076/classifications.json` and this file were written.
