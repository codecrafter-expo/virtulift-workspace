# Wave 3 — slice S101 review report

Reviewer: **W3-S101** · reviewed 2026-10-13 · package root
`C:\Users\keita\OneDrive\Desktop\.claude\worktrees\leggings-research-30-brands-a2857e\leggings-research\claude-code-handoff`

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 10 |
| Rejected | 284 |
| Opened at full size | 28 units (10 entries + 18 rejections) |
| Carousels in slice | 145 (plus 3 multi-image, 146 single images) |

Every unit appears exactly once across `entries` and `rejections`.

The slice is dominated by three advertisers that are not leggings sellers:
Sand Cloud (90 units, beach towels and drinkware), UNIQLO Europe (84), Shapenwear
(57, mostly shaping **shorts**, camis and bras). Fourteen advertisers in total; only
five produced an eligible creative.

## Entries by format

| Format | Count | Codes |
|---|---|---|
| 01 Features / benefits | 2 | V24573, V29395 |
| 08 Lifestyle | 5 | V13673, V13674, V13675, V16538, V24583 |
| 10 Review / testimonial | 1 | V24608 |
| 19 Special offer | 2 | V9514, V9520 |

### Best candidate per format

**01 Features / benefits — V24573 (Shapenwear, 411 days, live).** The strongest unit in
the slice and the only one I rate high confidence. Full-length high-waist shaping
leggings in black, with olive and burgundy insets, and three hand-drawn arrows running
from three short Arabic benefit labels to three exact places on the garment — seat,
waist panel, and the inside of the waistband where a hand pulls it out to reveal the
silicone gripper tape. No price, star row, rating or badge anywhere, so nothing
competes with the benefit device. Destination is
`/collections/leggings/products/...high-waist-shaper-legging-for-...`, so the garment
and the product page agree. `claim_warning` set: the callouts are Shapenwear's own
body-shaping claims.

**01 runner-up — V29395 (UNIQLO, 410 days).** Two right-angled leader lines label
"AIRISM ACTIVE BH-TOP" and "ULTRA STRETCH AIRISM LEGGING WITH POCKETS" against navy
leggings on a sunlit crosswalk. Cleanest execution of the callout device in the slice,
but the street setting does real work, so I tagged 08 secondary and kept confidence at
medium (see judgement calls).

**08 Lifestyle — V13675 (Oner Active via josielily.fit, 61 days, 9 cards).** Nine
outdoor frames on a forest trail and reservoir path, one creator in sage full-length
leggings and a loaded weighted vest. The location and the activity carry it; no overlay
text anywhere. V13673 / V13674 (red set, commercial gym, 4 cards) are the same idea
indoors and are a US/UK geo pair of one creative — deduplicate before counting.

**10 Review / testimonial — V24608 (Shapenwear, 3 cards).** Three colourways of the
same shaper legging, each card carrying a five-star row and one named customer's quote.
Textbook 10 rather than 13: there is no aggregate count, average or badge on the pixels.
Recorded run duration is **1 day**, so it is a format reference, not a longevity
candidate.

**19 Special offer — V9514 (Fibami, 46 days, 3 cards).** Three price-break cards with
struck-through prices and a dated 23.07–27.07 window. Card 1 is a proper full-length
Core legging product card; cards 2 and 3 are bike shorts, which are not eligible on
their own.

## Formats found zero of — `not found in reviewed sample`

02 Benefits (Notes) · 03 Ingredients (only as a secondary tag on V24573) ·
04 VIP list · 05 Product-focused hero · 06 Simple product carousel ·
07 Product drop · 09 PR / review · 11 Samples / trial / welcome kit ·
12 Google screenshot · **13 Social proof** · 14 Combination · 15 #1 best seller ·
16 Product comparison · 17 Press / magazine · 18 Bundles · 20 Gift ·
21 Founder story · 23 Problem / solution · 24 Value-based education ·
25 Before & after · 26 Product demo · 27 Still interested / reminder.

Three of those deserve a note, because the device **did** appear in this slice but never
over an eligible garment — exactly the trap the brief warns about:

- **13 Social proof** appeared over the wrong product three times: Shapenwear V24585
  carries a `4.6/5 | 6900+` rating-with-count lockup over a shaping **cami**; V24591
  carries "1 SOLD EVERY 7 SECONDS" over **camis**; V24562 prints "more than 9 million
  women" (Arabic) over shaping **shorts**. All three are rejections.
- **25 Before & after** appeared once, V24598 — the same woman holding a nude shaping
  short at her waist, then wearing a black one. Shaping shorts are excluded.
- **16 Comparison** appeared as V24581 (traditional short vs Shapenwear short under a red
  dress) and V24600 (traditional cami vs Shapenwear cami with red-X / green-tick panels).
  Shorts and camis.

## Brand-verification catches

| Listed advertiser | Actually promoting | Evidence |
|---|---|---|
| `josielily.fit` (3 units) | **Oner Active** | Destinations `us.oneractive.com` / `uk.oneractive.com`; every card's own headline is "Oner Active". The listed name is a creator page. |
| `Moa_mat` (1 unit) | **ICANIWILL (ICIW)** | Destination `icaniwill.se/sv`. No on-image wordmark, so the host is the only evidence — flagged as such in the entry. |
| `Lanny Smith` (4 units) | **Actively Black** | Destinations `activelyblack.com`. All four rejected on garment anyway. |
| `The Tummy Section` (1 unit) | **a food brand** | Wrong-entity name match. The 4-card carousel is a "DON'T SWIPE" tease ending on fried chicken with the brand's orange logo. No apparel at all. |
| `Yogaland` (8 units) | **a Dutch yoga studio** | Sells classes, trial weeks and intake sessions, not garments. Leggings appear on V31834 (sunrise warrior pose) as class wardrobe, not as product. |
| `Advantage Lifts` (16 units) | **car lifts** | Partly under the `realgaragelife.com` host. Automotive, not apparel. |

`Shapenwear` and `UNIQLO Europe` verified as themselves — UNIQLO by on-image wordmark on
V29395, Shapenwear by destination host only, since neither Shapenwear entry carries a
wordmark on the pixels.

## Judgement calls I want overruled or confirmed

1. **V9520 (Fibami flash sale, 10 cards) — weakest keep.** Only card 4 of 10 shows
   leggings; the rest is loungewear, dresses and tapered trousers. I kept it because that
   card is a dedicated full-frame legging product shot rather than styling. A reviewer
   could reasonably call the whole unit a store-wide sale and reject it. Confidence
   recorded as **low**.

2. **V9523 (Fibami sportswear, 10 cards) — rejected, and it is close.** I opened cards 1,
   3 and 6 full size. The advertised garment is a tapered sports trouser with zip side
   pockets, a front leg seam and a loose ankle. Navy leggings appear on one of three women
   in the single group shot (card 3) as styling. I applied the same test as for
   V9514/V9520 — a card whose *subject* is the legging makes the unit eligible, leggings
   worn while modelling something else does not — and this one fails it. If the panel
   prefers a looser test, V9523 becomes an eligible **06 Simple product carousel** (ten
   plain studio photographs across colours and angles, no on-image text), which would be
   the slice's only 06. The card-level copy here ("Ei paista läbi", "Biker retuusid
   valikus", "Suurused XS–XXL") is feed copy, not pixels, so it did not drive the call.

3. **V24554 (Shapenwear, 655 days, live) — rejected on indeterminacy, not on garment.** A
   woman kneeling on a bed in a black crop top and black high-waist bottoms, cropped so no
   hem is in frame. Destination is only the `shapenwear.com` root. It is the
   longest-running Shapenwear unit in the slice, so if the uncropped asset can be sourced
   it may convert to an entry.

4. **V29395 — 01 vs 08.** I chose 01 because two leader lines pinned to garment parts are
   the deliberate device; the street, car, palm and dog make a decent case for 08.

5. **V16538 — which garment is the hero.** Cards 1–2 are navy flared yoga pants (eligible
   per the brief); cards 3–4 put the blue zip-through top in front with black leggings
   below. If the top is judged the product, the unit should be rejected.

6. **V24583 — leggings vs styling.** Black leggings worn head to toe, but the oversized
   blazer and heeled boots take as much of the frame. The ad's own copy is about
   high-waisted leggings; I did not let that decide it and judged on the pixels, where the
   leggings are the only garment shown in full.

## Method notes

- Read all 15 contact sheets tile by tile, then opened at full size every unit I intended
  to classify (all 10 entries) plus 18 rejections where the thumbnail could not settle the
  garment or the entity — including every Fibami carousel strip, the Oner Active and
  ICANIWILL strips, the Shapenwear leggings strip, the UNIQLO tank-top and tennis strips,
  the Tummy Section strip, and individual carousel cards for V9507, V9520, V9523 and
  V16538.
- Carousels judged as whole sequences; `cards_seen` / `cards_total` recorded per entry and
  the card count stated in every `why`.
- `headline`, `primary`, `cta`, `link_url`, `days`, `live`, `started` copied
  programmatically from `assignment.json` — verified byte-identical, 0 mismatches.
- `days` / `live` are the provider's recorded run duration and status only. Everything is
  labelled **longevity-based candidate**; no spend, ROAS, purchase or profit claim is made
  or implied.
- Review counts, ratings, customer totals and testimonials inside competitor creatives are
  recorded as **that advertiser's own source claims**. Two entries carry a `claim_warning`
  (V24573 body-shaping claims, V24608 customer testimonials).
- No network, no API calls, no downloads, no image generation. Only
  `work/wave3/S101/classifications.json` and this file were written.
