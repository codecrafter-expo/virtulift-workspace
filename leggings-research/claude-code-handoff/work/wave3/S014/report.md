# Wave 3 - reviewer S014 report

Reviewed 2026-10-12. Slice: `work/wave3/S014/assignment.json`, 15 contact sheets (20 tiles each,
last sheet 15).

## Counts

| Metric | Count |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings entries) | 0 |
| Rejected (non-leggings) | 295 |
| Opened at full size | 16 |

Full-size opens (original image or carousel filmstrip, not the contact-sheet thumbnail):
`V10349`, `V12215`, `V12216`, `V12556`, `V13291`, `V18815`, `V18816`, `V18817`,
`V22080`, `V22081`, `V22082`, `V22083`, `V22084`, `V22085`, `V31429`, `V31430`.
Where several units share byte-identical card media (Sheertex x2, WISKII x3, Aerie x6,
Oner Active x2) the one strip opened covers each of them; the shared `local_image` hashes are
listed in `assignment.json` and match exactly.

## Result: no eligible creative in this slice

Every one of the 20 main formats, and every closing-funnel tag, is
**not found in reviewed sample** - because nothing in the slice advertises leggings, so there was
nothing to classify. This is a genuinely empty slice, not a thin one.

The 14 advertisers break down as:

| Advertiser | Units | What the pixels actually show |
|---|---|---|
| Katyayani Organics | 142 | Indian agricultural inputs: fertiliser sacks, insecticide/fungicide bottles, humic acid, app-download and sale graphics |
| Hit N Move | 63 | Boxing: headgear colourway carousels, horse-hair gloves, body protector, glove singles |
| Training Courses | 31 | "Government-supported Pet Welfare Program" lead-gen graphics (no product at all) |
| Fitwearpro - Personalized Gifts | 17 | Personalised memorial giftware: tumblers, suncatchers, metal signs, acrylic plaques, embroidered tee/sweatshirt |
| FitnessLab | 13 | Danish gym: HYROX event entry and free-August-membership offers |
| Osuva Range & Training | 9 | Indoor shooting range sessions, gift cards, instructors |
| Rachel L Shea | 6 | Aerie new-arrivals creator carousel - plaid maxi dress + denim jacket |
| Performance Riders | 4 | Dressage riding courses and a free video workshop |
| Olga Tarasiuk | 3 | WISKII Active scalloped white a-line tennis dress |
| Hailey Miller | 2 | Sheertex sheer tights in Walmart packaging (hosiery) |
| Yari Rodriguez | 2 | Oner Active "Pace Capsule" - sports bra + running skort |
| inkedhousewife | 1 | Zasuwa Sportswear short jumpsuit (mid-thigh shorts romper) |
| Oak.thedoodle | 1 | PeachSkinSheets bedding, dog on pink sheets |
| Virgo Move | 1 | Children's full-face skatepark helmet |

## Brand-verification catches

The listed `brand` is the Facebook page, which for six advertisers is **not** the brand being sold.
Recorded in the rejections so the pool is not re-walked:

- **Hailey Miller** (`V12215`, `V12216`) -> **Sheertex** tights, sold through Walmart; destination
  `instagram.com/haileyemilller`. Creator page, third-party product.
- **Rachel L Shea** (`V22080`-`V22085`) -> **Aerie** (`ae.com/us/en/c/aerie/new-arrivals`). Creator
  page running Aerie's catalogue carousel. Note this is the same Aerie whose
  `200+ MILLION HAPPY BOOBS` creative the brief flags - here the garment is a maxi dress, again not
  leggings.
- **Olga Tarasiuk** (`V18815`-`V18817`) -> **WISKII Active** (`wiskiiactive.com`). Model page.
- **Yari Rodriguez** (`V31429`, `V31430`) -> **Oner Active** (`uk/us.oneractive.com`). Artist page.
- **inkedhousewife** (`V13291`) -> **Zasuwa Sportswear** (`zasuwasportswear.com`). Creator page.
- **Oak.thedoodle** (`V18658`) -> **PeachSkinSheets** (`peachskinsheets.com`). Pet page, bedding
  product - the reverse of the brief's "Dog and Country" case.

Oner Active, WISKII, Aerie and Zasuwa all do sell leggings elsewhere; **the creatives in this slice
do not show them**, and I did not let the brand pull a non-leggings garment through.

## Near misses, and why each failed

Each of these was opened at full size precisely because it was the kind of call that turns on a
hemline or a waistband.

- **`V31429` / `V31430` - Oner Active, 5 cards, 62 recorded days, live.** The strongest-looking
  activewear in the slice: a running track, a matching mint bra, clean light. Cards 2-5 show the
  lower garment is a **pleated running skort with built-in shorts**, hem well above the knee, and
  card 4 shows the skirt panel flaring mid-stride. Skorts are explicitly excluded. Rejected.
- **`V13291` - Zasuwa Sportswear, 3 cards.** Gym mirror shots of a white one-piece; the destination
  collection is `short-jumpsuits`. The legs end at mid-thigh - a **shorts romper**, not a leggings
  jumpsuit. Rejected on both counts (jumpsuit; shorts length).
- **`V12215` / `V12216` - Sheertex.** Legwear, and skin-tight, but the retail packaging and the
  sheer denier are unmistakable **pantyhose / sheer tights**, an excluded category. Rejected.
- **`V12556` and the 23 sibling Hit N Move units.** Equestrian-styled carousel for horse-hair
  boxing gloves. The only legwear anywhere in it is a rider's **white breeches** in card 2, and the
  product is gloves. Rejected.
- **`V10349` - FitnessLab.** The background model genuinely wears dark leggings. The ad sells
  **free gym signup for August**; the garment is incidental wardrobe behind a text card, no product.
  Rejected. (Flagging this as my one judgement call open to overrule - see below.)
- **`V22080`-`V22085` - Aerie.** Nine cards of outfit photography that could plausibly have held a
  legging look. Every card is the same **plaid maxi dress and denim jacket**. Rejected.

## Judgement calls I would like reviewed

1. **`V10349` (FitnessLab).** I rejected a creative in which leggings are visibly worn, because the
   advertised product is a gym membership. I read the eligibility rule as "the creative advertises
   leggings", not "leggings appear somewhere in frame". If the wider sweep wants incidental-wear
   captures, this unit (and `V10344` / `V10346`, athletes on a HYROX podium) would be the three to
   revisit. None would be a usable format reference regardless - the garment is unreadable under
   the text overlay.
2. **Equestrian breeches.** `V12556` and its 23 siblings show a rider in white breeches. Breeches
   are a close-fitting riding trouser with a fly, not leggings, and the ad sells gloves. If a later
   wave decides riding tights count, this is the group to re-open.

## Evidence language

No entry is proposed, so nothing carries a candidate label. For completeness: all `days` / `live`
values in this slice are the provider's **recorded run duration and status only** - never spend,
ROAS, purchases or profit - and any ad I had proposed would have been labelled
**longevity-based candidate**.

No review counts, ratings, customer totals or endorsements appear on any pixel in this slice, so
there are no competitor source claims to pass on.

`claim_warning` material noted but not entered (all non-leggings, recorded here only so a later
pass does not reuse it): Katyayani Organics creatives carry agricultural efficacy claims such as
"100% effective against leaf curl virus", "Guaranteed results after 1st use" and a "Mycinmax -
Powerful antibiotic for total crop protection" graphic; the 31 "Training Courses" units present a
**"Government-supported Pet Welfare Program"** with a US federal-style seal and "138,697 people have
applied", which reads as an official-government affiliation claim. Neither set is usable as a
creative reference for Celeste.

## Method notes

- All 15 contact sheets read tile by tile; 16 units opened at full size.
- Calibrated first on `references/frames/1290.jpg` (05 Product hero) and `references/frames/1800.jpg`
  (13 Social proof).
- No API calls, no network, no downloads, no image generation. Everything read from local disk.
- `headline` / `primary` were not copied into any entry because there are no entries; rejections
  carry code, id, listed brand, reason and full-size flag only.
- Every one of the 295 units appears exactly once, in `rejections`, in `classifications.json`
  (asserted at write time).
