# Wave 3 — reviewer S034 report

Reviewed 2026-10-12. 15 contact sheets, 294 visual units, 14 listed advertisers.
Calibrated against `references/frames/1290.jpg` (05) and `references/frames/1800.jpg` (13)
before starting, and read `references/FORMAT_GUIDE.md` in full.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 89 |
| Rejected | 205 |
| Opened at full size (own pixels, not just the sheet) | 49 (32 entries, 17 rejections) |

Every unit appears exactly once across `entries` and `rejections`. `headline` and `primary`
were copied byte-for-byte from `assignment.json` and verified programmatically; empty strings
were written as `null`.

### Format distribution of the 89 entries

| Format | n | Brands |
|---|---|---|
| 08 Lifestyle | 39 | GearBunch 33, TSE Athletics 4, Stronger 2 |
| 06 Simple product carousel | 14 | TSE Athletics 9, GearBunch 5 |
| 16 Product comparison | 12 | GearBunch 12 |
| 01 Features / benefits | 11 | GearBunch 9, TSE Athletics 2 |
| 05 Product-focused hero | 5 | GearBunch 4, CurveWow 1 |
| 14 Combination | 5 | GearBunch 4, Rachel Shapewear 1 |
| 07 Product drop | 3 | TSE Athletics 3 |

Only four genuine leggings advertisers are in this slice: **GearBunch** (67 entries),
**TSE Athletics** (18), **Stronger** (2, running on the creator page `lacemarie`) and
**Rachel Shapewear** (1), plus a single eligible **CurveWow** unit. 84 of the 89 entries carry
a recorded run duration of ≥60 days and 82 ≥180 days — **longevity-based candidates only**;
`days` and `live` are recorded run duration and status, never spend, ROAS, purchases or profit.

### Rejections by listed advertiser

Shaka Wear 126 · CurveWow 20 · TSE Athletics 19 · Healthcare Training 15 · Tummy to Mummy 9 ·
Outdoor Voices (KR) 6 · Texturo 4 · Serena Novikov 3 · Ally 1 · Bringinthebass 1 · judi_ooo 1.

## Best candidates per format

**16 Product comparison** — the strongest find in this slice.
- `V11320` GearBunch — a hard vertical split labelled `GEARBUNCH` | `OTHER`, printed legging
  against a plain black one, no other copy anywhere. Cleanest comparison construction here.
- `V11321` GearBunch — same split labelled `BORING` | `EXPRESSIVE`; the labels carry the
  argument instead of the brand name, which is the more portable version.
- `V11322` GearBunch — `Gearbunch` | `Other`, shot as two hip-to-knee crops so the print
  difference, not the model, is what you compare.
- `V11273` GearBunch — the best of the nine-strong BEFORE/AFTER family: a sheer grey legging
  labelled `BEFORE: SEE-THROUGH & BORING` above the brand's legging labelled
  `AFTER: PROUDLY USA MADE & NEVER SEE THROUGH`, joined by a green VS badge.

**06 Simple product carousel**
- `V11332` GearBunch — five cards, each a plain studio product photo (front and back in one
  card) of a different Halloween print on light grey. Nothing argues; you just swipe styles.
- `V11330` GearBunch — the Christmas equivalent, five different prints.
- `V28695` TSE Athletics — a five-card `MOTION FULL PRODUCT LINE-UP` walking leggings, shorts,
  a waistband detail, the colour palette and the tops card. Medium confidence (see below).

**01 Features / benefits**
- `V28683` TSE Athletics — three pin-dot callouts (`MATIÈRE DOUCE`, `SCULPTANT`,
  `SCRUNCH DISCRET`) landing on the waistband and seat seam of the brown Motion legging. The
  cleanest 01 in the slice because the callouts are on the leggings, not on a top.
- `V11279` GearBunch — a legging cut-out ringed by four circular callouts
  (`Never See Through Always Squat Proof!`, `Perfect For Every American!`, `Get Up To 15% OFF!`,
  `Made In The USA`). Textbook lesson-format-01 geometry.
- `V11295` GearBunch — the biker-print execution of the same template.

**05 Product-focused hero**
- `V11318` GearBunch — black mandala-print leggings filling ~80% of the frame on a plain
  gradient, one headline (`Boring Leggings Banned!`) and one positioning line. The closest
  thing here to the lesson's 21:30 reference.
- `V11324` GearBunch — the same discipline in a darker register (`EDGY. EMPOWERED. UNIQUE.`).

**08 Lifestyle**
- `V28715` TSE Athletics — one model on a hilltop above a hazy valley at sunrise, bra and
  leggings set, only a brand lockup over the image. The setting is the whole ad.
- `V14205` Stronger (on `lacemarie`) — five creator cards outside a black-timber café, brown
  leopard leggings, no text at all. Real UGC rather than a studio imitation of it.
- `V11308` GearBunch — outside a roadside `DINER` on a motorcycle; the strongest of the
  untouched GearBunch UGC photos.

**14 Combination**
- `V22087` Rachel Shapewear — five co-equal devices in one frame (aggregate headline, three
  customer quotes, a DAY 1 / WEEK 6 pair, four construction icons, an offer footer). Carries a
  `claim_warning`: see below.
- `V11327` GearBunch — a five-card sequence that runs a detail shot, a star-rated quote, a
  `BASIC | GEARBUNCH` comparison, a lived-setting shot and a three-step diagram.

**07 Product drop**
- `V28684` TSE Athletics — clean white studio, `NOUVEAUTÉS SWEATS`, newness is the only
  message. Recorded for completeness; the launched item is the sweatshirt, so it is library
  material rather than a leggings-format reference.

## Formats found zero of in this slice

`02 Benefits (Notes)` · `03 Ingredients` · `04 VIP list` · `09 PR / review` ·
`10 Review / testimonial` (as a primary) · `11 Samples / trial / welcome kit` ·
`12 Google screenshot` · `13 Social proof` (as a primary) · `15 #1 best seller` ·
`17 Press / magazine` · `18 Bundles` · `19 Special offer` (as a primary) · `20 Gift` —
**not found in reviewed sample**.

Two near-misses worth stating so nobody re-checks them:
- **13 Social proof.** `V11319` carries a `4.9★` chip in the lower-left corner with no review
  count and no source — a tiny incidental star badge, which the project brief explicitly calls
  weak. Classified `05`. `V22087`'s `WHAT 20,000 WOMEN DISCOVERED BY WEEK 6` is an aggregate
  figure, but it sits beside four other co-equal devices, so it is `14` with `13` tagged.
- **10 Review / testimonial.** Real single-customer quotes exist, but only as one card inside
  multi-device GearBunch carousels (`V11326`, `V11327`, `V11329`), never as the primary.

## Brand-verification catches

1. **`lacemarie` → Stronger.** `V14205` and `V14206` are listed under the creator handle
   `lacemarie`; both point at `www.strongerlabel.com`. The promoted brand is **Stronger**, not
   the creator. Count them under Stronger.
2. **`judi_ooo` → SilkSilky.** `V13690` is listed under a personal handle but points at
   `uk.silksilky.com/collections/womens-silk-sleepwear`. Rejected anyway (pyjama set).
3. **`Serena Novikov` → Wiskii Active.** `V24132`–`V24134` all point at `wiskiiactive.com`.
   Rejected (skort, skirt, catsuit).
4. **`Ally` → Everlane.** `V1120`'s destination is `everlane.com`; the listed advertiser name is
   unrelated. Rejected (no leggings).
5. **Three pure wrong-entity matches**: `Healthcare Training` (nursing-course ads, 15 units),
   `Texturo Sculptural Decor` (wall panels, 4), `Tummy to Mummy` (Greek midwifery practice, 9).
6. **`Shaka Wear` is a real apparel brand with no leggings** — 126 units of men's heavyweight
   tees, hoodies, sweatsuits, varsity jackets, baggy denim, cargo pants and house shoes. Every
   one was looked at before rejection; the brand should be marked as checked-and-empty so wave 4
   does not re-sweep it.

## Claim warnings

Only one entry carries a `claim_warning`: **`V22087` Rachel Shapewear**. Its pixels assert
`FASCIA-DEPTH TARGETING`, `LYMPHATIC SUPPORT`, `3D COMPRESSION` and `VISIBLE SMOOTHING`
alongside a `DAY 1` / `WEEK 6` thigh before-and-after and a `20,000 women` adoption figure.
These are the advertiser's own unverified source claims about a cosmetic/physiological effect.
They are not evidence, must never be restated as fact, and must never be adapted into a claim
for any other brand.

Everything else on competitor pixels in this slice — `Never See Through`, `Always Squat Proof`,
`Made In The USA`, `Get Up To 15% OFF`, `4.9★`, the star-rated customer quotes, `90-Day
Money-Back Guarantee`, `Buy 2 Pairs, Get FREE Shorts` — is likewise **that advertiser's own
source claim**, recorded verbatim in `visible_text_ocr` for research only.

## Judgement calls I would accept being overruled on

1. **The GearBunch BEFORE/AFTER family (9 units) is `16`, not `25`.** The on-image labels
   literally read BEFORE and AFTER, which pulls towards 25. I went with 16 because the two
   panels show two *different products* (a sheer competitor-style legging vs the advertiser's),
   not a state change in one, and the FORMAT_GUIDE says explicitly that a comparison of two
   brands is tagged Comparison rather than automatically Before & after. 25 and 23 are recorded
   as secondary tags on every one of them, so a reviewer can flip the primary without losing
   information. Affects `V11273 V11274 V11275 V11288 V11294 V11297 V11304 V11310 V11313`.

2. **The GearBunch sticky-note family (9 units) is `08`, not `02`.** A hand holds a yellow
   handwritten post-it into frame over a candid photo — an unmistakable informal note treatment,
   and it is the dominant graphic device. I did *not* call it 02 because it carries one
   statement, never a list of reasons, and format 02 exists to describe a benefit checklist. If
   the project wants the note *treatment* captured rather than the note *content*, these flip to
   02 and would become the only 02 evidence in the slice. Affects `V11276 V11283 V11287 V11289
   V11293 V11298 V11299 V11309 V11317`.

3. **Hero-garment rule for mixed outfits.** TSE Athletics runs many creatives where the item
   being sold is a sweatshirt, fleece jacket or zip top and leggings are the styled bottom. I
   applied one rule consistently and state it here: **kept as an entry when eligible leggings are
   clearly depicted and a substantial part of the composition** (`V28684 V28685 V28686 V28688
   V28689`), **rejected when no bottoms are in frame or only a waistband shows, so length cannot
   be read from the pixels** (`V28687 V28690 V28691 V28692 V28694 V28718`). Each kept entry says
   in `why` that the advertised item is the top; none is put forward as a format reference.

4. **TSE's 8-card carousel (10 duplicate units) is a rejection.** Judged across the whole
   sequence it sells tops, bras, bike shorts, a zip jacket and a flared one-piece jumpsuit;
   leggings appear only as the styled bottom on card 1. Affects `V28696 V28697 V28699 V28702
   V28706 V28707 V28708 V28709 V28710 V28711`.

5. **`V28682` is a rejection as a one-piece unitard.** At thumbnail size it reads as a bra and
   leggings. At full size the brown fabric is continuous from shoulder over the hip to the leg
   with an open racer back and no waistband — a sleeveless unitard, which the eligibility list
   excludes. This is the single call in the slice most likely to be wrong in my favour, so I
   rejected it rather than risk pulling an ineligible garment through.

6. **`V11325` is `08`, not `14`.** Three of its five cards are lived settings, so lifestyle
   leads; its sibling carousels (`V11326`–`V11329`) are more evenly mixed and are `14`.

7. **`V7028` CurveWow is `05` at medium confidence.** The crop ends above the knee, so full
   length is inferred from an unbroken, hemless leg line rather than seen outright.

## Duplicate groups (for the integrator)

These are template or asset duplicates, not independent creatives. Pick one per group.

- **16 / BEFORE-AFTER VS, one template, 9 units**: `V11273 V11274 V11275 V11288` (patriot prints)
  and `V11294 V11297 V11304 V11310 V11313` (biker prints).
- **16 / labelled split, 3 distinct executions**: `V11320`, `V11321`, `V11322` — keep all three.
- **01 / “Why Didn't These … Exist Sooner?”, one template, 9 units**: `V11279 V11281 V11284
  V11285` (patriot) and `V11295 V11303 V11306 V11311 V11316` (biker).
- **08 / advertorial hook, one template, 9 units**: `V11280 V11282 V11286 V11290` (patriot) and
  `V11300 V11305 V11307 V11312 V11314` (biker).
- **08 / sticky note, one template, 9 units**: see judgement call 2.
- **06 / GearBunch**: `V11330` = `V11331` (identical Christmas card set);
  `V11332` = `V11333` = `V11334` (identical Halloween card set).
- **06 / TSE Athletics**: `V28695 V28698 V28700 V28701 V28703 V28704 V28705 V28712 V28713` are
  **one creative** — all nine carry byte-identical card lists. Count as a single reference.

## Method notes

- Every tile on all 15 sheets was examined; nothing was triaged out on brand name, provider
  category, headline or ad copy alone.
- 49 units were opened at full resolution: every unit classified into a scarce format, every 05
  and 01 put forward as a best example, and every rejection where the thumbnail was ambiguous
  (`V7026 V7031 V7040 V13690 V24132 V24133 V24134 V28682 V28687 V28690 V28692 V28694 V28696
  V28714 V28716 V28718 V32356`).
- Carousels were judged across their whole card sequence; the number of cards read is stated in
  each `why` and recorded in `carousel_cards`.
- No API calls, no network access, no downloads and no image generation were used.
