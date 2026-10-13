# Wave 3 — reviewer S087 report

Reviewed 2026-10-12. Slice: `work/wave3/S087/assignment.json`, 15 contact sheets, 14 advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings entries) | 3 |
| Rejected (non-leggings / non-apparel) | 291 |
| Opened at full size | 18 |

Every unit appears exactly once across `entries` and `rejections`.

**Format counts across entries:** 05 Product-focused hero x 2, 19 Special offer x 1.

**Scarce formats found: none.** Formats 02, 03, 04, 06, 09, 11, 12, 13, 15, 16, 17, 18, 20, 21,
23, 24, 25, 26, 27 and 28 are all `not found in reviewed sample` on an eligible garment. So are
01, 07, 08, 10 and 14. See "format-perfect but ineligible" below — this slice does contain clean
09 and 01 constructions, but over a hip-thrust machine and a men's T-shirt.

## Why the yield is this low

The slice is dominated by advertisers that sell no leggings at all:

| Advertiser | Units | What the pixels actually sell |
|---|---|---|
| Oh Polly | 94 | Going-out dresses, gowns, swimwear, corsets, skirts — 1 possible flare legging |
| Pingüinos Expediciones | 82 | Ushuaia / Patagonia excursions, transfers, Antarctic cruises — wrong entity |
| Cotton On Body | 53 | Swim, sleepwear, lounge, bras, shorts, cargo trousers — 1 leggings ad |
| Strong Pilates | 23 | Studio **franchise opportunity** ("NOW FRANCHISING", "Own a STRONG") |
| BootySprout | 13 | A hip-thrust / glute machine |
| Public Rec | 10 | Men's chino shorts, polos, loose trousers, bags |
| Fit24 (5), Excelerate Performance (4), Great North Run (3) | 12 | Gym memberships, car tuning parts, a running event |
| Rogelli Sportswear | 2 | Cycling jerseys and accessories |
| erica.m.taylor, marritpleunie, Sweatcrush | 3 | Running shorts, running shorts, a men's T-shirt |
| Contur | 2 | Activewear — 1 leggings ad, 1 text-only giveaway graphic |

## Best candidate per format

**05 Product-focused hero**

- **V6319 — Contur**, `media/4f13c153cade19e60ad51b76b1b2a0fdb693ce5fe50f5e0cea49348d41ba2ea9.jpg`
  — the only clean hero in the slice: full-length cobalt leggings, ankle to waistband visible,
  flat industrial backdrop, no device competing except a two-word slogan and the brand URL.
  2,230 recorded days, not live, started 2019-08-03. Longevity-based candidate.
- V18676 — Oh Polly. Listed as a 05 entry but **low confidence on the garment** (see below);
  do not put it forward as a hero reference until the eligibility call is settled.

**19 Special offer**

- **V6538 — Cotton On Body**, `media/eca63bf3b3bf1631fb3d26460614ad6383ee346d28c1ab6c8789fec0cfa2e515.jpg`
  — "Hey, Students! Want to unlock your 20% off discount?" set large over a daylight street shot of
  grey marle leggings. 39 recorded days, not live, started 2026-08-28. Longevity-based candidate.
  Note the duplicate group: `dup_ids` carries a second ad id (`UK6HYfm9GbVXpDzFk3Bn`).

## Judgement calls I want overruled or confirmed

1. **V18676 (Oh Polly) — eligibility.** My single weakest entry. Black stretch-jersey trousers:
   high flat waistband, no fly or belt loops, fitted through hip and upper thigh, flaring from the
   knee to a wide hem. I read that silhouette as a flare legging, which the brief lists as eligible.
   Against it: Oh Polly is a party-dress brand, the fabric drapes rather than compresses, and it is
   styled as a fashion trouser. If the reviewer disagrees, move it to rejections — the entry is
   flagged `confidence: low` for exactly this.
2. **V22803 (Rogelli Sportswear) — rejected, but one tile does show leggings.** The "ZOMER SALE 30%
   KORTING!" grid has 14 product tiles; one is a woman in full-length black cycling tights, which
   would be eligible on its own. I rejected the unit because the creative is a brand-wide seasonal
   sale assortment (jerseys, bib shorts, helmet, socks, sunglasses, tri suit) in which tights appear
   once and are not the subject. Overrule if the coordinator wants assortment ads counted.
3. **V6565 (Cotton On Body) — rejected flare pant.** Striped fold-over-waist flare pant with
   slippers, from the sleepwear line. The fold-over waistband is a yoga-pant marker, but the leg is
   relaxed from the hip down rather than fitted, so I called it a lounge/sleep flare. This is the
   mirror image of call 1 and the two should be decided with one rule.
4. **V6539 (Cotton On Body) — rejected sibling of an accepted ad.** Same student-offer shoot and
   same outfit as V6538, but this square crop ends at mid-thigh with the tied top over the hip, so
   no hemline, leg shape or ankle is visible. I judged it on its own pixels per Rule one and
   rejected it. If same-shoot inference is allowed, it becomes a second 19 entry.
5. **V6538 — format 19 vs 04 VIP list.** The offer is eligibility-gated and the destination is
   `cottonon.com/UK/UNiDAYS.html`, a student-verification page, so an argument exists for 04. I used
   19 because the lesson defines 04 as member/customer-only exclusivity, which a student discount is
   not. 04 is a scarce format and I did not want to inflate it.
6. **V6319 — format 05 vs 08 Lifestyle.** The brick facade is a real exterior, which normally points
   to 08. I chose 05 because nothing in the frame shows lived use or activity; the wall functions as
   a styled surface. Reasonable people could flip this.

## Brand-verification catches

- **Contur** verified from the pixels: the on-image wordmark reads `CONTUR` with
  `WWW.CONTURUK.COM`, and the destination is `instagram.com/conturuk`. The provider's
  `product_category` for the second Contur unit (V6320) is `None`, and that unit turned out to be a
  text-only NHS giveaway graphic with no garment at all.
- **Pingüinos Expediciones** is a travel operator, not an apparel brand — 82 of 294 units, 28% of
  the slice, are a wrong-entity name match.
- **Excelerate Performance** is a car tuning shop (exhausts, intakes, steering wheels), not a
  performance-apparel brand.
- **Strong Pilates** ads are franchise-sales ads aimed at prospective studio owners, not consumer
  product ads, despite "pilates" sitting squarely in the category.
- **Cotton On Body**'s `product_category` values are unreliable against the pixels: V6545 is tagged
  `home textiles` but shows striped shorts; V6547 and V6549 are tagged `travel services` but show
  swimwear; V6527 is tagged `activewear` and shows no garment at all.

## Format-perfect constructions found over the wrong garment

Recorded because the construction is worth copying even though the unit is rejected:

- **V4073 — BootySprout**, carousel, 3 cards: card 1 a *SHAPE* "Best At-Home Glute Trainer" award
  page, card 2 the product cutout, card 3 an attributed expert-review block credited to a
  NASM-certified trainer and *Shape* senior fitness editor. That is a textbook **09 PR / review**.
  The product reviewed is a hip-thrust machine, so it is rejected on the garment.
  Any review count or endorsement in it is BootySprout's own source claim, not a verified fact.
- **V26866 — Sweatcrush**: navy tee with "Comfortable & Quick-drying", "Lightweight & Breathable",
  "Moisture-wicking" callout panels down the right edge — a clean **01 Features / benefits**
  layout, over a men's T-shirt.
- **V4074 — BootySprout**: "PT recommended", "See results in as little as 4 weeks", "Easy on the
  knees" arranged around the product — another clean 01, over fitness equipment.
  `claim_warning`: the 4-week results claim and "strengthens back muscles without compressing the
  spine" are health claims made by that advertiser and must not be carried across.

## Method notes

- All 15 contact sheets read tile by tile; 18 units opened at full size from `media/`, including
  every ambiguous hemline and every unit I classified or seriously considered classifying.
- Carousels were judged across the whole strip. One discrepancy worth flagging to the coordinator:
  **V8495** (erica.m.taylor) has a strip header reading "CAROUSEL - 9 cards in order" while the
  cards themselves are labelled `card 1/5` ... `card 5/5`. I reviewed the 5 cards present; the unit
  is rejected either way (running shorts and a running belt bag throughout).
- `days` / `live` / `started` are the provider's recorded run duration and status only. Every
  candidate above is labelled **longevity-based candidate**; nothing here evidences spend, ROAS,
  purchases or profit.
- No network calls, no downloads, no image generation. Only
  `work/wave3/S087/classifications.json` and `work/wave3/S087/report.md` were written.
