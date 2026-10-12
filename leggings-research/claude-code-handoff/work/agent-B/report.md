# Agent B - visual classification report (cache-only, 2026-10-11)

Slice: `work/agent-B/assignment.json`, 283 visual units across 31 advertiser pages.
Method: all 15 contact sheets triaged tile by tile, then candidates opened at native resolution
from their `media/` path before the call was committed. No API call, no download, no image
generated or edited. Outputs: this file and `work/agent-B/classifications.json` only.

## Counts

| metric | n |
|---|---|
| units assigned | 283 |
| units reviewed (sheet triage) | 283 |
| units opened at full size | 30 |
| leggings-eligible (`entries`) | 196 |
| rejected (`rejections`) | 87 |

Format distribution across the 196 eligible units:

`01` Features/benefits 72 - `19` Special offer 46 - `05` Product hero 35 - `14` Combination 20 -
`08` Lifestyle 5 - `16` Comparison 4 - `22` UGC 4 - `10` Testimonial 3 - `17` Press/magazine 2 -
`04` VIP 1 - `09` PR/review 1 - `13` Social proof 1 - `15` Best seller 1 - `25` Before & after 1

Evidence label on every entry is **longevity-based candidate**. `days` / `live` / `started` are the
provider's recorded run duration and status. They do not establish spend, ROAS, purchases or profit.
Every review count, percentage, bestseller label, customer count and publication logo inside these
creatives is recorded as a **source claim**.

## Best 05 Product-focused hero candidates, ranked

Rank weighs format purity first (how little competes with the garment), then recorded longevity,
then brand distinctiveness. All fifteen were reviewed at full size.

1. **U0106 - DHVANI - 1786d, not live** - one tight crop of teal leggings on seamless white, tonal
   logo, *zero* overlay text. The purest match to `frames/1290.jpg` in the whole slice, and the
   longest recorded run.
2. **U0307 - Go Colors - 61d** - deliberately styled stack of eight folded colourways on a warm
   neutral set with a dried-branch prop, one positioning line and a small fabric swatch. Closest
   thing here to the Dohn Ash *styled* execution rather than just a clean product shot.
3. **U0208 - Fanka - 64d LIVE** - "BUILT TO SCULPT." side profile on a radial-burst backdrop; hero
   line, one positioning line, one chip, nothing else.
4. **U0204 - Fanka - 64d LIVE** - "SHAPE. SUPPORT. GO." front view, same campaign system.
5. **U0357 - ICANIWILL (ICIW) - 450d** - editorial back view on a plain concrete wall; the only
   text is the product name in a light serif. Best "model allowed, still a hero" example here.
6. **U0299 - Frilla - 434d** - two rear views of the cargo-pocket leggings on a plain studio floor,
   no text, badge or price at all.
7. **U0013 - BARA Sportswear - 545d** - daylight close-up of the navy zip-pocket tights against a
   white wall, no overlay text.
8. **U0822 - YEOREO - 240d** - pure seamless-white studio shot, front view plus rear fit view, no
   text anywhere on the image.
9. **U0022 - BARA Sportswear - 451d** - studio close-up of the tie-dye tights, hands at the
   waistband, no text.
10. **U0210 - Fanka - 64d LIVE** - "MOVE. SCULPT. REPEAT." on a dark radial backdrop.
11. **U0817 - YEOREO - 250d** - three clean studio views with only a product-name band; no offer.
12. **U0663 - Paragon Fitwear - 61d LIVE** - tight fit crop, wordmark, one punchy line; the
    "BUY 2, GET 1 FREE" chip is small and clearly subordinate to the image.
13. **U0144 - Fanka - 330d** - styled pinwheel of 13 folded colourways, one three-word line.
14. **U0222 - Fanka - 1d LIVE** - "WEAR. WALK. BURN." laser-burst hero. Visually the strongest of
    the new campaign, but **1 recorded day**: reserve only, do not present as long-running.
15. **U0057 - BLANQI - 744d LIVE** - maternity support leggings with a short positioning line.
    Longest *live* run in the slice, but the text panel takes about half the canvas, so it is a
    weaker 05 than the ones above.

Distinct brands with at least one 05 in this slice: **10** - DHVANI, Go Colors, Fanka, ICANIWILL,
Frilla, BARA Sportswear, YEOREO, Paragon Fitwear, BLANQI, Halara. Best single pick per brand for a
no-repeated-brand set: U0106, U0307, U0208, U0357, U0299, U0013, U0822, U0663, U0057, U0323.

Twenty further 05s are recorded at medium or low confidence (mostly BARA multi-view product panels
and Fanka colourway flat-lays). U0038, U0119 and U0811 are the three weakest and I would not put
them forward.

## Best 13 Social proof candidates, ranked

**Only one, and it is not clean.** Stating that plainly rather than padding the list.

1. **U0089 - Cellumove - 60d LIVE - confidence medium** - three oversized aggregate figures
   (100% / 95% / 85% of wearers reporting an outcome after four weeks) fill the left half of the
   frame beside the product. That is collective endorsement rather than one person's quote, which
   is why it sits in 13. Caveats the coordinator must carry: **no sample size is shown**, the
   percentages describe *reported results* rather than adoption volume, and a "50% OFF TODAY" line
   shares the bottom of the frame. If the coordinator wants the strict Moon Magic bar (a trust or
   adoption *count*), demote this to 14 and my slice contributes **zero** strict 13s.

No other unit in the 283 carries a prominent aggregate adoption or trust signal in the image.

### Near-miss 13s I deliberately demoted

| unit | brand | moved to | why |
|---|---|---|---|
| U0121, U0123 | Fanka (373d) | **14** Combination | "10k+ Active Fanka Fans Sharing Their Stories!" is real, but it is a footer bar sharing the frame with a long named customer quote and a four-masthead column. Three co-equal devices = Combination, not strict social proof. Closest count-based near-miss in the slice. |
| U0344 | Halara (60d LIVE) | **15** #1 best seller | "Halara BESTSELLER" dominates the lower-right quadrant. A sales-ranking claim, which the taxonomy gives its own format. |
| U0304, U0305 | GearBunch (437d / 203d) | **10** Review/testimonial | Five-star row plus *one named* customer quote each. Individual experience, not an aggregate count. |
| U0180 | Fanka (304d) | **10** Review/testimonial | Single quote in a speech bubble with a five-star row. |
| U0195 | Fanka (282d) | **09** PR/review | Named board-certified vascular surgeon bar - attributed expert source, not anonymous collective praise. |
| U0128 | Fanka (370d) | **14** Combination | Named plastic surgeon quote co-equal with a before/after thigh sequence. |
| U0140, U0141 | Fanka (338d) | **17** Press/magazine | Full "health" masthead advertorial with byline and publication date; the publication treatment is the centrepiece. |
| U0185, U0186, U0189, U0191, U0192 | Fanka (282d) | **01** Features/benefits, tagged `press_logo_footer` | Women'sHealth / health / InStyle logos appear only as a thin footer strip under a benefit-icon layout. Incidental - exactly the weak case the brief warns about. |
| U0524 | LegSlims (415d LIVE) | **14** Combination | "30 Day Money Back Guarantee" cloud is a weak incidental trust badge; five benefit arrows and a 50%-off block are the real devices. |
| U0012, U0017 | BARA Sportswear | **22** Viral-style UGC | Customer-photo collages with no aggregate text at all - presentation, not proof. |

## Per-brand coverage

Format codes are what I actually found in the reviewed sample. Anything not listed is
**not found in reviewed sample**, never "does not exist".

| brand (verified) | units eligible | formats found | rejected |
|---|---|---|---|
| BARA Sportswear | 24 | 05 x14, 19 x4, 08 x3, 22 x2, 01 x1 | 20 |
| BLANQI | 2 | 05, 19 | 0 |
| BoomBooty | 4 | 19 x4 | 0 |
| Cellumove | 1 | 13 | 0 |
| DHVANI | 1 | 05 | 0 |
| Fanka | 98 | 01 x65, 05 x10, 19 x10, 16 x4, 14 x3, 17 x2, 08, 09, 10, 25 | 11 |
| FIRM ABS | 1 | 19 | 0 |
| Frilla | 1 | 05 | 0 |
| GearBunch | 5 | 10 x2, 22 x2, 08 | 0 |
| Go Colors | 1 | 05 | 0 |
| Halara | 18 | 19 x15, 01, 05, 15 | 29 |
| ICANIWILL (ICIW) | 1 | 05 | 0 |
| LegSlims | 1 | 14 | 0 |
| Leonie & Co | 4 | 19 x3, 14 | 0 |
| Making Moves Worldwide | 1 | 04 | 0 |
| Paragon Fitwear | 1 | 05 | 0 |
| Shapenwear | 1 | 01 | 0 |
| We Are Pomme | 2 | 01 x2 | 0 |
| YEOREO | 29 | 14 x15, 19 x8, 05 x4, 01 x2 | 0 |
| Bonpoint, Meeraboo, Megelin, Moving Steps, "Newest Arrivals On Kickstarter", Supply Showroom, Thrivin Gymwear, VERO MODA, "Vulva Support Group" (AllFemme), ourpnw_home, reMarkable | 0 | no leggings creative in the reviewed sample | 22 |

### Brand verification corrections

- **"Joan" (U0514) is Fanka.** The advertiser page is named Joan, but `link_url` is
  `www.fanka.com`. Recorded under Fanka - do **not** count it as a 31st brand.
- **Regional duplicates counted once:** `no.barasportswear.com` = `barasportswear.com`;
  `thehalara.com` = `www.halara.com`; `de.yeoreo.com` = `yeoreo.com`.
- **Nine Fanka units carry only an `fb.com` link**; brand confirmed from the on-image Fanka
  wordmark instead.
- **`ourpnw_home` (U0660)** is an Amazon affiliate round-up (`amzlink.to`) with no identifiable
  product brand - rejected rather than booked as a brand.
- **"Newest Arrivals On Kickstarter"** and **reMarkable (via toptenreviews.com)** are publisher or
  affiliate pages, and neither promotes leggings here.

### Eligibility rule applied consistently (flagging it for the coordinator)

Flare and straight "leggings" from YEOREO, BARA and ICANIWILL are counted as **leggings-eligible**:
fitted through waist, hip and thigh with a flared hem, and sold by those brands as tights or
leggings. Rejected as out of scope: bike and cargo **shorts** (24 units), woven trousers, denim,
jumpsuits, skirts, swimwear, sweatpants. Shaping *tights* (Shapenwear U0724, Fanka compression,
LegSlims) count; no shapewear bodysuit or waist trainer appeared in this slice.

## Gaps

What my slice cannot supply, with the brand-specific query I would run **if credits existed**.
None of these were run - the account has 0 credits and `FOREPLAY_API_KEY` is unset.

1. **13 Social proof is effectively empty (1 soft entry / 283 units).** No brand in this slice runs
   a Moon Magic-style adoption chip.
   - `brand_ids=[Fanka]` + `query="reviews"` - Fanka already owns the only count device I found
     ("10k+ Active Fanka Fans"); a standalone version without the quote and mastheads would be a
     clean 13.
   - `brand_ids=[Halara]` + `query="loved by"` / `"customers"` - Halara has the catalogue scale to
     run review-volume creatives; none appeared in my 47 units.
   - `brand_ids=[GearBunch]` + `query="reviews"` - GearBunch already uses stars and quotes, so an
     aggregate variant is plausible.
   - `brand_ids=[BoomBooty]` + `query="happy customers"` - all 4 cached BoomBooty units are the
     same Halloween promo; the page is almost certainly not offer-only.
2. **BARA Sportswear is 44 units but only 2 were recorded in the last 90 days** (U0053, U0054).
   Everything else ran 2023-2024. `brand_ids=[BARA Sportswear]` with
   `running_duration_min_days=60` and a recent cursor, to see whether the 05 product-hero pattern
   is still in market.
3. **Nine brands are single-unit** (DHVANI, Frilla, Go Colors, ICANIWILL, Paragon Fitwear,
   Shapenwear, LegSlims, FIRM ABS, Making Moves Worldwide). Four of them produced my best 05s, so
   the format coverage for each rests on one creative.
   - `brand_ids=[DHVANI]`, `brand_ids=[Go Colors]`, `brand_ids=[ICANIWILL]`,
     `brand_ids=[Paragon Fitwear]`, each with `limit=50` and no query - straight page pulls to
     confirm the hero style is a system rather than a one-off.
4. **Formats absent from the whole slice:** 02 Benefits (Notes), 03 Ingredients, 06 Product
   carousel, 07 Product drop, 11 Samples/trial, 12 Google screenshot, 18 Bundles as its own
   format, 20 Gift, 21 Founder story, 23 Problem/solution, 24 Value-based education,
   26 Product demos.
   Note that 06 may be a **cache artefact**: the downloader keeps the primary still only, so a
   multi-card carousel arrives here looking like a single image. Six units I classified 05 with a
   `multi_view` tag (U0023, U0032, U0033, U0323, U0817, U0818) could be carousel cards.
   - `display_format=carousel` + `query="leggings"` would settle 06 vs 05 for those six.
   - `query="leggings new drop"` / `"restock"` for 07; `query="leggings gift"` for 20.
5. **Halara's cache is dominated by non-leggings** - 29 of 47 units are jeans, wide-leg trousers
   and jumpsuits, and 15 of the remaining 18 are the same "UP TO 50% OFF" template.
   `brand_ids=[Halara]` + `query="leggings"` + `running_duration_min_days=90` to get a
   legging-only pull rather than the whole catalogue.
6. **YEOREO has 15 of 29 units in format 14** (offer header plus feature grid) and no proof device
   at all. `brand_ids=[YEOREO]` + `query="review"` to test whether the page ever runs 10 or 13.
7. **Fanka saturation risk.** 98 of my 196 eligible units are Fanka, and 65 of those are format
   01. Any library view built straight off my slice will over-represent one brand's
   benefit-callout house style; the coordinator should cap Fanka in the wider library rather than
   rebalance by relabelling.
