# Wave 3 - reviewer S047 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S047/assignment.json`, 15 contact sheets (`sheets/sheet-01.jpg` ... `sheet-15.jpg`).

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 29 |
| Rejected | 265 |
| Opened at full size | 49 (29 entries + 20 rejections that needed the pixels) |
| Brands in slice | 14 |
| Brands contributing an entry | 1 (Thrivin) |

Every unit appears exactly once across `entries` and `rejections` (asserted in the builder).

## What is actually in this slice

Thirteen of the fourteen advertisers sell no leggings at all. The slice is dominated by three
non-apparel advertisers - **BetterMe Men** (114 units, men's calisthenics / fasting app),
**K9 Vitality** (71, dog supplements) and **Flat Tummy Co** (27, weight-loss supplements) - plus
**Barrett-Jackson** (11, collector-car auctions), **Movena** (11, Dutch men's outerwear, joggers
and slippers), **Liftmas Tree** (5, novelty Christmas sweatshirts), **Activecadgetsco** (3,
plantar-fasciitis night splints), **Brazilian Booty Co** (3, resistance bands and boxing gloves),
**YogaEssential** (3, an Italian aerial-yoga studio), **Ascot Road** (1, an Old Navy affiliate),
**kelanie__** (1, a Feelingirl bra affiliate), **contour Skins** (1, a *recruitment* post from a
ski-touring equipment maker) and **SAGA Fitness** (1, blood-flow-restriction cuffs).

All 42 leggings-relevant units come from one brand, **Thrivin**; 29 of those 42 survived.

## Format coverage

| Format | Count | Best candidate | One-line reason |
|---|---|---|---|
| 01 Features / benefits | 1 | **V28093** | Three product views, each captioned with its own benefit - Enhanced Shape / Longer Leg Illusion / Defined Waist. |
| 05 Product-focused hero | 7 | **V28108** | Clean studio triptych of black high-waist leggings over a sixteen-colourway fan; the discount flag is small and the garment carries the image. |
| | | **V28120** (runner-up) | Plain grey sweep, model in cream leggings, two labelled cutouts, one short claim - nothing competes with the product. |
| 07 Product drop | 11 | **V28125** | "New Colors Now Live" over three clean full-length colourway renders - the purest launch construction in the set. |
| 16 Product comparison | 1 | **V28110** | Pink THRIVIN panel (3 ticks) against a grey OTHER BRANDS panel (3 crosses), the same garment shot the same way in both columns. |
| 19 Special offer | 9 | **V28099** | CLEARANCE SALE / FINAL HOURS! over a red UP TO 80% OFF block filling the bottom third. |
| | | **V28096** (runner-up) | BUY 2 GET 1 FREE across the bottom quarter in the largest type on the image. |

**Not found in reviewed sample:** 02 Benefits (Notes), 03 Ingredients, 04 VIP list, 06 Simple
product carousel, 08 Lifestyle (as a primary), 09 PR / review, 10 Review / testimonial, 11 Samples
/ trial / welcome kit, 12 Google screenshot, 13 Social proof, 14 Combination, 15 #1 best seller,
17 Press / magazine, 18 Bundles, 20 Gift, and closing-funnel primaries 21, 23, 24, 25, 26, 27.
Secondary tags used: 05, 07, 08, 19, 28.

No carousel in this slice was eligible. All leggings-adjacent carousel units belonged to
non-leggings advertisers (Ascot Road, kelanie__, YogaEssential, BetterMe Men, K9 Vitality, Liftmas
Tree, Movena), so **06 has no evidence here** - every carousel was read card by card before
rejection and the card count is recorded in the rejection reason.

## Brand-verification catches

- **Thrivin Gym** (listed) is **Thrivin** on the pixels - the wordmark reads `THRIVIN` on every
  creative and on the product waistbands. The ads split across three destination hosts:
  `thrivin.com`, `uk.thrivin.com` and `thrivin-gymwear.com`. Treat these as one brand, not three.
- **Ascot Road** is a blogger page; the carousel and its destination (`oldnavy.gap.com`) promote
  **Old Navy**, not Ascot Road. Rejected on the garments, but the brand attribution would have
  been wrong either way.
- **kelanie__** is a personal profile; all four cards and the destination (`feelingirl.com`)
  promote a **Feelingirl** minimizer bra.
- **contour Skins** is a ski-touring equipment maker and the unit is a **job advertisement**, not
  a product ad at all.
- **Brazilian Booty Co** reads as an activewear name; the products are resistance bands, boxing
  gloves and ankle weights.
- Nothing in this slice was a leggings ad hiding behind a non-apparel brand name. The traps all
  ran the other way - apparel-sounding names selling equipment, supplements or classes.

## The format-13 trap, found again

**V28132** (Thrivin, 135 recorded days) carries the cleanest aggregate social-proof lockup in the
whole slice - `4.8 (5 stars) Rated By 300,000+ Women` on a white pill, under `SOLD OUT. AGAIN. AND
AGAIN.` and an `UP TO 50% OFF TODAY` flag. The eight garments above it are **long-sleeve zip
jackets**. Rejected. Same failure mode as the Cellumove / Girlfriend Collective / Aerie cases: a
textbook 13 construction over the wrong garment.

Related: **V28109** names and shows the *Elevate Sculpting Seamless Jacket* with its colour
swatches; the model's burgundy leggings are worn, not sold. Rejected.

Also worth flagging for whoever assembles the 19 set: **V28119** is a Routine-collection offer ad
whose model *and* product cutout are lilac **bike shorts**, and **V28096 / V28129 / V28131 /
V28134** each mix leggings and bike shorts in one frame. The leggings evidence for those four is
recorded per unit so the mix is auditable.

## Judgement calls I would like overruled if the verifier disagrees

1. **Indeterminate hemlines (3 units rejected, not entered).** V28104 (cropped ghost form on
   marshmallows), V28111 (garment folded in a gift box) and V28112 (garments inside carrier bags)
   are Thrivin creatives where the waistband and seat are visible but **no hemline or leg is**. I
   rejected rather than claim leggings I cannot see. If brand-line inference is allowed, these
   become 19 / 07 / 07 respectively.
2. **Text-only cards (2 units rejected).** V28103 and V28105 are pure typographic clearance cards
   with no garment at all. Rejected under "the pixels decide". If text-only brand cards should be
   retained as format 19 with `leggings: false`, these two move.
3. **V4288 (Brazilian Booty Co).** The dominant left half is a close-up of a woman in grey
   honeycomb leggings - but the three panels on the right are the actual products (bands, gloves,
   ankle weights) and the copy sells "fitness gear". I rejected it as an equipment ad. If
   worn-but-not-sold leggings count, this is the one unit in the slice that would flip back.
4. **V28097 is 19, not 16.** Two priced products side by side with struck-through was-prices looks
   like a comparison layout, but the two items are a bra and leggings from one set - no alternative
   and no baseline - so I scored the discount, not the comparison. Flagged because it is the only
   other unit that could be argued into the scarce 16 bucket.
5. **V28129 / V28130 / V28131 scored 19 over 07.** All three are rendered storefront scenes that
   announce the Routine drop *and* shout UP TO 50% OFF. I ranked by type size (the discount wins in
   all three) rather than by narrative. A reviewer who weights the hook line would make these 07.

## Evidence language

`days` / `live` / `started` in every record are the provider's **recorded run duration and status
only** - never spend, ROAS, purchases or profit. Every entry is labelled `longevity-based
candidate`. The longest-running eligible units are V28093 (196 recorded days), V28094 (188) and
V28096 (168); none is live at snapshot.

Review counts, ratings and popularity lines quoted above ("Rated By 300,000+ Women", "The Leggings
Everyone's Wearing", "The Top-Rated Color", "THE VIRAL ELEVATE LEGGINGS") are **those advertisers'
own source claims**, not verified facts and never claims Celeste may make. They are recorded in
`claim_warning` on the affected entries. V28110 additionally disparages unnamed competitors; that
is the advertiser's unsupported comparison. No health, medical or drug-comparison claim appears in
any **eligible** entry - the health-claim advertisers in this slice (Flat Tummy Co, K9 Vitality,
BetterMe Men) were all rejected as non-apparel, with the claim nature noted in their rejection
reasons.

## Files written

- `work/wave3/S047/classifications.json`
- `work/wave3/S047/report.md`

Nothing else was written, no network call was made and no image was generated.
