# Wave 3 - reviewer S044 report

Reviewed 2026-10-12. Slice: work/wave3/S044/assignment.json, 15 contact sheets, 20 tiles each.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings, full entries) | 3 |
| Rejected | 291 |
| Opened at full size | 13 |

Every code appears exactly once across entries and rejections (asserted at write time).

This is a thin slice. Of the 14 advertisers in it, **one** sells leggings as its own product
(Vuori, reaching me through a creator page), one more is a creator page linking to lululemon, and
the remaining twelve are wrong-entity name matches or sell something that is not apparel. The
largest single advertiser, TEN THOUSAND (117 of the 294 units, 40%), is a real athletic-apparel
brand whose entire window here is shorts, joggers, woven trousers and tops.

## Entries, per format

### 06 - Simple product carousel (1)

- **V1863 - Vuori** (listed as *April Buckles*) - 41 recorded days, live, started 2026-09-01 -
  media/strips/strip_lEgbowt1MorNfHWjxKTU.jpg
  Six cards, one navy high-rise legging with a white drawcord and a side stripe, shot front,
  three-quarter, jacket-on, flexing, seated and back-turned against the same studio drape. No
  overlaid text on any card. The cleanest 06 in the slice and my only strong candidate.

### 08 - Lifestyle (2 - one creative, two ad records)

- **V15223 - lululemon** (listed as *livnoakess*) - 4 recorded days, not live, started 2025-01-28 -
  media/strips/strip_zy1xilPeJOMN5ln8YZqB.jpg
- **V15224 - lululemon** (listed as *livnoakess*) - 4 recorded days, not live, started 2025-01-28 -
  media/strips/strip_FDkuT1WKmqvWfs5cHhUK.jpg

  Four phone-shot cards of one woman at an outdoor cafe table with a matcha, in black full-length
  leggings and a matching black zip jacket. The setting carries the ad. The two ad records share
  byte-identical card media (same sha256 filenames) - one creative, two placements. Do not count
  them as two references. **See judgement calls below.**

## Formats found zero of

Not found in reviewed sample: **01, 02, 03, 04, 05, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18,
19, 20** as primary over an eligible garment, and all of **21-28**.

That phrasing matters here, because several of those formats exist in this slice in textbook
construction - over the wrong garment or the wrong product entirely:

- **09 / 17 (PR, press)** - TEN THOUSAND runs a complete press set: Gear Patrol, The Strategist,
  Men's Health, Livestrong, GearMoose mastheads over product (V27263-V27270). Every one is over
  a short, a jogger or a tee.
- **13 (social proof)** - V27247 carries a Travel+Leisure pull-quote with a yellow GYM READY
  badge; it is a **shirt** ad.
- **10 (testimonial)** - V27235 is a long single-customer quote naming lululemon as the brand the
  reviewer left; it sits over the **Interval Short**.
- **15, 16, 18, 19, 28** - "2025 Best Training Shorts" (V27240), the Egg Protein vs Whey comparison
  (V0276), "$40 off three pack of Interval Shorts" (V27273), "30% off sitewide" (V27237), "Almost
  sold out / Back in stock" (V27246, V27250-V27258). All shorts or supplements.
- **25 (before and after)** - around 25 units from The Sculpted Body Contour Spa are split-frame
  before/after faces and torsos for a med-spa treatment.

None of those were carried through. Format quality never rescued the garment.

## Brand-verification catches

- **V1863** listed as April Buckles, provider category "Public figure". Verified **Vuori** - the
  link is vuoriclothing.com and the VUORI woven hem label is legible on the left leg at full size.
- **V5566** listed as Colton Arman, "Digital Creator". Also **Vuori**, men's best sellers - and
  rejected on the pixels: five cards of loose running shorts, bare legs.
- **V15223 / V15224** listed as livnoakess, "Profile". Verified **lululemon** by destination
  (lululemon.co.uk Define Jacket). No logo readable on the pixels.
- **V13935** listed as katana_hg, "Profile". Destination is a doubleclick redirect to adidas.pl.
  Rejected on the pixels: wide-leg woven track trousers in all three cards.
- **V0273** carries the provider category "Vitamins/supplements" with a product_category of
  "travel planning" and a Google Maps destination; the pixels are a French supplement shop's store
  photography. The metadata is noise either way.
- **Dr. Motion** is categorised "Clothing (Brand)" and does sell compression legwear - but every
  one of its eight units is a sock. Hosiery is not eligible.

## Judgement calls I want overruled if the verifier disagrees

1. **V15223 / V15224 (the two 08 Lifestyle entries).** The leggings are genuine, full length, and
   fill a large share of the lower frame in three of four cards - so on the pixels, which is what
   the brief says to judge on, they are eligible. But the hero garment of the outfit is the black
   zip jacket and the destination is the Define Jacket page. If the verifier holds that an ad whose
   subject garment is a jacket is not a leggings creative, move both to rejections. I would not
   argue.
2. **V27271 (TEN THOUSAND, "Black Camo Is Back").** At full size the model wears the camo Interval
   Short **over plain black full-length compression tights**, visible mid-thigh to ankle. Tights
   are eligible as a garment class, so this is the closest call in the slice. I rejected it because
   the named, coloured, advertised garment is the short and the tights are a generic under-layer
   with nothing about them in the pixels or the copy. If the rule is "any eligible garment visibly
   worn", this becomes an entry - most likely 05.
3. **FitEat.co (28 units).** All 28 carousels have every card image missing from the local cache;
   the strips render "missing" for every card. I rejected on the advertiser being a Polish
   diet-catering service (fiteat.co/diety, zamowienia.fiteat.co) rather than on pixels, because
   there are no pixels. If the media is ever recovered these 28 should be re-reviewed rather than
   trusted to my call.
4. **Legacy Fitness (13 units) and The Sculpted Body Contour Spa (70 units).** Models in both sets
   frequently wear leggings - V27961, V27962 and V27964 in particular are leggings-dominant frames.
   I rejected the whole of both because the advertiser sells a gym challenge and a med-spa
   treatment respectively; no garment is purchasable. Several Sculpted Body units additionally
   carry health and body-fat-reduction claims ("Non Surgical Lipo", "Reverse Aging", "$147
   facelift") that would have needed a claim_warning had any been carried through.

## Evidence language

days and live above are the provider's recorded run duration and status only - never spend, ROAS,
purchases or profit. Every candidate is a **longevity-based candidate**. Note that the one strong
entry (V1863) has only 41 recorded days, below the 60-day screening preference; it is offered on
format fit, not longevity. No review count, rating or endorsement appears on any eligible creative
in this slice, so there is nothing here that could be mistaken for a Celeste claim. Any figure
quoted inside a rejected competitor creative is that advertiser's own source claim.

## Method notes

Calibrated against references/frames/1290.jpg (05) and references/frames/1800.jpg (13) before
starting. Read all 15 contact sheets tile by tile, then opened at full size: both candidate
carousel strips plus individual cards (V1863 card 1 at 3072x4096, V15223 card 3, V15224 strip),
and the rejections where a thumbnail could not settle a hemline or an under-layer - V5566, V13935,
V27230, V27266, V27271, V27289, V27305, V27309, V27312, V27318. No network calls, no downloads,
no image generation. Only classifications.json and this file were written.
