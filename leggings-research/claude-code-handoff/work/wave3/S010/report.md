# Wave 3 — reviewer S010 report

Reviewed 2026-10-12. Slice: `work/wave3/S010/assignment.json`, 15 contact sheets.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings, full entries) | 9 |
| Rejected (non-leggings) | 286 |
| Opened at full size | 17 (9 entries + 8 rejections re-checked) |

Every unit appears exactly once across `entries` and `rejections` (asserted in the builder).

Format distribution of the 9 entries: **06** x4, **01** x3, **08** x2.

Verified brands behind the 9 entries: **Born Nouli** (3), **Peachy gymwear / peachywear.shop** (5), **Fanka** (1).
Three distinct leggings brands in a 295-unit slice.

## Why this slice is 97% rejections

The slice is 14 advertisers and only three of them sell leggings. The volume sits in
advertisers whose creative is full of women in leggings but whose **product is not a legging**:

- **Bootybyjacks - 62 units.** Every ad sells a glute-training program (Ultimate Glutes 6 Week,
  Limitless Glutes 20-Week, 30 Day Reset, Team Shred, BBJ memberships); destinations are
  `bootybyjacks.com/ultimateglutes`, `/limitless`, `/reset`. The models wear leggings in nearly
  every frame, and the before/after carousels are swimwear. No garment is for sale.
- **Peach Perfect - 152 units.** A supplements brand (Peachbiotic probiotic, magnesium
  bisglycinate, inositol/PCOS multivitamin, creatine, glute gummies), mostly Serbian-language.
  The name and the "booty builder / glute" language read like activewear; the pixels are always a
  tub of powder or capsules. Several creatives crop a torso in grey leggings for a bloating
  before/after - still a supplement ad.
- **Pilates Project - 17 units**, class-app subscription. **Legacy Personal Training - 29 units**,
  a Scottsdale gym service. **Industrial Athletic - 7 units**, commercial gym equipment.
- Wrong-entity name matches: **Move Shoot Move Rotator** (11 units, astrophotography star
  trackers), **NoBull Marketing** (1 unit, a law-firm lead-gen agency - not NOBULL apparel),
  **huskyboykuma** (1 unit, dog photos promoting PeachSkinSheets bed sheets),
  **Barbara Kristoffersen** (1 unit, striped pyjama sets and luggage).

## Best candidate per format found

### 01 Features / benefits - 3 found
- **V20544 - Peachy gymwear - `media/08590443a1c41e12993752fcd3a0fa9150afd7c508b1621ca54e6f2b6352d8d1.jpg`** -
  best in slice. Three leader lines from the garment to `high waisted V-waistband`,
  `wrinkle for push up effect`, `contouring line`, under a `GLUTE CONTOUR / PUSH UP LEGGINGS`
  lockup. Clean, scannable, and every callout points at a part you can actually see.
- **V4083 - Born Nouli** - four struck-through failure modes (`See Through`, `Camel Tue` [sic],
  `Sweat Marks`, `Sliding Down`) with an arrow back to the hip of a full-length pocket legging.
  A benefit list written as negations; 62 recorded days.
- **V4084 - Born Nouli** - three icon pills under `Why Born Nouli?` plus an `AS SEEN IN` masthead
  footer. Weakest of the three as a pure 01 (see judgement calls).

### 06 Simple product carousel - 4 found
- **V20542 - Peachy gymwear - `media/strips/strip_Y2HbyQ4mgWR1fHNqwGV0.jpg`** - best in slice.
  3 cards: rear hip crop, 3/4 turn, full-length standing view of one pale-pink seamless legging.
  No text, no offer, pure fit photography across angles.
  **V20543** and **V20545** are byte-identical re-runs of the same three cards (duplicate group
  `peachy-pink-pool-3card`); they are separate ad records but one creative - do not count them as
  three independent references.
- **V4085 - Born Nouli** - 10 cards, studio product shots across styles and colourways on plain
  grey/white. Useful as a range carousel, but the lead card is a testimonial and five of ten cards
  are non-legging items (jacket, loungewear, joggers, bras), so it is a weaker 06 than V20542.

### 08 Lifestyle - 2 found
- **V29475 - Fanka (creator page "Vanessa Oandasan Singh") - `media/strips/strip_M3IX6L0Dy82Nd52kxikT.jpg`** -
  best in slice and the longest recorded run in the whole slice at **367 days**. 4 untouched
  creator cards: rust 7/8 side-pocket leggings at an outdoor court, her child on her back in two
  of them. No overlay text anywhere.
- **V20541 - Peachy gymwear** - two models on the steps of an ornate stone mansion, no on-image
  text. Location-led, but posed rather than lived, so a softer 08 than V29475.

## Formats found zero of - `not found in reviewed sample`

02 Benefits (Notes) / 03 Ingredients / 04 VIP list / 05 Product-focused hero /
07 Product drop / 09 PR / review / 10 Review / testimonial (as a primary) /
11 Samples / trial / welcome kit / 12 Google screenshot / 13 Social proof (as a primary) /
14 Combination / 15 #1 best seller / 16 Product comparison / 17 Press / magazine (as a primary) /
18 Bundles / 19 Special offer / 20 Gift / 21 Founder story / 22 Viral-style UGC (as a primary) /
23 Problem / solution (as a primary) / 24 Value-based education / 25 Before & after /
26 Product demos / 27 Still interested? / reminder / 28 Urgency.

Worth stating plainly: formats 13, 15, 16, 19, 25 and 27 are all **abundant in this slice over the
wrong product**. Peach Perfect alone supplies textbook 16 comparisons (`THEM vs OURS`), 13 social
proof (`50.000+ zena je odabralo PEACHBIOTIC`, `Prodato vise od 1.2 miliona kapsula`), 15 bestseller
flags, 19 `BUY 2 GET 1`, and 25 before/after. Bootybyjacks supplies more 16 (`THEM vs US`),
13 (`100,000+ Women Transformed`), 19 (`30-60% OFF`), 25 and 28 (`FINAL DAYS`). None of it is a
leggings creative, so none of it is recorded as an entry. If a later wave wants structural
references for those formats, this slice holds them - but they cannot be cited as leggings evidence.

## Brand-verification catches

1. **monicafarfan999 -> Zasuwa Sportswear, and both units rejected on the garment.** The rear-view
   carousel cards (V16547) look exactly like a white ribbed legging with a branded waistband. The
   **front-facing card 7, opened at full size, shows one continuous garment** running from the halter
   neckline through waist cut-outs into the legs - a sleeveless unitard, which the destination
   (`zasuwasportswear.com/collections/sleevesless-jumpsuits`) confirms. V16548 is the same garment in
   turquoise. **This is the single call in my slice most likely to be got wrong from a thumbnail.**
2. **"Vanessa Oandasan Singh" is a creator page, not a brand.** V29475 is a **Fanka** ad
   (`fanka.com/products/body-sculpt-side-pocket-7-8-leggings`, `utm_campaign=vanessaoandasansingh`,
   copy credits `@fankaofficial`). Recorded under Fanka.
3. **"NoBull Marketing" is not NOBULL.** It is Ronnie Deaver's B2B legal-marketing agency selling
   law-firm lead generation. Pure name collision with the apparel brand.
4. **"Peach Perfect" is not an activewear brand.** Despite the name, the "booty builder" product
   line and leggings-clad models, it is a supplements company.
5. **"huskyboykuma" -> PeachSkinSheets.** Dog photos, bed sheets, another "peach" collision.
6. **"Peachy gymwear" -> peachywear.shop** - a real, separate legging brand, not to be merged with
   Peach Perfect despite the near-identical name and the peach logo in both.

## Judgement calls I would accept being overruled

- **V20544 -> 01 or 03?** I filed 01 with 03 secondary. The callouts name garment *components* and
  the role of each (`wrinkle` -> `for push up effect`), which is structurally the 03 "ingredients"
  pattern applied to apparel; no fabric or fibre is named anywhere, which is the usual 03 anchor.
  I chose 01 because the guide's own 01-for-leggings note is literally "a leggings hero with
  verified waistband, pocket and fabric benefits called out around it". **If the integrator needs
  a 03 reference, this is the strongest candidate in my slice and I would not defend 01 hard.**
- **V4084 -> 01, 17 or 14?** The `AS SEEN IN VOGUE / London Evening Standard / marie claire /
  STYLIST` band is a full-width footer across the bottom of the frame. I ruled it a supporting
  device under a dominant benefit-pill list and filed 01 / secondary-17. A reviewer who weighs the
  masthead band as co-equal would file **14 Combination (01 + 17)**; that reading is defensible.
  I would not accept a straight **17** - no publication quote, no editorial layout, and the
  mastheads are not the centrepiece.
- **V4085 -> 06 or 10?** Card 1 is a strong standalone testimonial with an aggregate review badge,
  and if this unit is judged on its hook rather than its sequence it is 10 with 13. I applied the
  brief's instruction to judge the whole sequence: 9 of 10 cards are plain product photography.
- **V20543 / V20545 as separate entries.** Byte-identical media to V20542. Kept as separate units
  because the brief says record every unit exactly once, but they must be deduplicated before any
  "N distinct references" count.

## Evidence limitations

- `days` / `live` / `started` are the provider's recorded run duration and status only. Every entry
  is labelled **longevity-based candidate**. Nothing here establishes spend, ROAS, purchases or CPA.
- Every review count, star rating, customer total and publication masthead inside these creatives is
  **that advertiser's own source claim** - Born Nouli's `10'000+ 5-star REVIEWS` and `AS SEEN IN`
  mastheads, Peachy gymwear's `push up effect` / `GLUTE CONTOUR` shaping claims, Fanka's copy claim
  of `firm support to essential muscle groups in the legs, knees, hips, and tummy`. None is verified
  and none may be restated as a Celeste claim. All are carried in `claim_warning`.
- **Health/medical claims:** none in the 9 entries, with one borderline - V29475's *copy* (not its
  pixels) makes a physical-support claim about knees, hips and tummy, flagged in `claim_warning`.
  Heavy medical and hormonal claim territory (PCOS symptoms, facial hair growth, cortisol, serotonin,
  perimenopause, chronic constipation) runs right through the 152 rejected Peach Perfect units; none
  of it entered the library because none of it is a leggings creative.
- Carousels were judged from the derived filmstrip plus full-size opens of the decisive cards; card
  copy (`headline_raw` / `description_raw` / `link_description_raw` / `title_raw` / `cta_text_raw`)
  was read from `assignment.json` and never merged into the parent ad's `headline` / `primary`.
  Parent `headline` and `primary` are copied byte-for-byte from `assignment.json` (verified
  programmatically; 0 mismatches), with empty strings normalised to `null`.
