# Wave 3 — reviewer S065 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.

## Counts

| Measure | Count |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 4 |
| Rejected (non-leggings / non-apparel) | 290 |
| Opened at full size | 9 |
| Distinct advertisers in slice | 14 |
| Distinct advertisers with any eligible unit | 1 |
| Distinct verified product brands with any eligible unit | 1 (WISKII Active) |

Every unit appears exactly once across `entries` + `rejections` (asserted at build time).

Units opened at full size: V0166, V0167, V0168, V0169 (all four eligible units, plus their individual
card media), and the five rejections whose contact-sheet tiles were too small to judge safely —
V2935, V3272, V3301, V7150, V7151.

## What this slice actually contained

My 14 advertisers break down as:

- **Wrong-entity / non-apparel name matches (90 units):** ActiveCampaign (49, marketing-automation
  SaaS), CDG Training (25, online certification courses), Olsen Run Comedy Club & Lounge (8, stand-up
  event posters), Contour Body Aesthetics (3, Potenza/Emface clinic), Moveworks (2, enterprise AI),
  Alice Barrera (2, wildfire-compensation legal lead-gen), liam_mackowski (1, AG1 supplement).
- **Real apparel brands with no leggings in their window (186 units):** Barbell Apparel (105, men's
  jeans / joggers / shorts / henleys / polos / flannels / hoodies), Berlook (74, sustainable
  swimwear), Danielle Phe (6, Aerie creator carousels — wide-leg sweatpants, shirtdress, denim mini),
  Denise Cronwall Activewear (1, tennis skort).
- **Fitness services where leggings are incidental wardrobe (14 units):** Sweat (13, app subscription;
  every destination is the App Store or get.sweat.com), Shilpy Jain Wellness (1, Pilates Flo pocket
  reformer).
- **Genuine leggings creative (4 units):** `_sylwiaa` — a creator page running WISKII Active creative.

## Entries, by format

### 06 Simple product carousel — 2 units

- **V0167** — WISKII Active (listed `_sylwiaa`), 82 recorded days, live. Two-card carousel: card 1
  ("Sakura") front/side, card 2 ("Ivory") rear, two colourways of the same high-rise legging + crop
  set in a Pilates studio. **Zero overlay text on either card**; the card titles are the colourway
  names and the card descriptions are `@wiskiiactive`. Longevity-based candidate.
- **V0168** — same two card images as V0167 (byte-identical card media), separate ad record, 69
  recorded days, live. Duplicate group `S065-DUP-B`. Kept as a full entry per the keep-everything
  rule, flagged as a near-duplicate so it is not counted as an independent creative.

Best example of this format in my slice: **V0167** — the rear card is the clearest legging-fit
evidence I saw anywhere in 294 units (V-yoke seat seam, wide waistband, gold WISKII wordmark,
unbroken fabric to the ankle), and there is no text to confound the format call.

### 08 Lifestyle — 2 units

- **V0166** — WISKII Active, 82 recorded days, live. Two-card street-cafe scene (shopfront, blossom
  tree, rattan chairs, quilted chain bags, iced matcha), two angles of the same pair. No overlay text.
- **V0169** — same two card images as V0166, separate ad record, 69 recorded days, live. Duplicate
  group `S065-DUP-A`.

Caveat I want on the record: in V0166/V0169 only the **left** model wears leggings (dark-brown
full-length, scalloped waistband). The right-hand model wears a **scalloped skort**, which is
explicitly ineligible. I kept the units because the leggings are prominent and in focus in both cards,
but a stricter reviewer could reasonably downgrade these to rejections on a mixed-garment rule. Flag
them if the integration wants single-garment purity.

## Formats found zero of

`not found in reviewed sample` for all of: **01** Features/benefits, **02** Benefits (Notes),
**03** Ingredients, **04** VIP list, **05** Product-focused hero, **07** Product drop,
**09** PR/review, **10** Review/testimonial, **11** Samples/trial/welcome kit,
**12** Google screenshot, **13** Social proof, **14** Combination, **15** #1 best seller,
**16** Product comparison, **17** Press/magazine, **18** Bundles, **19** Special offer, **20** Gift,
and closing-funnel tags **21**–**28**.

That is a statement about *leggings* creative only. Several of these formats are present in my slice
over the wrong garment — see the next section.

## Brand-verification and trap catches

1. **`_sylwiaa` is not a brand.** The listed advertiser is a creator page. The product brand is
   **WISKII Active**, verified three ways from the pixels and the record: destination host
   `wiskiiactive.com`, the gold `WISKII` wordmark embroidered on the waistband and crop top, and the
   card-level description `@wiskiiactive`. Do not count `_sylwiaa` as a leggings brand.

2. **Barbell Apparel V2933 is the format-13 trap in my slice.** A clean, centred
   `10,000+ REVIEWS | 4.9 (5 stars)` lockup over four pairs of jeans. Textbook social-proof
   construction, ineligible garment. Same pattern at **V2956** (`250,000 + pairs sold`, denim) and
   **V2970** (a five-star quote attributed to Joe Rogan, over denim). All three rejected on the
   garment.

3. **Barbell Apparel also supplies clean 10 / 01 / 18 constructions over ineligible garments** —
   V2954, V2960, V2963, V2964, V2966 (single-customer quotes over jeans, joggers and flannels);
   V2962, V2981, V2984, V2968 (feature-callout leader lines over joggers, henleys and polos); V2975,
   V2919, V2965 (buy-2-get-1 / free-hoodie offers). Useful as *construction* references for a future
   non-leggings sweep; none are eligible here.

4. **Sweat (13 units) is an app, not an apparel brand.** Every unit lands on
   `itunes.apple.com/app/id1049234587` or `get.sweat.com`. The creative is full of leggings and bike
   shorts on models, and card 6 of V26738 carries `2.5 MILLION 5-Star Reviews` — a strong format-13
   device. Nothing wearable is for sale, so all 13 are rejected. Same reasoning for Shilpy Jain
   Wellness (V25124), which sells a pocket reformer.

5. **Danielle Phe's category fields say "women clothing" / "women's apparel" and the destination is
   Aerie's new-arrivals clothing page** — but all six cards (identical creative across all six ad
   records) are wide-leg olive drawstring sweatpants, a white shirtdress and a denim mini. No
   leggings. This is exactly the Halara TUMMY CONTROL failure mode and I only caught it by opening
   the strip.

6. **Denise Cronwall Activewear (V7457)** is activewear by name and the copy sells skorts in three
   lengths. Skort, rejected.

7. **Berlook's cover-up carousel V3272** looked at thumbnail size like it might be mesh leggings.
   Opened full size: a crochet maxi sarong cover-up over bikini bottoms. Rejected.

## Judgement calls I want re-checked

- **V0167 / V0168 = 06 rather than 08.** The cards are shot in a visible Pilates studio with
  reformers and a barre, which is a real setting. I went 06 because (a) the two cards are the same
  two garments shot front and back, (b) the card titles are literally the two colourway names
  (`Sakura`, `Ivory`), and (c) nobody is training — the models pose, the studio is a blurred backdrop.
  If the integration prefers "any identifiable real setting means 08", flip these two to 08 and my
  slice contributes zero 06s.
- **V0166 / V0169 eligibility** — the mixed leggings/skort pairing described above.
- **Nothing in my slice is a 05 or a 13 candidate.** I deliberately did not stretch the four WISKII
  units into 05: all four are carousels with two models and a carried setting, not single-product
  heroes.

## Evidence language

`days` and `live` throughout are the provider's **recorded run duration and status only** — never
spend, ROAS, purchases or profit. All four entries are labelled **longevity-based candidate**. Every
review count, rating, "pairs sold" figure and endorsement quoted above (Barbell's `10,000+ REVIEWS`,
`250,000 + pairs sold`, Sweat's `2.5 MILLION 5-Star Reviews`) is **that advertiser's own source
claim**, not a verified fact and never a claim Celeste may make. No `claim_warning` was needed: no
eligible unit carries a health, medical or drug-comparison claim, and the four eligible units carry no
on-image text at all.

No API calls, network requests, downloads or image generation were performed. Only
`work/wave3/S065/classifications.json` and `work/wave3/S065/report.md` were written.
