# Wave 3 reviewer S061 — slice report

Reviewer: **W3-S061** · Reviewed: **2026-10-12** · Package root: `leggings-research/claude-code-handoff`

## Counts

| Metric | Count |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings entries) | 6 |
| Rejected (non-leggings) | 288 |
| Opened at full size | 20 (6 entries + 14 rejections) |
| Distinct brands in slice | 14 |
| Distinct brands contributing an entry | 4 |

Format spread of the 6 entries: **05** ×3 · **06** ×1 · **08** ×1 · **19** ×1.

This is a low-yield slice. Of the 14 advertisers, nine sell nothing that could ever be
eligible (powerlifting accessories, home elevators, commercial gym equipment, physiotherapy,
a stretching certification course, children's dance classes, graphic t-shirts, Nike footwear),
one sells men's training shorts and tops only, and one — Varley, 74 units, a genuine
activewear brand — ran an entirely fashion-separates window in this sample. Every tile was
looked at before rejection.

## Best candidate per format

**05 Product-focused hero**

- **V3895 — Boody (boody.se), 21 recorded days, inactive.** Rear three-quarter of seamless
  full-length black leggings on a plain studio sweep, model cropped at the bra line, zero
  overlaid text of any kind. The cleanest 05 in the slice and the one I would put forward.
- **V3896 — Boody, 20 recorded days, live at snapshot.** Same product seated on a beige sweep,
  BOODY wordmark woven into the waistband. Good second reference; shows the waistband detail
  a hero crop usually loses.
- **V3894 — Boody, 29 recorded days, inactive.** Black flare/bootcut yoga pant, fold-over knit
  waistband, no closure. Same studio treatment. Softer garment call (see below).

**06 Simple product carousel**

- **V24118 — Zasuwa Sportswear (advertiser page "Senorita0001"), 51 recorded days, inactive.**
  Five cards, one wet-look legging outfit, shot front / close / side-rear / doorway / close
  against a plain stucco wall. One product across angles, no text on any card.

**08 Lifestyle**

- **V0915 — ICIW / I CAN I WILL (advertiser page "Ainotuomaala"), 155 recorded days, inactive.**
  Six creator mirror-selfie cards in a real apartment. Longest recorded duration of any entry
  in the slice. Mixed garment set — see judgement calls.

**19 Special offer**

- **V14506 — Legging Envy, 1 recorded day, inactive.** Fleece-lined leggings with the fleece
  interior peeled back to show the lining, under a BOGO-free + free-shipping autumn sale.

All durations above are the provider's **recorded run duration and status only** — they are
**longevity-based candidates**, not evidence of spend, ROAS, purchases or profit. V14506 and
V3896 in particular are 1-day and 20-day records and are kept as references, not as winners.

## Formats found: zero in reviewed sample

The following formats were **not found in reviewed sample** over an eligible (leggings)
garment in this slice:

01, 02, 03, 04, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 23, 24, 25, 26, 27, 28.

Three near-misses are worth recording because the *construction* is textbook and only the
garment fails — they are logged in `rejections`, not entries:

- **V29527 (Varley)** — "The Pant Guide" carousel: The Wide Leg / The Tapered Leg / The
  Straight Leg, one silhouette per card with a one-line descriptor. A clean **16/24**
  construction over wide-leg, tapered and straight trousers. Ineligible garments.
- **V5091 / V5113 / V5121 (Centric Sportswear)** — cause → solution diagrams
  ("Restrictive fit / Trapped heat / Limited mobility" → "Tectron compression / Open
  silhouette / High-stretch movement"). Clean **23 problem-solution** layouts over men's
  compression tanks.
- **V5115 / V5082 (Centric)** — a five-star row with an attributed customer quote
  ("— Eric L., Centric Customer"). A clean **10** construction over men's shorts.

None of these may be counted as leggings references.

## Brand-verification catches

- **"Ainotuomaala" is not a brand.** It is the creator page running the ad; the destination is
  `icaniwill.fi` and every carousel card's headline/title field reads *ICIW Sportswear |
  Training and Gym Clothes*. Recorded as **ICIW (I CAN I WILL)**.
- **"Senorita0001" is not a brand.** Provider category reads "Blogger"; the destination is
  `zasuwasportswear.com`. Recorded as **Zasuwa Sportswear**.
- **"Daisybirchall" (V7147) is a creator page running Nike creative** — destination
  `nike.com/gb/w/nike-moon-shoe-shoes`. Ten cards of footwear editorial, no leggings.
- **Provider categories are unreliable in this slice and were ignored.** Observed: a Centric
  men's tee carousel categorised "Copper cookware"; a Varley DoubleSoft carousel categorised
  "soft mattresses" and another "software application"; a Big Bear wrist-wrap carousel
  categorised "food delivery service"; Centric joggers categorised "shipping service".
- **Copy that the pixels do not support.** Boody V3894's primary text sells "Relaxed Pants"
  with four benefit bullets, but the image carries **no** benefit callouts at all — it is a
  bare studio hero, which is why it is 05 and not 01. Centric's "Shop today & save 15% with
  code WELCOME15" headline appears on dozens of units whose images carry no discount; this is
  another reason none of them were read as 19.

## Judgement calls I want overruled if the verifier disagrees

1. **V14506 (Legging Envy) — 19 vs. something else.** The superlative
   "Best fleece leggings. Period." is set roughly three times larger than
   "Autumn sale: BOGO free + free shipping!". I chose **19** because the quantity promotion is
   the only concrete, actionable device and it carries the CTA button. A reviewer could
   reasonably argue the offer is not the loudest element. I deliberately did **not** call 15:
   "Best fleece leggings" is a quality superlative, not a sales ranking or bestseller label,
   and there is no ranking, review count, rating or badge anywhere on the pixels.
2. **V24118 (Zasuwa) — 06 vs. 08, and the garment call.** The five cards are one outfit across
   angles with no text, which is the 06 pattern; but they are creator photographs outdoors,
   not catalog stills, so 08 is arguable. I ruled against 08 because the blank stucco wall
   carries nothing. Separately, the legging's faux-leather yoke carries a **decorative belt
   loop and buckle applique** — the one detail that could be read as a faux-leather skinny
   trouser. I kept it because there is no fly and no waistband closure and the leg is moulded
   skin-tight from waist to ankle (confirmed on the full-size side/rear card).
3. **V3894 (Boody) — flare yoga pant.** The flare below the knee is pronounced. It is eligible
   under "flared/cropped-flare yoga pants" and the hip-to-knee fit is legging-tight with a
   rolled knit waistband and no closure, but a stricter reviewer could call it a relaxed knit
   trouser. Marked medium confidence.
4. **V0915 (ICIW) — mixed carousel.** Three of six cards are eligible (black flare yoga pant,
   burgundy flare legging, mauve high-waist legging); the other three are loose sweatpants and
   a loose grey pant. I kept the unit as an entry because leggings are genuinely present and
   prominent, and said so in the evidence. If the rule is "the majority of cards must be
   eligible", this becomes a rejection.
5. **V29506 / V29507 (Varley) — rejected despite visible leggings.** Both show printed leggings
   on the model, but the hero garment is outerwear (quilted jacket, half-zip sweatshirt) under
   a "Fall arrivals" line, and the leggings are cropped by the frame. I rejected them as
   outerwear creatives. Same reasoning applied to **V5148 (Centric)**, where the image names
   the compression *tee* and the dark bottoms are uncalled-out styling.
6. **StretchCoach (26 units) — rejected en bloc.** The demo model wears maroon leggings in
   roughly half of them, but the product advertised is an assisted-stretching certification
   course; no garment is named, priced, linked or offered. Rejected as non-apparel.

## Claim warnings

Only one entry carries a claim warning: **V14506**, for the unsubstantiated superlative
"Best fleece leggings. Period." and for unverified offer terms. That superlative is that
advertiser's own source claim and is not a claim Celeste may repeat. No health, medical or
drug-comparison claim appeared on any eligible creative in this slice.

## Method notes

Read all 15 contact sheets tile by tile against the per-unit metadata (brand, destination
host, recorded days/status, headline and primary copy) before any call. Opened at full size:
all 6 entries (plus 5 individual carousel cards behind two of them) and 14 rejections where
the thumbnail could not settle the garment — the two Varley "Fall arrivals" outerwear shots,
Varley's Pant Guide, the Varley run edit, four more Varley DoubleSoft/new-arrivals carousels,
Centric's jogger and endurance-capsule carousels, the Nike creator carousel, two Peach & Lime
carousels, and the ICIW sweatpant set. No network calls, no downloads, no image generation —
everything came off local disk.
