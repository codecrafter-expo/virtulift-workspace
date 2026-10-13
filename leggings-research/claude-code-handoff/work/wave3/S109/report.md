# Wave 3 — slice S109 review report

Reviewer: **W3-S109** · reviewed 2026-10-13 · package root
`C:\Users\keita\OneDrive\Desktop\.claude\worktrees\leggings-research-30-brands-a2857e\leggings-research\claude-code-handoff`

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 30 |
| Rejected (non-leggings / no garment) | 264 |
| Opened at full size | 61 (all 30 entries + 31 rejections that turned on a hemline, a card sequence or a hidden product) |
| Sheets read tile by tile | 15 of 15 |

Media formats among the 30 entries: 21 single images and 9 carousels.
Every unit appears exactly once across `entries` and `rejections`; the code set matches `assignment.json` exactly.

Brands in the slice: 14. Brands with any eligible creative: **3** — CW-X Compression Gear (10),
Shapellx (18), Brooks via the retailer Absolute Run Augsburg (2).

## What this slice actually contained

It is not a leggings slice. Four advertisers account for 232 of the 294 units and three of them sell
something else entirely:

- **Vibro Sculpt — 89 units, 0 eligible.** A handheld body-sculpting massager. Every creative is the
  device against a bare midriff, with models in sports bras, briefs or white shorts. These carry heavy
  health and cosmetic-procedure claims — *"Skip the Surgery"*, *"Quoted $20K for lipo? Do this instead"*,
  *"TIGHTEN & ELIMINATE CELLULITE"*, *"reduces stretch marks"*, *"post-op safe"*, an *"FDA cleared"* badge,
  before/after body comparisons and *"Join 6M+ women"* / *"JOIN 100,000+ WOMEN"* adoption counts. All of
  that is **that advertiser's own source claim**, never a verified fact and never a claim Celeste may
  reuse. They are rejections, so no `claim_warning` field exists for them — flagging it here instead.
- **Carter Wear — 56 units, 0 eligible.** Men's briefs, trunks, jockstraps and one eau de parfum.
- **Activegames — 20 units, 0 eligible.** Paddle boards, inflatable boats, electric outboard motors,
  bluetooth speakers and massage guns. A pure wrong-entity name match.
- **Shapellx — 85 units, 18 eligible.** Mostly bras, swimwear, one-piece body shapers and above-knee
  shaping shorts; the eligible minority is the shaping-capri and full-length shaping-legging line.

Smaller advertisers: Absolute Run Augsburg (a German run-specialty retailer posting Brooks and HOKA
creative), CW-X Compression Gear, Martini Sportswear (mountain apparel, all shorts), Melbourne Wear
(knitwear and coats), Georgia Elizabeth (medical scrubs), Marathon Pilates (a studio selling classes),
Gartec Lifts (platform lifts), Mybodyhairjourney (deodorant), Thehanniediaries (an influencer travel
post) and Top Tier Seamless Gutters LLC (a logo card).

## Best candidates per format

### 05 Product-focused hero — 9 entries

| Code | Brand | Days / live | One-line reason |
|---|---|---|---|
| **V24453** | Shapellx | 339d, LIVE | Best 05 in the slice: three models on a coral sweep in nude high-waist shaping capris, wordmark the only type, no offer or proof device. |
| **V7050** | CW-X | 33d, LIVE | Legs-only crop of 3/4 navy compression tights on a gravel path; one short line of type, support webbing fully legible. |
| **V7054** | CW-X | 20d, LIVE | Mid-stride crop of 3/4 navy compression tights on grass; the product spans the frame under one positioning line. |
| **V7051** | CW-X | 29d | Olive full-length compression leggings fill about 85% of a studio sweep; small "SPRING SALE" line only. |
| **V7056** | CW-X | 16d | Square crop of the same olive legging shoot — crop variant of V7051. |
| **V24430** | Shapellx | 467d, LIVE | Three-model line-up in black sheer shaping capris with two product insets; wordmark only. |
| **V24429** | Shapellx | 469d, LIVE | Three-panel product grid on white; the large panel is the legging-cut mesh capri. |
| **V24451** | Shapellx | 346d, LIVE | Four-panel composite of the same capri — two studio panels and two synthetic-looking styling panels. |
| **V24452** | Shapellx | 340d, LIVE | Creator two-up of the AirSlim full-length shaping legging, front and back, zero on-image type. |

### 19 Special offer — 19 entries

| Code | Brand | Days / live | One-line reason |
|---|---|---|---|
| **V24480** | Shapellx | 262d, LIVE | Cleanest 19 anywhere in the slice: "20%" set the full width of the frame behind the model, and the capri stays fully legible and is named on-image. |
| **V7062** | CW-X | 2d | "20% OFF / MEMORIAL DAY SALE / SITEWIDE" in oversized distorted display type over a close crop of black compression tights. |
| **V7063** | CW-X | 2d | Split-frame his/hers full-length compression tights under a centred "LABOR DAY SALE 20% OFF SITEWIDE". |
| **V7053**, **V7061** | CW-X | 24d LIVE / 2d | "60% OFF" pill plus "YOUR FAVORITES, FOR LESS." owning the right half; V7061 is the full-body vertical of the same idea. |
| **V7055**, **V7059** | CW-X | 16d / 3d LIVE | "UP TO 60% OFF" with a lime "NEW TO SALE" flag; V7059 pairs a tights runner with a shorts runner. |
| **V24481** (+ V24482, V24483, V24485) | Shapellx | 236–225d | 9-card carousel where every card carries a percentage block; cards 3 and 4 are black full-length shaping leggings, one with a corset waistband, one with side pockets. |
| **V24484** (+ V24486, V24499, V24500) | Shapellx | 230–146d | 7-card "Mid-Year Half-price Sale / Up to 80% OFF"; cards 5 to 7 are grey and black full-length leggings. |
| **V24445**, **V24446** | Shapellx | 390d / 381d LIVE | 10-card "UP TO 60% OFF SITEWIDE" with a tiered spend-and-save table; card 4 is a sage-green high-waist pocket legging. |
| **V24456**, **V24460** | Shapellx | 332d / 318d LIVE | "BUY 2 GET 1 FREE SITEWIDE" Black Friday panels; eligible on the right-hand full-length shaping tight only. |

### 08 Lifestyle — 2 entries

| Code | Brand | Days / live | One-line reason |
|---|---|---|---|
| **V0196** | Brooks (via Absolute Run Augsburg) | 328d | Four runners under a bridge at night, light trails and reflective trim; full-length running tights are the dominant garment. |
| **V0194** | Brooks (via Absolute Run Augsburg) | 328d | Same campaign, weaker — only one of three runners is in full-length tights (see judgement calls). |

### Formats found with zero examples in this slice

**Not found in reviewed sample:** 01 Features/benefits · 02 Benefits (Notes) · 03 Ingredients ·
04 VIP list · 06 Simple product carousel *(as a primary — only ever a secondary tag here)* ·
07 Product drop *(as a primary — tag only)* · 09 PR/review · 10 Review/testimonial ·
11 Samples/trial/welcome kit · 12 Google screenshot · **13 Social proof** · 14 Combination ·
15 #1 best seller · 16 Product comparison · 17 Press/magazine · 18 Bundles · 20 Gift ·
21 Founder story · 23 Problem/solution · 24 Value-based education · 25 Before & after ·
26 Product demo · 27 Still interested/reminder.

Worth stating plainly: **this slice produced no format 13 and no format 01 at all on eligible
garments.** The only aggregate-proof devices and the only benefit-callout diagrams in the whole 294
belong to Vibro Sculpt (a massager) and Shapellx bras — both rejected on the garment. That is exactly
the trap the brief warns about, and I did not let a textbook device pull a non-leggings product through.

## Brand-verification catches

- **Absolute Run Augsburg is not a brand.** It is a German run-specialty retailer. V0192 and V0198 are
  HOKA creative; V0193 to V0197 are Brooks creative. The two entries I kept (V0194, V0196) are recorded as
  **Brooks (Run Visible collection)** with the retailer noted, per the rule that reseller and regional
  pages count under the promoted brand after per-ad verification. These two units also carry an **empty
  `cta` and an empty `link_url`** in `assignment.json` — organic-style posts, not standard link ads.
- **Shapellx product URLs contradicted several images and confirmed others.** V24460's destination is
  `airslim-seamless-mesh-shaping-shorts`, yet two of its three on-image panels are full-leg garments;
  V24452's destination names *"AirSlim High-Waisted Full-Length Shaping Leggings"*, which matches what
  the pixels show. I classified from the pixels in both cases and used the URL only as brand evidence.
- **Shapellx copy names products that are not visible.** V24429, V24430, V24451, V24453 and V24480 all
  share the *"BOOT-YEAH MeshSmooth Butt-Lifting Capri & Above-Knee Shorts"* text, but the shorts are
  absent from some of those images and the capri absent from others. Eligibility was decided per image.
- **"Thehanniediaries" and "Top Tier Seamless Gutters LLC"** are wrong-entity matches — an influencer
  beach post and a gutter company's logo card.
- **Carousel copy kept separate.** For the nine carousel entries, `headline` and `primary` are copied
  byte-for-byte from the parent ad record (several are the empty string `""`, preserved as-is, and
  V24445/V24446 have `primary: null`). Card-level copy is quoted only inside `visible_text_ocr` with the
  card number stated, never merged into the parent fields.

## Duplicate groups inside my entries

The 30 entries contain fewer than 30 distinct creatives. Flagged so the coordinator does not count them
as independent references:

- **A:** V24481 = V24482 = V24483 = V24485 — identical 9-card "We won't do this again" strip.
- **B:** V24484 = V24486 = V24499 = V24500 — identical 7-card "Mid-Year Half-price Sale / Up to 80% OFF" strip.
- **C:** V24445 = V24446 — identical 10-card "UP TO 60% OFF SITEWIDE" strip.
- **D:** V7051 / V7056 — same olive-legging shoot, vertical and square crops.
- **E:** V7053 / V7061 — same "60% OFF / YOUR FAVORITES, FOR LESS." campaign, crop and full-body variants.
- **F:** V24429 / V24430 / V24451 / V24453 / V24480 — all the same BOOT-YEAH capri product in five
  different compositions (distinct creatives, one product).

Deduplicated, that is roughly **14 distinct creatives across 3 brands**, not 30.

## Judgement calls I want reviewed, and would accept being overruled on

1. **V0194 (Brooks Run Visible) — the weakest keep.** The foreground hero wears running shorts; only the
   right-hand runner is in full-length tights. I kept it because the tights are foreground, unobstructed
   and hip-to-ankle, and because the advertised item is an apparel collection rather than a shoe. If the
   verifier wants the hero garment to decide, reject it. V0196 should survive either way.
2. **Shapellx sheer shapewear — where I drew the line.** I applied one rule consistently:
   - *Eligible* — a **separate** high-waist bottom, legging-cut, reaching calf or ankle (the BOOT-YEAH
     MeshSmooth capri and the AirSlim full-length shaping legging). The brief lists "shaping tights" as
     eligible and these are exactly that.
   - *Rejected* — one-piece bodysuits even when they have full-length legs (V24457's "4-in-1 Full
     Coverage Bodysuit" and the one-piece shapers in V24454, V24455, V24459), above-knee shaping
     **shorts** (a large block: V24441, V24442, V24447, V24477, V24489, V24494, V24501, V24506 to
     V24510, V24513), bras, swimwear, jumpsuits and plain sheer pantyhose.
   If the verifier treats the sheer mesh capri as hosiery rather than a shaping tight, nine Shapellx
   entries fall (V24429, V24430, V24451, V24453, V24456, V24460, V24480 plus the two carousels that lean
   on it) and the slice drops to roughly 21 entries.
3. **V7051 / V7056 — 05 with a 19 tag, not 19.** "SPRING SALE" is reasonably large but carries no
   percentage and the garment owns the frame. I would accept these being flipped to 19.
4. **CW-X 3/4 tights (V7050, V7054) treated as eligible.** The hem sits on the mid-calf, clearly below
   the knee, so these are cropped compression tights, not shorts. I rejected V7052 from the same campaign
   precisely because its hem stops above the knee — the two calls are deliberately split on the hemline.
5. **Marathon Pilates (V16151) rejected despite clear leggings on the model.** The advertised product is
   a Pilates-and-sauna class. I followed the precedent already set in this wave for shoe ads where the
   runner wears tights (S002's Offtrail Ultra calls): the advertised product decides. The same logic
   rejected V0192 (HOKA event) and V0197 (Adrenaline GTS 24) even though tights are visible in both.
6. **CW-X "clouds" banners (V7057, V7058, V7060, V7064, V7065) rejected for having no garment at all.**
   They are strong 19 constructions and the advertiser sells leggings, but the pixels contain only type
   and sky. Opened two of them at full size to be sure.

## Evidence language

Everything above is a **longevity-based candidate**. `days` and `live` are the provider's recorded run
duration and status only — they are not spend, ROAS, purchases, CPA or proof of uninterrupted delivery.
The dates in this slice are worth noting: the CW-X entries have short recorded runs (1 to 33 days) with
2026 start dates, while the Shapellx carousels show long recorded durations against 2023 start dates.
Any review count, rating, customer total, "6M+ women", star score, FDA badge or before/after outcome
appearing inside a competitor creative is **that advertiser's own source claim**, not a verified fact
and not a claim Celeste may make.

## Method note

No API calls, no network requests, no downloads and no image generation were performed. All judgements
came from the local contact sheets, the local full-size media files, the local carousel strips and the
individual local carousel card images.
