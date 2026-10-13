# Wave 3 — slice S095 reviewer report

Agent: **W3-S095** · reviewed 2026-10-13 · 15 contact sheets, 20 tiles each.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | **1** |
| Rejected | 293 |
| Opened at full size | 12 (1 entry + 11 rejections) |
| Carousels in slice | 57 (plus 3 multi-image units) |
| Advertisers in slice | 14 |

Every unit appears exactly once across `entries` and `rejections`; the builder asserts the code set
matches `assignment.json` exactly.

## What this slice actually contains

Three advertisers account for 235 of the 294 units (80%) and none of them sells leggings:

| Advertiser | Units | What the pixels show |
|---|---|---|
| Anytime Fitness | 91 | Gym-chain club-membership offers, club interiors, staff/member photos |
| At-Home Workout & Diets by Youth | 83 | “Youth” wall-Pilates / weight-loss app subscription |
| Sculpted | 61 | Men’s gym apparel: Pump Cover hoodies, tees, shorts, cargos |
| Wolverson Fitness | 18 | UK commercial gym equipment |
| Gymnastic | 12 | Polish children’s gymnastics school |
| Warmy & Tummy | 10 | Down comforters and cooling blankets (bedding) |
| Jackie London Shapewear | 5 | Bras, waist trainers, shaping panty, body shapers |
| I-Love-Leggings | 4 | A “Game Over” bodysuit (x3) and a fitness tanga (x1) |
| Emma Cantyy | 2 | Bikini beach carousels |
| Horizon Athletic | 3 | 1 legging creative, 2 bike-short creatives |
| Silver_sistah1970 | 2 | A balconette bra and a cami dress |
| Fit'n'Tasty / Mindful Mayan / The Lift Box | 1 each | Soup; an Athleta trouser carousel; a supplement box |

The two large fitness advertisers are the trap in this slice: leggings are on screen in dozens of
their creatives, but in every one of them the advertised product is **gym access** or a **programme
subscription**, and the leggings are the model’s wardrobe. That matches how the same situation was
handled elsewhere in wave 3 (F45, Smart Fit, Crunch Fitness, BootyByJacks, Pilates studios), so I
rejected them on the same ground rather than inventing a different rule for this slice.

## The one eligible entry

**V12901 — Horizon Athletic — format 08 Lifestyle — confidence medium — longevity-based candidate
(307 recorded days, status not live, started 2024-11-04).**

A single model in full-length mint/sage leggings and a matching crop top, rear three-quarter view on
a real indoor tennis court — blue surface, painted service lines, the net across the frame, a racquet
in her hand. Wide high-rise seamed waistband with a small tonal centre-back emblem, no fly, no belt
loops, opaque continuous knit down to a cropped ankle hem above black trainers. Opened at full size
and the waistband magnified 3x to confirm both the hemline and the brand mark. **No on-image text at
all** — no badge, star row, price, review count or offer.

Why 08 and not 05: the backdrop is a recognisable real venue, not a clean or styled studio, and the
shot is built on the colour relationship between the leggings and the court. I accept that the
garment dominates the lower two-thirds of the composition, so this is the judgement call in my slice
I would most readily see overruled toward **05 Product-focused hero**. Flagged for the verify pass.

## Formats with zero examples

Not found in reviewed sample, in this slice: **01, 02, 03, 04, 05, 06, 07, 09, 10, 11, 12, 13, 14,
15, 16, 17, 18, 19, 20**, and all eight closing-funnel approaches **21–28**.

A note on the near misses, because several of these formats are *visually* well represented here —
just never over leggings:

- **13 Social proof** — Jackie London’s V13444 is a textbook lockup (a “6,000+ WOMEN LOVE IT” ribbon
  plus a five-star row) and V13445 carries “★★★★★ +300 REVIEWS”. Both sit over a **bra** and a
  **shaping panty**. The Lift Box’s copy claims “over 15,000 subscribers” but nothing of the kind is
  on its pixels. Not eligible, and not countable as format-13 references.
- **16 Product comparison** — Jackie London V13443 is a clean aligned “Jackie London Vs. Other
  Brands” two-panel, over waist trainers.
- **19 Special offer / 28 Urgency** — Anytime Fitness produces dozens of these ($0 joining fee, one
  day only, $4 for 4 weeks, “SOMETHING BIG IS COMING”), all selling gym membership.
- **18 Bundles** — Sculpted V23885 / V23916, “3/5 PUMP COVER TEE BUNDLE 5-Pack $120”, over men’s tees.
- **10 Review / testimonial** — the Youth app runs X/Twitter-style testimonial cards (V2208, V2209,
  V2211, V2212, V2214, V2264–V2267). Programme subscription, not apparel.
- **06 Simple product carousel** — the I-Love-Leggings and Silver_sistah1970 carousels are textbook 06
  construction (one product, multiple angles, mannequin shots), over a bodysuit, a thong, a bra and a
  dress.

Recording these as “not found” rather than stretching the garment rule is the point of the brief’s
rule two, and this slice is where that rule does almost all the work.

## Brand-verification catches

1. **V16385 — listed “Mindful Mayan”, actually Athleta.** Every card headline reads
   `Shop Women's New Arrivals | Athleta` and the inset product tiles name Dream Drape Mid Rise Pant,
   Featherweight Satin Jacket/Pant, Seasoft Wide Crop Pant and Perfect Rib Boatneck Tee. Opened the
   6-card strip at full size: the garments on the 5 rendered cards (card 2 is a video with no stored
   still) are wide-leg and wide-crop **woven trousers** and a tee. Rejected on the garment, not on the
   brand — but the misattribution is worth the coordinator’s note, since Athleta also appears in the
   brief’s list of advertisers whose review-count copy is absent from their pixels.
2. **V13081 / V13082 / V13084 — “I-Love-Leggings” sells a bodysuit here.** The advertiser name is a
   direct invitation to classify from the brand. All three units carry the **same four card images**
   (byte-identical `local_image` hashes; only the CTA and card headline differ), and the product is
   the “Game Over” wet-look high-cut bodysuit. V13084’s own card headline even reads
   `Game Over Bodysuit Leather | iLoveLeggings`.
3. **V13083 — the same advertiser’s “Retro Fitness Tanga”.** Leggings *are* on the pixels, as plain
   white tights on three mannequin hips, but they are an unbranded styling base; the product is the
   black / grey / nude thong layered over them, and the copy confirms it is sold to restyle leggings
   the buyer already owns. Rejected.
4. **Horizon Athletic is split.** Two of its three units (V12902, V12903) are the same studio shot of
   mid-thigh **bike shorts**, one of them carrying a Black Friday buy-2-get-1 line in the copy only.
   Only V12901 is a legging. A brand-level call would have passed or failed all three wrongly.

## Judgement calls I want checked

1. **V12901 — 08 vs 05.** Described above. If the verify pass prefers 05, the entry still stands on
   the garment and the evidence; only `primary_format`, `format_name` and `why` would change.
2. **Gym-membership and programme advertisers (174 units) rejected wholesale.** Anytime Fitness and
   the Youth Pilates app between them show leggings on models in a large minority of their creatives.
   I rejected on “the advertised product is not a garment”. If the coordinator’s rule is instead “any
   creative in which leggings are clearly visible”, these two advertisers reopen a large number of
   units — but almost none of them would then be classifiable as a leggings *format*, because the
   offer, the membership price or the programme calendar is always the dominant device.
3. **V13083 — the tanga.** This is the only unit in the slice where an eligible garment is on the
   pixels but is not the product. I rejected it. If the project wants the garment test applied to
   “any leggings visible”, this one flips; I do not think it should.

## Evidence language

`days` and `live` in every record are the provider’s recorded run duration and status only. Nothing
here is spend, ROAS, purchases, CPA or profit, and the one entry is labelled **longevity-based
candidate**. No review count, rating, subscriber total or endorsement seen in any creative in this
slice is a verified fact — each is that advertiser’s own source claim, and none of them may be
restated as a Celeste claim. No `claim_warning` was needed on the single entry (it carries no text at
all); the weight-loss, belly-fat and menopause claims in the Youth advertiser’s creatives are noted
here rather than in a field because all 83 of those units are rejections.

## Method notes

- All 15 contact sheets read tile by tile before any call was made.
- Opened at full size: V12901 (plus a 3x waistband crop), V12902, V8445, V8446, V16385, V13081,
  V13082, V13084, V13083, V25531, V27580, V23866. These are every unit where the garment class or
  the brand attribution actually turned on detail a thumbnail hides.
- Carousels were read card by card from the derived strip, and the per-card copy in
  `assignment.json` was checked against the pixels. Card counts are stated in each rejection reason
  where they matter.
- `headline` and `primary` on the entry are copied byte-for-byte from `assignment.json`; `headline`
  is `null` there and is `null` here.
- No API calls, no network, no downloads, no image generation. Only
  `work/wave3/S095/classifications.json` and this file were written.
