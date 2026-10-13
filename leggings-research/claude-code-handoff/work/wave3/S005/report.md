# Wave 3 — reviewer S005 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Files written: `work/wave3/S005/classifications.json`, `work/wave3/S005/report.md`. Nothing else.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 (every tile on all 15 contact sheets) |
| Eligible (leggings) entries | 14 |
| Rejected | 281 |
| Opened at full size | 32 units (22 whose own full-resolution assets I opened, plus 10 duplicate ad records whose card media files are byte-identical to V7635's and were therefore viewed at full resolution through those files) |

Distinct advertisers in the slice: 13. Exactly **one** of them (dk active) runs leggings creative.
All 14 entries come from that single brand, so this slice contributes **1 brand**, not 14.

## Entries by format

| Format | Units | Brand |
|---|---|---|
| 01 Features / benefits (secondary: carousel) | 11 — V7635, V7636, V7637, V7638, V7639, V7640, V7644, V7645, V7646, V7647, V7648 | dk active |
| 19 Special offer (secondary: carousel, 06) | 3 — V7641, V7642, V7643 | dk active |

### Best candidate per format

- **01 Features / benefits — V7635** (dk active, 138 recorded days, started 2024-11-20, not live; longevity-based candidate).
  Seven-card Core Collection carousel, one benefit line per card over the garment; card 5/7 is a clean
  high-waist legging crop with a hand in the side pocket under "Available with & without pockets" — the
  single most reusable frame in my slice for a pocket claim. `media/strips/strip_b6Ar7D4b5V6K6tpyGyDw.jpg`.
  V7636–V7640 and V7644–V7648 are the same creative re-run; V7635 has the longest recorded duration of the ten.
- **19 Special offer — V7641** (dk active, 20 recorded days, started 2025-08-18, not live; longevity-based candidate).
  Nine maternity/postnatal cards, each capped by a "SAVE 70%" block with a now/was price, a hand-drawn
  leader label naming the style and a colour-swatch column; 6 of 9 cards are full-length over-bump tights.
  `media/strips/strip_u9Z3SQlJFRQhXdQtOLXt.jpg`. V7643 is the identical nine-card set; V7642 is a ten-card
  variant of the same build.

**No scarce-format candidates.** Nothing in this slice qualified as 02, 03, 04, 06, 09, 11, 12, 13, 15, 16,
17, 18, 20, 21, 23, 24, 25, 26, 27 or 28 as a primary format.

### Formats found zero of — `not found in reviewed sample`

02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18 and 20 as primary formats, and all of
the closing-funnel tags 21–28. Social proof (13) is worth a specific note: the only aggregate-trust
lockups in the slice — Elite Athletic Gear's "12,000+ ★★★★★ REVIEWS" strip, "TRUSTED BY OVER 400,000+
CUSTOMERS", "OVER 1,000,000+ WRISTBANDS SOLD", and ASICS' "Sports Medicine Australia recommended"
endorsement card — are all over necklaces, wristbands, arm sleeves or running shoes. Textbook 13
construction, wrong garment, so all were rejected. Same for 09/17 (ASICS "BEST PADEL SHOE — WORLD PADEL
AWARDS" badge, over a shoe) and 10 (ASICS' Etienne Daguinos quote card and Elite Athletic Gear's
customer-quote arm-sleeve carousel).

## What this slice actually contains

196 of 295 units are ASICS, and ASICS in this window is advertising footwear (NOVABLAST, GEL-NIMBUS,
GEL-KAYANO, SUPERBLAST, MENACE 5, SKY ELITE, netball and kids shoes), a OneASICS membership offer, free
city running events ("Mind Runs / Paris, bouge ton esprit"), FUJITRAIL camps, a Sydney Marathon giveaway,
the Runkeeper app and a reforestation challenge. The two ASICS apparel drops that do appear — Nagino and
Track Club / Heritage — are a sweatshirt-and-sweatpants lounge set and a cap/tee/sweatshirt/sweat-shorts
flat-lay. No ASICS tights product ad exists in the slice.

The remaining brands: Elite Athletic Gear (36 units of arm sleeves, wristbands, cleat covers and pendant
necklaces), Gravity Workouts (19 units of Spanish bungee-workout teacher-training flyers — a service),
AthleticPets.com (dog jerseys and pet bandanas), Move Dance (ballet leotards), MoveRiss (trading cards,
vinyl, a drinks cooler), MotionGrey (standing desks), gym80 (shakers and tees), HAMMER (a back-trainer
bench), Tuga Wear (running tees), Tummy Shield (a pregnancy seat-belt positioner), neeahutri (see below).

## Brand-verification catches

- **V17613 "neeahutri" is ICANIWILL (ICIW)**, a Swedish/Finnish activewear brand. The advertiser name
  matches nothing; the destination is `icaniwill.fi` and the garment carries an "ICIW" wordmark on the
  back of the tank. Still rejected on the garment (see below), but the alias should go in
  `brand-aliases.json` so a future wave does not re-review it as an unknown.
- **dk active** verified by destination host `dkactive.com` plus the wordmark burned into every card —
  not by the advertiser name alone.
- ASICS' OneASICS creative is classified by the provider under categories like "dating services",
  "Dating service", "fashion subscription" and "automotive parts". Those categories are noise; every one
  of those units is a running-shoe or membership ad. Nothing in this slice should be trusted from
  `product_category`.

## Judgement calls — flagged for overrule

1. **Ten OneASICS gear-trial ads where the model wears full-length navy ASICS tights** — V1951, V1953,
   V1968, V1971, V1972, V1973, V1976, V1980, V1981, V1990. I **rejected** all ten. The tights are
   head-to-ankle and unmistakable, but the ad sells a 90-day membership gear trial, the shoe is the sharp
   centred hero, and the destination is `asics.com` membership. If the coordinator wants incidental-wear
   shots in the library, these ten are the set to reinstate, and V1951 (166 recorded days, live) is the
   longest-running. I would not call them leggings ads.
2. **The three dk active maternity carousels classified 19 rather than 06.** Each card is a clean product
   shot of one style in one colourway on a light beige ground — textbook 06 material — but a saturated
   "SAVE 70%" banner with a now/was price sits above the garment on every single card and reads first.
   The guide's rule ("a large discount is 19") decided it. I tagged `06` as a secondary so they can be
   found, and deliberately did **not** put them forward as 06 scarce candidates. If wave 3 is short of
   genuine 06 examples, these are the strongest near-misses in my slice.
3. **The eleven dk active Core Collection ads classified 01 and kept as eligible.** Leggings carry 2 of 7
   cards (the lead card and the pocket card); the others are a long-sleeve top, a neckline crop, a bike
   short, a second top and a two-bra closer. I judged the lead card plus a leggings-specific feature card
   enough to keep them. A stricter reviewer could call this a mixed-collection ad and reject it. My
   confidence field says `medium` for exactly this reason.
4. **Elite Athletic Gear's category carousels (V8203, V8214, V8226) rejected despite containing tights.**
   V8203/V8226 give compression tights 1 of 5–6 cards; V8214 gives "MEN'S TIGHTS" 1 of 10. Compression
   tights are an eligible garment, so this is a defensible reinstatement if the coordinator wants
   men's-tights references — but as whole ads they sell a bundle of headbands, wristbands, arm sleeves,
   shaker cups and t-shirts, so I do not consider them leggings ads.
5. **Move Dance rejected on hosiery.** Pink footed ballet tights are worn in six of the seven units, but
   they are hosiery-type dance tights, explicitly excluded, and the product being sold is the leotard or
   the Fleurie collection.
6. **V17613 (ICIW) rejected on evidence, not on garment.** All four cards crop at the upper thigh. The
   black bottoms are consistent with leggings but could equally be a bike short; the identifiable product
   is the tank top, which carries the only logo. The pixels do not support a leggings call.

## Evidence language

`days` and `live` in every entry are the provider's recorded run duration and status only. Every entry is
labelled **longevity-based candidate**. Nothing here is spend, ROAS, purchases or profit. The "SAVE 70%",
the struck-through AUD prices and the "Sizes AU 6-24" / "Free Shipping & Returns*" lines are dk active's
own source claims, carried as research, never as claims Celeste may make. No health, medical or
drug-comparison claim appeared on any eligible unit, so `claim_warning` is null throughout.

## Method notes

- Every tile on sheets 01–15 was read. Triage from the sheets, then full-size opens for anything that
  could carry a leg garment or a scarce-format device.
- Carousels were judged as whole sequences from the filmstrips plus the individually stored card files;
  card counts seen are recorded per entry (`cards_seen` / `cards_total`).
- Several carousels in the slice are partly video and were not fully captured — V1935/V1936 (2 of 4 cards
  are video), V1893, V1940, V1941 and V1947. None of them changed a call; all were rejected on the
  captured frames plus the destination.
- `headline` and `primary` are copied byte-for-byte from `assignment.json`; all 14 entries are carousels
  whose parent `headline` is an empty string and whose parent `primary` is null. Card-level copy is kept
  separately in a `carousel_copy` field and never merged into the parent fields.
- The eleven Core Collection ads share one creative: identical card media files, identical order,
  identical card copy. They are kept as eleven units per the "record every unit exactly once" rule, and
  the duplication is stated in each `why`.
