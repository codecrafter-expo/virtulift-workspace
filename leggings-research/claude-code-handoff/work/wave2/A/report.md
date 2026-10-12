# Wave 2 — worker A report

Reviewed 2026-10-12. Slice: `work/wave2/A/assignment.json`, 290 visual units across 35 advertiser
pages, 15 contact sheets. Every unit appears exactly once across `entries` and `rejections` in
`classifications.json` (verified by assertion). `headline` / `primary` / `days` / `live` / `started`
are copied byte-for-byte from `assignment.json` (verified by equality check).

## Counts

| | |
|---|---|
| Assigned | 290 |
| Reviewed (every tile triaged on a contact sheet) | 290 |
| Eligible — leggings confirmed in the pixels | 54 |
| Rejected | 236 |
| Opened at full size | 34 |

Eligible units by format: 08 Lifestyle ×12 · 01 Features/benefits ×10 · 05 Product hero ×10 ·
19 Special offer ×8 · 07 Product drop ×5 · 16 Comparison ×4 · 14 Combination ×3 · 09 PR/review ×1 ·
17 Press/magazine ×1.

Only **8 of 35 advertiser pages** produced any leggings at all: Beyond Yoga, Cellumove, Girlfriend
Collective, Splits59, Varley, Vuori, SleepSlimmers and one unnamed page (see brand catches).

## Ranked 05 Product-focused hero candidates

| # | Code | Brand | Why | Run |
|---|---|---|---|---|
| 1 | **W1181** | Splits59 | Black high-rise leggings fill the lower half against a plain beige plaster wall. Single model, zero copy except the wordmark. The closest thing in the slice to the Dohn Ash calibration frame. | 505d, off |
| 2 | **W0548** | Girlfriend Collective | Olive high-rise leggings on a clean white sweep, waistband and side seam readable, one short product-name line: `THE COMPRESSIVE HIGH-RISE LEGGING`. | 18d, off |
| 3 | **W1377** | Vuori | Black stirrup leggings across the full lower frame on a grey studio sweep; one product name plus a three-word positioning line. | 34d, LIVE |
| 4 | **W1183** | Splits59 | Grey marl set, seated, grey concrete ground, wordmark only. Same system as W1181, slightly busier pose. | 475d, off |
| 5 | **W1378** | Vuori | Styled flatlay of three folded FormRefined leggings with matching bras on a purple gradient; premium type, minimal text. Also tagged 07. | 34d, LIVE |
| 6 | **W1182** | Splits59 | Black flare yoga pant on white brick, wordmark only. In scope as a yoga pant; useful if a flare silhouette is wanted. | 497d, off |
| 7 | **W1185** | Splits59 | Brown high-rise leggings (V-front waist seam, no drawstring or cuff) at a barre, wordmark only. | 121d, off |
| 8 | **W1177** | Splits59 | Navy leggings under a black long-sleeve; the top crowds the frame so the leggings only share the hero role. | 505d, off |
| 9 | **W0182** | Beyond Yoga | glowzone colourway matrix; the bottom row is five full-length leggings but they are one row of five, mixed with bras and bike shorts. | 54d, LIVE |
| 10 | **W0541** | Girlfriend Collective | Six-product white range grid; black leggings are one of six cut-outs. Weakest of the ten — kept for completeness. | 81d, off |

Five of the ten are Splits59, so for a one-brand-per-set shortlist the usable picks are
**W1181 (Splits59), W0548 (Girlfriend Collective), W1377 (Vuori)**, with **W0182 (Beyond Yoga)** as a
distant fourth brand. Cellumove's best product-forward frames (W0381, W0370, W0376) all carry
benefit arrows or an offer medallion and are filed under 01/19 rather than 05 — see below.

`days` / `live` above are the provider's recorded run duration and status only. They are not spend,
ROAS, purchases or profit. Treat long runners as **longevity-based candidates**.

## Ranked 13 Social proof candidates

**No strict format 13 match in this slice.** Not one of the 290 units pairs a leggings image with a
prominent aggregate trust signal as its single dominant device, the way the Moon Magic calibration
frame does.

Three units are genuine **mixed** candidates and are the closest this slice gets. All three are
Cellumove, all three are the same layout family, and all three are filed as **14 Combination with
`13` in `secondary_tags`**:

| Rank | Code | Aggregate signal, transcribed from the pixels | Why it is not a strict 13 |
|---|---|---|---|
| 1 | **W0368** | Five green stars + `Approved by more than 25,000 women worldwide` | Shares the frame co-equally with a before/after pair (`April 22` / `July 18`), an unattributed personal quote, a `LIMITED OFFER` flag and a `Buy 1 = Get 1 FREE` bar. The quote is set larger than the count. |
| 2 | **W0383** | Same five stars + `Approved by more than 25,000 women worldwide` | Same layout as W0368 minus the urgency flag; same four co-equal devices. |
| 3 | **W0367** | Same five stars + `Approved by more than 25,000 women worldwide` | Same stack with a different quote (`"After just 3 weeks, my cellulite had noticeably reduced. I'm thrilled!"`) and a plainer offer bar. |

The leggings themselves are strong in all three — black compression leggings occupying the full
right third, waistband to ankle. If the coordinator decides a mixed creative may enter the strict 15
with disclosure, W0368 is the single best of the three. I have **not** promoted them myself, per the
package rule that mixed mechanisms stay out of the strict set unless clearly justified.

The 25,000-women figure and the Trustpilot scores quoted below are **Cellumove's own source claims**
inside its creative, not independently verified facts, and never claims about Celeste.

### Demoted near-miss 13s, and where they went

| Code | Brand | Aggregate signal present | Moved to | Reason |
|---|---|---|---|---|
| W0357, W0358, W0362 | Cellumove | `Trustpilot score: 4.8 \| 5000+ reviews` with a green five-star row — the cleanest standalone trust lockup in the slice | **rejections** | Opened W0357 at full size: the garment is a mid-thigh **bike short**, not leggings. Fails the leggings test, not the social-proof test. |
| W0543 | Girlfriend Collective | `4,000 ★★★★★ REVIEWS` plus `SOLD OUT 4X`, both on the image | **rejections** | The garment is a **sport skort** (destination path `/products/black-sport-skort`). Fails the leggings test. Would otherwise have been the cleanest 13-plus-15 hybrid found. |
| W0369 | Cellumove | A credentialled expert endorsement, `Dr. Emma Collins, Certified Orthopaedic Specialist` | **09 PR/review** | An identified reviewer is PR, not aggregate adoption. |
| W0549 | Girlfriend Collective | `BYRDIE` masthead over a pull-quote | **17 Press/magazine** | Publication masthead treatment is the visual centrepiece. |
| W0550 | Girlfriend Collective | `VOGUE` masthead over a pull-quote | **rejections** | Press layout, but the garment underneath is a skort. |
| W0376 | Cellumove | Four models in leggings, but the only copy is an offer medallion | **19 Special offer** | Collective imagery with no adoption number is not a trust signal. |
| W0567, W0571 | GORNATION | Five-star verified-buyer quotes in German | **rejections** | Single-person quotes (so 10, not 13) and the products are parallettes and resistance bands — no leggings. |
| W0207 | Beyond Yoga | A five-star customer quote card | **rejections** | Single quote, and the product rail is men's t-shirts. |
| W0542, W0546 | Girlfriend Collective | `Sold out 5x` scarcity flag in the headline family | **rejections** | A scarcity claim, not an adoption count — and the garments are skorts. |

## Brand-verification catches

1. **Yvette St.Amant Fine Art — wrong-entity match, 33 units.** Matched to the *Yvette* activewear
   brand by name lookup. The pixels are abstract-portrait and floral **painting course** creatives —
   canvases, palettes, brushes, `$37` class offers, pet-portrait lessons. Destination hosts are
   `letsgetartsy.com` / `startletsgetartsy.com`. Rejected on sight, all 33.
2. **GORNATION — copy claims that are not on the pixels, 23 units.** Headlines repeatedly read
   `Over 150.000 happy customers 🙌` and `Over 200.000 Happy Customers 🙌`. Opened and triaged: **no
   such number appears in any image**, and there are no leggings anywhere in the set — it is men's
   calisthenics equipment, tees, tanks, shorts and weight vests. Exactly the AYBL failure mode from
   wave 1. Keyword-only match on "clothing (brand)".
3. **Halara Mexico — right entity, wrong category, 30 units.** Destination is the genuine
   `thehalara.com.mx`, and the name is strongly leggings-associated, but the entire fetched set
   advertises **wide-leg pleated trousers, flared denim, lounge sweats and a dress**. Several tiles
   show a crossover-waist rear close-up that reads legging-like at thumbnail size; opened W0588,
   W0589 and W0602 at full size — the paired full-length shot is unambiguously a wide-leg pant each
   time. Zero leggings.
4. **"Instagram User 3717223559" — placeholder advertiser name.** Destination host is
   `gymdeity.com`; the leggings in the image carry `MARENNE` printed down the left thigh. Garment
   brand and advertiser page do not agree. Recorded as `Gym Deity` with the conflict noted in
   `brand_evidence`; this needs a human call before it is counted as a distinct brand.
5. **Sweet & Fitness → `elastura.com`, 7 units.** A marine-elastin-peptide supplement, not apparel,
   despite the fitness-sounding page name.
6. **Cellumove — wave-1 correction.** Wave 1 recorded a Cellumove creative in which the model held a
   sealed poly bag and the garment was never visible. That is **not** representative of this set: 26
   of 38 Cellumove units show the leggings plainly. The pattern does recur in four units — W0364,
   W0378, W0379 and W0384 show bare thighs or a text screenshot with the garment described but never
   pictured — and those are rejected on exactly that basis.
7. **CRBN Pickleball, GORNATION W0571, SleepSlimmers W1146 — incidental leggings.** In each, a woman
   wears leggings but the advertised product is a paddle, resistance bands, and (for W1146) an
   untitled office snapshot that does not depict the sleep leg shaper the destination sells.
   Rejected as incidental wardrobe. SleepSlimmers **W1147** is kept: it is a point-of-view shot of
   the compression/shaping tights themselves.
8. **Everything else is a plain non-apparel wrong-entity match** and was rejected after looking:
   American Honey Bee Protection Agency (honey jars), ATAR Notes (Bernie Sanders lecture meme),
   Beto O'Rourke (ActBlue donation), Earth Breeze (detergent), Franco's Pizza (restaurant interior),
   Master Spa Parts (hot tubs), Miami MD (skincare), Neutralea (tongue close-up), Pain Free Aussies
   (neck stretcher), Protect The Harvest, RSPB (a gannet), Sarah Reph, Teachersgram (novelty tees),
   The Successful Man, Twisted Lily (fragrance), Vortex Air (bladeless fans), West Texas Food Bank,
   Juju EasySlim (slimming tablets), lovegabbi1313 (a toothpaste comment screenshot), hylo athletics
   (running shoes), Aging Queens Magazine (foundation).

## Per-brand coverage

| Brand | Reviewed | Eligible | Formats found |
|---|---|---|---|
| Beyond Yoga | 31 | 11 | 05 ×1, 07 ×5, 08 ×5 |
| Cellumove | 38 | 26 | 01 ×10, 19 ×8, 16 ×4, 14 ×3, 09 ×1 |
| Girlfriend Collective | 17 | 5 | 05 ×2, 08 ×2, 17 ×1 |
| Splits59 | 12 | 5 | 05 ×5 |
| Varley | 23 | 3 | 08 ×3 |
| Vuori | 29 | 2 | 05 ×2 |
| SleepSlimmers | 2 | 1 | 08 ×1 |
| Gym Deity (listed as Instagram User 3717223559) | 1 | 1 | 08 ×1 |
| OYSHO | 12 | 0 | not found in reviewed sample |
| GORNATION | 23 | 0 | not found in reviewed sample |
| Halara Mexico | 30 | 0 | not found in reviewed sample |
| Yvette St.Amant Fine Art | 33 | 0 | not found in reviewed sample (wrong entity) |
| Sweet & Fitness | 7 | 0 | not found in reviewed sample |
| American Honey Bee Protection Agency | 5 | 0 | not found in reviewed sample |
| Master Spa Parts | 4 | 0 | not found in reviewed sample |
| Vortex Air | 3 | 0 | not found in reviewed sample |
| hylo athletics | 2 | 0 | not found in reviewed sample |
| ATAR Notes - Australia · Aging Queens Magazine · Beto O'Rourke · CRBN Pickleball · Earth Breeze · Franco's Pizza · Juju EasySlim Philippines · lovegabbi1313 · Miami MD · Neutralea · Pain Free Aussies · Protect The Harvest · RSPB · Sarah Reph · Teachersgram · The Successful Man · Twisted Lily · West Texas Food Bank | 1 each | 0 | not found in reviewed sample |

Note on OYSHO: a real activewear advertiser that produced **zero** leggings in 12 units. Its set is
bikinis, one-pieces, bike shorts, running shorts, linen wide-leg, a wrap skirt, a reformer bodysuit
and a running-club event card. W0945 (the closest-looking tile) was opened at full size and is a
wrap skirt over bare legs.

## Notes and limitations

- Every tile was triaged from a contact sheet; 34 were then opened at full size. Full-size review was
  spent on all plausible 05 and 13 candidates and on every leggings/not-leggings call that could flip
  a verdict. Two calls flipped on full-size inspection: **W1187** (looked like leggings at thumbnail,
  is a drawstring jogger with ankle cuffs → rejected) and **W0384** (looked like it might show the
  product, shows only bare legs → rejected).
- Near-duplicate creatives are retained separately with their own codes, as instructed: W0184/W0193
  (Dark Chocolate), W0205/W0208 (Ultra Blue), W0367/W0368/W0383 (the 25,000-women layout),
  W0366/W0380 and W0374/W0377 (currency-symbol variants of the same comparison).
- `visible_text_ocr` is manual OCR, read off the pixels, and is labelled as such on each entry.
- Scope calls applied consistently: bike shorts, sweat shorts, joggers, sweatpants, wide-leg and
  palazzo trousers, denim, skirts, skorts, dresses, rompers, unitards, bodysuits and swimwear were
  all rejected. Flared yoga pants (W1182) and footless compression/shaping tights (W1147) were
  accepted as in scope.
- No API calls, no network requests, no downloads and no image generation were performed. Only
  `work/wave2/A/classifications.json` and this file were written.
