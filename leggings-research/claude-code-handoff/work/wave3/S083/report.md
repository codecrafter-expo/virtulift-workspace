# Wave 3 - reviewer S083 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Output: `work/wave3/S083/classifications.json`.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 20 |
| Rejected | 274 |
| Opened at full size | 65 units (all 20 entries + 45 rejections) |

Distinct verified brands among the entries: **3** - Commando (17), WISKII Active (2),
Zasuwa Sportswear (1).

Primary-format spread of the 20 entries:

| Format | n | Units |
|---|---|---|
| 05 Product-focused hero | 5 | V5778, V5780, V5789, V5793, V5796 |
| 06 Simple product carousel | 4 | V5797, V5832, V5804, V5834 |
| 08 Lifestyle | 3 | V8399, V22092, V22093 |
| 10 Review / testimonial | 4 | V5847, V5849, V5851, V5852 |
| 19 Special offer | 1 | V5844 |
| 20 Gift | 3 | V5835, V5855, V5856 |

This slice is mostly wrong-entity name matches. 95 of the 294 units are Athletic Brewing
Company (non-alcoholic beer), 55 are SpiritDog Training (an online dog-training course),
20 are New Limits (B2B lead generation for auto repair shops) and 15 are Sculptique
Reviews (a supplement). Every one of those was looked at before rejection; none contains
apparel. The only real apparel advertiser with volume is **Commando**, 81 units, of which
17 show leggings.

## Best candidate per format

- **05 - V5789, Commando "Faux Leather Legging" (29 recorded days, not live).** Seamless
  grey studio sweep, model seated on the floor, a full-length nude faux-leather legging
  running the diagonal of the frame, white tank, white trainers. **Zero text on the image** -
  no logo, no price, no badge. Nothing competes with the garment. This is the cleanest 05
  construction anywhere in my slice and the one I would put forward.
- **05 runner-up - V5793 / V5796, Commando "The Capri Icon" (26 / 23 days).** Same idea with
  a product-name lockup instead of silence; square and vertical cuts of one shot.
- **06 - V5797 / V5832, Commando "The Cotton Edit", 5 cards.** Five plain studio product
  photographs, one named basic per card; card 2/5 is the "Cotton Legging". Straight product
  photography across styles, which is what 06 is for.
- **08 - V8399, Zasuwa Sportswear, 7 cards (141 recorded days, not live).** One woman at a
  padel club in a black full-length legging with a laddered strap cut-out at the lower back;
  path, court and fencing carry the ad. Hand-held, no text except a small `@Zasuwasportwear`
  watermark on card 1/7.
- **10 - V5847 / V5849 / V5851 / V5852, Commando "the pants edit", 5 cards.** One named
  style, one individual customer quote and a five-star row per card; **three of the four
  product cards are leggings** (stirrup, flared, capri). The strongest leggings creative in
  the slice on substance.
- **19 - V5844, Commando "30% Off The Holiday Edit" (1 day).** A single giant script "30%
  OFF" over a model in gold metallic full-length leggings.
- **20 - V5835 / V5855 / V5856, Commando "Founder & CEO Kerry O'Brien's Gift Guide", 5
  cards.** Gift framing plus a founder quote per card; card 3/5 is black sequin leggings.

## Formats found zero of

`not found in reviewed sample`: **01, 02, 03, 04, 07, 09, 11, 12, 13, 14, 15, 16, 17, 18**.

Three of those deserve a note, because the format was present but the garment was not:

- **01** - V5811 (Butter Tank Bodysuit with numbered 01-04 feature callouts) and V5824 cards
  3/4 and 4/4 (numbered fabric callouts) are textbook features/benefits builds. Bodysuit and
  footed pantyhose respectively.
- **09 / 17** - V5803 carries a *Men's Journal* pull-quote over a men's boxer brief; V5833
  carries a *Forbes* pull-quote over a founder portrait with no bottoms in frame; V5824 card
  1/4 carries a *New York Times Wirecutter* "OUR PICK 2025" badge over footed opaque tights.
- **13 / 15** - V5840 "BESTSELLER for a reason" sits over a bra. V5788 and V5794 pair
  `"Problem SOLVED."` with a five-star row over a bra. V5813 does the same over knickers.
  V5801 / V5815 run five per-card quotes with star rows over bodysuits. Every one of these is
  the exact trap the brief warns about, and every one is in `rejections`.

## Brand-verification catches

Three units are filed under a creator's name, not the advertiser's:

| Code(s) | Listed as | Verified brand | Evidence |
|---|---|---|---|
| V8399 | Emilia Gutierrez Fernandez | **Zasuwa Sportswear** | destination `zasuwasportswear.com/collections/zasuwa-leggings/products/...` + `@Zasuwasportwear` watermark on card 1/7 |
| V22092, V22093 | Ramroum | **WISKII Active** | destination `wiskiiactive.com/collections/color-block`; card link description "Color Block Collection"; card headline `@ramroum.x` is the creator handle |

Four more creator pages resolve to brands but were still rejected on the garment:

- **Freya Parkhouse** (V10992-V10997) -> `alphaleteathletics.com`. Alphalete is a real
  leggings brand, but all six of these units are Pump **bike shorts**, sweatpants, joggers
  and a dress. V10993 is a clean six-colourway carousel - over shorts.
- **Malik Washington** (V15901) -> `vuoriclothing.com/collections/mens`; men's sweatsuit.
- **Steph Claire Smith** (V26301-V26308) -> `wearnala.com/products/mesh-comfort-wirefree-bralette`;
  a bralette worn with loose denim jeans.
- **StyledbyMaris** (V26725) -> `instagram.com/bamboo.basics`; cami and briefs.

## Copy-vs-pixel catches

- **V5793 / V5796.** The primary text says *"Our bestselling Neoprene Capri Legging"*. No
  bestseller badge, ranking or sales claim appears anywhere on the pixels. Classified **05,
  not 15**.
- **V5828.** Headline and thumbnail both read as a legging; the full-size frame is a
  cuffed **jogger**, loose through the leg with a gathered ankle. Rejected.
- **V5824.** "Ultimate Opaque Tights" with a Wirecutter badge and 01-04 callouts - the
  thumbnail suggested leggings. At full size the garment is **footed** and worn into the
  shoe: pantyhose, explicitly not eligible.
- **V5804 card 2/4** reads "BETTER THAN BASIC" over a wide-leg trouser, while the same ad's
  card 3/4 is a genuine legging. Judging the strip card by card was what separated them.

## Judgement calls I am flagging for overrule

1. **Faux-leather cropped flare pants rejected (V5790, V5791, V5822, V5837, V5842, V5845).**
   The brief lists "flared/cropped-flare yoga pants" as eligible. These Commando pieces are
   pull-on and skin-tight through hip and thigh, but the hem flares well past the calf and
   drapes over knee-high boots - a trouser silhouette, not a leggings-cut one. I rejected all
   six for consistency. If the verification pass reads "cropped-flare" more generously, six
   units move from `rejections` to `entries` as 05 (V5790/V5791) and 19
   (V5822/V5837/V5842/V5845). Note that "the pants edit" card 3/5 is a **Neoprene Flared
   Legging**, which I *did* accept - it is tight to the ankle with only a slight kick, which
   is why the two calls differ.
2. **Mixed-product carousels kept at low confidence (V5804, V5834, V5835, V5855, V5856).**
   In each, leggings are one of four or five products, with their own card. I kept them under
   "keep everything" rather than claim there are no leggings, but marked them
   `confidence: "low"` and named the card index in `why`. If the rule is "leggings must be the
   subject of the ad", these five drop and format 20 goes to `not found in reviewed sample`.
   V5797/V5832 (Cotton Edit) is the same shape but stronger - card 2/5 is named "Cotton
   Legging" - so I set those to `medium`.
3. **Capri leggings treated as eligible (V5778, V5780, V5793, V5796).** Hem is mid-calf, well
   below the knee, and the destination URL is `/products/neoprene-capri-legging`. I read a
   capri legging as a cropped legging, not a bike short. If the rule is ankle-length only,
   four 05 entries drop and 05 falls to one unit (V5789).

## Evidence language

`days` and `live` in `classifications.json` are the provider's recorded run duration and
status only. Every entry is labelled **longevity-based candidate**; none of these figures is
spend, ROAS, purchases, CPA or profit, and an inactive ad is a historical reference, not a
currently winning one. Nine of the 20 entries have a recorded duration of 0-1 days, so
longevity is weak across this slice; the only entries with meaningful recorded duration are
V8399 (141d), V5778 (74d), V22092/V22093 (56d, live) and V5780 (53d).

Any customer quote, five-star row or founder statement inside these creatives is **that
advertiser's own source claim** - not a verified fact, and never a claim Celeste may repeat.
`claim_warning` is set on the Commando "pants edit" and "gift guide" entries for exactly that
reason.

No health, medical or drug-comparison claim appears in any **entry**. One does appear in a
rejected unit and is worth recording: **V24062 (Sculptique Reviews)** carries the on-image
line "I QUIT REZDIFFRA AND GOT SCULPTIQUE INSTEAD" with claims about dissolving fibrin,
bile flow and liver inflammation - a direct prescription-drug comparison by a supplement
advertiser. The whole Sculptique group (V24052-V24066) is before/after and medical-claim
material. None of it is apparel and none of it is referenced anywhere in the entries.

## Method notes

- All 15 contact sheets were read tile by tile.
- 65 units were opened at full size: every unit I classified, every carousel I had to judge
  card by card, and every thumbnail where the hemline, a badge or a star row was the deciding
  detail.
- Carousel duplicates were confirmed by comparing the per-card local image filenames. Where a
  card set is byte-identical to one I opened, the rejection reason says so rather than
  implying a separate look. Duplicate groups found: Founder's Collection (11 units), Pants
  Edit (4), Gift Guide (3), Cotton Edit (2), black-pants (2), Commando bra grid (3), Commando
  underwear grid (3), NALA bralette (8), scrubs (4), Alphalete Pump (2), Alphalete new
  arrivals (2), WISKII (2), Chloe fleece (2).
- `headline` and `primary` are copied byte-for-byte from `assignment.json`; carousel parents
  carry no parent-level primary text, so those entries have `"primary": null` and the card
  copy is quoted in `visible_text_ocr` with its card index.
- No network calls, no downloads, no image generation. Only the two required files were
  written.
