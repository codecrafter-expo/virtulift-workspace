# Wave 3 — reviewer S020 report

Reviewed 2026-10-12. Package: `leggings-research/claude-code-handoff`, slice `work/wave3/S020`.

## Counts

| Metric | Count |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings) entries | 2 |
| Rejected (non-leggings) | 293 |
| Opened at full size | 16 units |

Every unit appears exactly once across `entries` and `rejections` (asserted by the builder
before the file was written).

This is a thin slice. Of the 14 advertisers assigned, **one** sells leggings, and it reaches
the slice through a creator page rather than under its own name. The rest are a medical
aesthetics clinic, a car tuning shop, a pilates equipment maker, a pilates studio chain, a
silk sleepwear brand, a somatic wellness course, an electronic music label, a shapewear
brand with no tights, a Brazilian trouser retailer and a cap seller.

## Entries, by format

### 06 Simple product carousel — 2 references, 1 brand

- **V13337** — listed `jaanadiamant`, verified **Zasuwa Sportswear**. 2 cards. Skin-tight
  coated / faux-leather black leggings, seamed yoke panel across the seat, small gold hip
  emblem, worn under knee-high boots. Both cards are plain product angles of the same
  garment, no text at all. 51 recorded days, ended, started 2025-02-16.
  Image: `media/strips/strip_qwgl4w2OR9m7Vrynjq6A.jpg`.
- **V13338** — same brand, same two card files byte-for-byte, different ad id and run window.
  44 recorded days, ended, started 2025-02-23.
  Image: `media/strips/strip_hNHlJ4O5MqKOga6HCwom.jpg`.

Both are **longevity-based candidates** only: `days` and `live` are recorded run duration and
status, never spend, ROAS, purchases or profit. Neither carries any review count, rating,
customer total, endorsement or health claim, so `claim_warning` is null for both.

Because the two share identical card media, they are **one creative group, not two
independent references**. Counting them as two distinct examples in a 30-reference set would
overstate the evidence.

## Formats found zero of in this sample

01, 02, 03, 04, 05, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 and the
closing-funnel tags 21–28: **not found in reviewed sample**. The slice contains plenty of
textbook executions of several of these formats — Contour's coupon grids (01-shaped), The
Workout Witch's `240,000+ STUDENTS / 99% SUCCESS RATE` masterclass cards with USA TODAY, BBC
NEWS, NBC and Daily Mail mastheads (a clean 13 + 17 lockup), SilkSilky's
`Über 10.000 5 Sterne Bewertungen` bedding ads (13), Pear Shapewear's five-star quote card
(10) — but **every one of them is over a non-eligible product**, so none of them is an entry.
That is the rule-two outcome the brief asks for, and it is the main thing this slice shows.

## Brand-verification catches

1. **`jaanadiamant` is not the product brand.** The advertiser page is a creator/affiliate
   page; the destination is `zasuwasportswear.com/collections/leggings-1`. The two entries are
   recorded under **Zasuwa Sportswear**. The same storefront also appears under **Sarah
   Lombardo** (four ads to `/collections/jumpsuits` and `/collections/sleevesless-jumpsuits`),
   so one product brand reaches this slice through two unrelated-looking creator pages. If
   another reviewer has Zasuwa under a different name, these must be merged before any
   per-brand count.
2. **`Janitaeveliinah` → ICIW (icaniwill.fi)**; **`osnapitzsuzan` → adidas** (the link is an
   adidas.pl Originals DoubleClick redirect). Both are creator pages, both rejected on the
   garment, but the listed name is not the advertiser.
3. **`The Workout Witch`** sounds like activewear and carries the provider category "stress
   reduction supplement"; the pixels are an online somatics course. **`Space Motion`** and
   **`EQ Performance`** are outright wrong-entity name matches (a DJ/label and a car tuner).
   **`Contour Aesthetics & Wellness`** is a Botox clinic.
4. **`SilkSilky`** — 135 units, the brand named in the brief for advertising review counts
   that do not appear on its pixels. In this slice the opposite also holds: several of its
   bedding ads *do* carry `Über 10.000 5-Sterne Bewertungen` and
   `10.000+ recensioni a 5 stelle` on the image. Still rejected — the product is silk bedding
   and sleepwear. Those counts are SilkSilky's own source claims and are never usable by
   Celeste.

## Judgement calls I want checked

1. **Advertised product vs. garment worn.** I rejected every Elina Pilates and KX Pilates unit
   even though many of them show leggings clearly — Elina's `50€ / $200 newsletter` series
   (V8182–V8187) is a pair of burgundy leggings filling most of the frame, and KX's class ads
   are full of leggings on reformers. I read "is this leggings?" as "is an eligible garment the
   thing being sold", per the root CLAUDE.md line about rejecting generic apparel ads without
   identifiable leggings for sale. In both cases the product is equipment, a newsletter signup
   or a class pack. **If wave 3 wants garment-presence rather than advertised-product, roughly
   25 Elina/KX units flip to eligible** and would mostly be 08 Lifestyle or 19 Special offer.
   That is the single largest swing in this slice and I would rather it be decided centrally.
2. **V13337/V13338 primary format.** I called 06. A reviewer could argue 05 with a `carousel`
   secondary, since it is only two cards of one colourway rather than a range. Recorded as
   `alternative_considered` on both entries.
3. **Sarah Lombardo garments.** V23383 card 1 reads as a camo tank plus camo leggings at a
   glance; the back view (card 2) shows the camo running continuously from a hood over an open
   back to the ankle, i.e. a hooded catsuit with a separate black bra underneath. I opened five
   cards across the four ads to settle it. To overturn, the deciding frame is card 2 of V23383,
   `media/35b8d4645ef392d6f240559131f0fd7da1e1565cb4601b4e433a5948c5e1431b.jpg`.
4. **V30569 (Wear Ever).** A `TODAS AS CALÇAS até 50% OFF` sale. Two models in dark
   trousers, both cut off at the knee by the price block. Could be leggings, could be skinny
   trousers; the pixels do not settle it, so I rejected rather than guess. A second look is
   cheap if the slice needs volume.

## Units opened at full size (16)

V8168, V13337, V13338, V13482, V19046, V20642, V20644, V23382, V23383, V23384, V23385,
V25348, V25370, V25379, V25386, V30569.

The SilkSilky set is 135 units; rather than open all of them I opened four representative
carousels spanning its apparel-model strips (V25348, V25370, V25379, V25386) and read every
tile on sheets 05–11. All four confirmed chemises, nightgowns, camisole-and-short sets, robes
and loose pyjama trousers. If an adversarial pass wants SilkSilky re-checked, those four
strips are the place to start.
