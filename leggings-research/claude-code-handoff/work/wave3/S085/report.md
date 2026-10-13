# Wave 3 - reviewer S085 report

Reviewed 2026-10-12. Slice: `work/wave3/S085/assignment.json`, 15 contact sheets, 294 visual units.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings entries) | **16** |
| Rejected (non-leggings) | **278** |
| Units opened at full size | 14 |
| Distinct advertiser pages in slice | 14 |
| Distinct verified leggings brands found | **4** (Fanka, Old Navy, ICANIWILL/ICIW, Reflect Gymwear) |
| Distinct leggings *creatives* behind the 16 entries | **5** (10 of the 16 are one Old Navy creative; 3 are one Fanka creative) |

The slice was heavily weighted toward advertisers with no leggings in their window:
TRX Training 95 units, Lively Cycle 81, Bamboo Basics 54, Miami Booty Club 21, Curve Lab 14.
Those five brands alone account for 265 of the 278 rejections.

## Format coverage

| Format | Count | Units |
|---|---|---|
| 05 Product-focused hero | 2 | V22427, V22428 |
| 06 Simple product carousel | 3 | V11226, V11227, V11228 (one creative) |
| 08 Lifestyle | 11 | V16155; V16161-V16170 (one creative) |

**Not found in reviewed sample:** 01, 02, 03, 04, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18,
19, 20, and every closing-funnel approach (21-28) as a *primary* format on a leggings creative.

That is a real zero, not a sampling shortfall. Formats 01, 03, 13, 15, 19 and 25 all appear
repeatedly in this slice - but always over the wrong garment or the wrong product:

- **03 Ingredients:** V2736 and V2741 (Bamboo Basics) are near-perfect composition callouts -
  "48% Circular Made Fiber", "Naadloos voor ultiem comfort" with leader lines - over **women's
  briefs and a thong**.
- **13 Social proof:** V15193/V15194 (Lively Cycle) carry "The #1 App in Cycle Tips", a 5-star
  laurel and "300.000+ Happy Users"; V15204 claims "2.5M+ women trust Lively". All over a **phone
  mockup for a period-tracking app**.
- **15 #1 best seller:** V2735 (Bamboo Basics) reads "Bestseller bh" over **three bras**.
- **25 Before & after:** V16265, V16269, V16277, V16282 (Miami Booty Club) are textbook Day 1 /
  Day 30 / Day 60 panels - over **a supplement capsule bottle and rendered buttocks**.
- **02 Benefits (Notes):** V15197 and V15203/V15207 (Lively Cycle) are genuine iPhone Notes
  screens, complete with the Notes chrome and a handwritten arrow. For a **period app**.
- **19 Special offer / 28 Urgency:** dozens across Miami Booty Club and TRX ("60% OFF TODAY ONLY",
  "48 HOURS LEFT", "10% OFF YOUR ENTIRE ORDER") - supplements and gym equipment.

I classified none of these, per rule two.

## Best candidate per format found

### 05 Product-focused hero

- **V22427 - Reflect Gymwear, 136 recorded days** -
  `media/a1d1758c2e6a6fae97a6ef1523c6b4051b2ab9bfc8eb9ecd2ac01061f718ff98.jpg`
  The single cleanest 05 in the slice. Olive-green high-rise leggings fill the frame on a plain
  white sweep, model cropped waist-to-shoes, **zero text on the image** - only the small teal
  Reflect triangle on the hip. Waistband panel, inner-thigh seam and full-length hem all legible.
- **V22428 - Reflect Gymwear, 115 recorded days** -
  `media/32ea979c670355b3a4b631176fcdad3b08eb329972756ef9cb98cbb678c0bf11.jpg`
  Dark-studio counterpart: black bra and leggings lit so the iridescent logo glows. Medium
  confidence only because the legging hem is outside the crop.

### 06 Simple product carousel

- **V11226 - Fanka (page listed as "Funke"), 369 recorded days, 6 cards** -
  `media/strips/strip_mpdMZzszOfF00lthUYB9.jpg`
  One magenta bra-tank + 7/8 side-pocket legging set at six angles in one location, no text on any
  card. The only genuine multi-angle apparel carousel in the slice.

### 08 Lifestyle

- **V16161 - Old Navy (page listed as "Marisa Menist LLC"), 10 recorded days, 8 cards** -
  `media/strips/strip_cZrGBY7sJNHf2t4h5APv.jpg`
  Creator-shot NYC street and in-store sequence; flare yoga pants on card 1, black leggings on
  card 4, an "OLD NAVY SPORT" product table on card 5. Short recorded run (10 days).
- **V16155 - ICANIWILL/ICIW (page listed as "mariendmba"), 161 recorded days, 6 cards** -
  `media/strips/strip_5Fz6qRaM5ruy64dYpD1U.jpg`
  Commercial-gym editorial portraits; the longest-running leggings lifestyle creative here.

## Brand-verification catches

Every one of the four leggings brands I found was advertised under a **different page name** than
the brand being sold. None of them could have been identified from the `brand` field:

| Listed advertiser | Actually advertising | Evidence |
|---|---|---|
| `Funke` | **Fanka** (fanka.com) | destination host; `@fankaofficial` and a `Funke12` affiliate code in the primary text |
| `Marisa Menist LLC` | **Old Navy** (oldnavy.gap.com) | destination host; card headlines "Women's Activewear & Workout Clothes \| Old Navy"; "OLD NAVY SPORT" legible on the sweatshirt and the in-store table in the pixels |
| `mariendmba` | **ICANIWILL / ICIW** (icaniwill.be) | destination host; card headlines "ICIW Sportswear"; ICIW wordmark on bra, legging thigh and bottle |
| `emily.hns` | **icebreaker** (na.icebreaker.com) | destination host and card headlines - rejected on garment, not brand |
| `Sunday Scaries` | **Nike** (nike.com/w/nike-studio-fleece) | destination host and card headlines - rejected on garment |

Wrong-entity name matches rejected after looking: **Curve Lab** (children's wooden furniture, 14
units - nothing to do with activewear), **Miami Booty Club** (a supplement brand, "Peachy Me", 21
units), **Sunday Scaries** (page name is a CBD brand; the creative is a Nike fleece carousel).

## Judgement calls I want overruled if the reviewer disagrees

1. **V11226 / V11227 / V11228 - 06 vs 08.** I called these 06 because six cards show one product
   at six angles in one unchanging location with no text. An equally good reading is 08: the
   location is a real home conservatory with a mat and dumbbells and the model is mid-exercise.
   If 06 is meant strictly as the clean-background execution the lesson shows (Future Kind), move
   these to 08 and this slice contributes **zero** 06s.

2. **V2722-V2726 - Bamboo Basics 8-card SUMMER SALE, rejected.** Card 3 of 8 is unmistakably a
   woman in a black full-length legging (the card metadata names it "Claire legging"); I opened
   the strip at full size to confirm. I still rejected all five units: the other seven cards are
   briefs, boxers, a brief, a singlet, a bra and a tee, and the sequence is a range sale, not a
   leggings creative. If the standard is "any leggings card anywhere qualifies", these five become
   format 19 entries. I think that would pollute the library, but it is a line call and I am
   flagging it rather than hiding it.

3. **V16155 - ICIW, mixed-garment carousel.** Four of six cards show leggings; card 5 shows loose
   trousers and card 6 a water bottle. I kept it as a leggings entry because the leggings are the
   garment worn through the majority of the sequence, but it is less clean than the others.

4. **V22428 - hem outside the crop.** The frame cuts off below the knee. The rise, waistband and
   fit are unambiguously a legging and not a short, but I cannot see the hem, so I set confidence
   to medium rather than high.

5. **Nine Old Navy duplicates.** V16162-V16170 carry byte-identical card media to V16161 (same
   SHA-256 filenames, same destination URL) under nine further ad IDs. Per "keep everything" I
   recorded all ten as full entries with a shared `dup_group`, and marked `reviewed_full_size`
   true only on V16161 - the one I actually opened. Same pattern for V11227/V11228 against
   V11226, except that those three have distinct strip files, so I opened all three.

## Evidence limits

- `days` and `live` are the provider's recorded run duration and status only. Every entry is
  labelled **longevity-based candidate**. Nothing here establishes spend, ROAS, purchases or profit.
- The three Fanka units carry a `claim_warning`: the destination URL slug makes compression /
  cellulite / spider-vein / postpartum-recovery / knee-support claims, and the primary text claims
  the garment is "hugging and firming". Those are **that advertiser's own source claims**, absent
  from the pixels, and are not claims Celeste may make.
- The Miami Booty Club rejections ("Natural BBL in 1 month", "Bigger booty in 30 days or your
  money back", before/after buttocks panels) are flagged here for the record even though they are
  rejections: that material is health- and body-claim heavy and should not be treated as a
  structural reference for a leggings ad.
- Recorded durations in this slice skew short on the eligible set: Fanka 366-369 days, ICIW 161,
  Reflect Gymwear 136 and 115, but Old Navy only 3-10 days. All eligible entries are recorded as
  not live.
