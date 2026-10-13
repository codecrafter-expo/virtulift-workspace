# Wave 3 - reviewer S067 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Every judgement was made from the pixels: 15 contact sheets tile by tile, then full-size media
for anything that could plausibly be leggings and for every unique carousel strip. No network,
no API calls, no downloads, no image generation.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 2 |
| Rejected (non-leggings) | 292 |
| Units opened at full size | 72 |

Every unit appears exactly once across `entries` + `rejections` (asserted by the builder).

## What this slice actually contains

The 14 advertisers in S067 are almost entirely wrong-entity matches or non-apparel sellers:

| Brand | Units | What the pixels show |
|---|---:|---|
| White Fox Boutique | 104 | Going-out dresses, gowns, denim, mini skirts, hoodie/sweatpant lounge sets, bike shorts, swimwear, Jeep and Birkin giveaways |
| Nest & Co | 75 | Collagen Night Wrapping Mask - skincare only |
| FitMe: Lazy Workouts | 49 | Chair-yoga **program** (printable guides, quiz funnels, refund challenges) |
| Flex-Bones | 25 | RHEDOL joint spray, Healix nail-fungus spray, Renoir anti-grey shampoo |
| Zasuwa_us | 13 | Bikinis and one-piece swimwear |
| Peachesforpups | 8 | Dog dental wipes, waterless pet shampoo |
| Eclete Training | 6 | Amazon PPC agency service |
| Alexa Ramirez | 4 | Berlook swimwear carousels |
| Contour Spa Cool Springs | 3 | Cryo body-sculpting salon offers |
| Anastasia Rine | 2 | Berlook swimwear carousels |
| Muscle Nation Food | 2 | Protein water / creatine |
| Dex and Maya | 1 | PeachSkinSheets bed sheets (husky on a bed) |
| LIFT ONYX | 1 | Tripod water bottle, founder-story carousel |
| Shomari Francis | 1 | Vuori Kore - men's training tee and gym shorts |

Only White Fox Boutique produced leggings at all, and only in 2 creatives out of its 104.

## Best candidate per format

- **05 Product-focused hero - V30742, White Fox Boutique.** Flat pink studio backdrop, garments
  fill the frame, the only type is the collection title; the right-hand model wears a plaid
  capri legging. Medium confidence - see judgement calls.
- **08 Lifestyle - V30702, White Fox Boutique.** Street shot on a city pavement; black capri
  leggings under an oversized plaid jacket, two short text elements only. Medium confidence -
  see judgement calls.

**Not found in reviewed sample** (for leggings): 01 Features/benefits, 02 Benefits (Notes),
03 Ingredients, 04 VIP list, 06 Simple product carousel, 07 Product drop, 09 PR/review,
10 Review/testimonial, 11 Samples/trial, 12 Google screenshot, 13 Social proof, 14 Combination,
15 #1 best seller, 16 Product comparison, 17 Press/magazine, 18 Bundles, 19 Special offer,
20 Gift, and all of 21-28.

Several of those formats ARE present in this slice - over the wrong garment or the wrong
product entirely - and were rejected on eligibility, not on format.

## Textbook formats rejected on the garment

Exactly the trap the brief warns about. None of these may enter the leggings library:

- **13 Social proof:** Nest & Co V17790 carries `trusted by 100,000+ women` under a star row;
  V17792 is a four-tile five-star review lockup; V17793 adds a
  `Trustpilot  Rated 4.7 out of 5` bar. All over a face-mask tube.
- **17 Press / magazine:** Nest & Co V17723, V17763, V17772 and V17789 run an
  `AS SEEN ON: marie claire / GQ / Daily Mail / Esquire` masthead row. Skincare.
- **15 #1 best seller:** Nest & Co V17770 and V17774 carry a `#1 BEST SELLER` flag;
  Peachesforpups V20261 and V20263 carry `BEST SELLER` plus `#1 PET DENTAL WIPES` /
  `#1 PET WATERLESS SHAMPOO`.
- **25 Before & after:** Nest & Co V17745, V17764, V17778; Peachesforpups V20258, V20259.
- **16 Comparison:** Peachesforpups V20260 is a clean aligned `WIPES VS BRUSH` table.
- **18 Bundles / 19 Special offer:** dozens of Nest & Co `BUY 1 GET 1 FREE` creatives and
  Flex-Bones multi-unit `3 for 129` / `4 for 149` spray offers.
- **10 Review/testimonial:** Nest & Co V17794 is a Facebook comment card from "Karen M.";
  FitMe V10218 is the same device from "Ella Richardson".
- **21 Founder story:** LIFT ONYX V14877 is a 10-card founder narrative - for a water bottle.

Any review count, rating, customer total or masthead inside these is **that advertiser's own
source claim**, never a verified fact and never a claim Celeste may make.

## Health / medical claim warnings observed (all in rejected units)

Recorded here rather than in `claim_warning` because every unit carrying them was rejected:

- **Contour Spa Cool Springs** V6283-V6285: `CRYO PERMANENT FAT REDUCTION`,
  `Freeze and destroy stubborn fat cells`, `Permanent Fat Cell Death`,
  `MORE AFFORDABLE THAN SURGERY`.
- **FitMe: Lazy Workouts** e.g. V10198, V10199, V10202, V10204:
  `Lose up to 25 lbs of belly fat with just 7 minutes a day`; V10206-V10211:
  `LOSE UP TO 40 LBS OF BELLY FAT`; V10196: `Say goodbye to cortisol belly`.
- **Flex-Bones** V10604-V10628: Arabic joint/rheumatism and hair-loss cure claims,
  "first product in the world" phrasing, and a white-coat doctor figure (V10622).
- **Nest & Co** V17771 and V17775: `The Smart Alternative To Injectables`;
  V17727: `Clinically tested and proven to...`; V17746 claims years of rosacea disappear
  after one day of use.

## Brand-verification catches

- **Shomari Francis** is a creator page; the destination is
  `vuoriclothing.com/collections/kore-collection` and the cards are a Vuori gym set. The real
  advertiser is **Vuori**. Still rejected - men's tee and loose gym shorts.
- **Alexa Ramirez** and **Anastasia Rine** are creator pages fronting **Berlook** swimwear
  (`berlook.com/collections/swimwear`).
- **Dex and Maya** is a pet page fronting **PeachSkinSheets** (`peachskinsheets.com`).
- **Flex-Bones** runs at least three unrelated products from one page (RHEDOL joint spray,
  Healix nail-fungus spray, Renoir anti-grey shampoo) across Morocco-targeted creatives.
- **FitMe: Lazy Workouts** runs `fitme.expert`, `quiz.fitme.health` and
  `programs.fitme.expert` - one chair-yoga funnel under three hosts.
- **White Fox Boutique** appears under `.com`, `.com.au`, `.co.uk`, `www.` variants plus
  `instagram.com/whitefoxboutique` and `fb.com/canvas_doc/...`. One brand, counted once.
- **Muscle Nation Food** links to `musclenation.org` supplements, not apparel.

## Carousels

68 of the 294 units are carousels. They collapse to **32 unique card-sets** - many distinct ad
IDs share byte-identical card media. I opened all 32 strips at full size and read every card in
order; card counts and contents are recorded in each rejection reason. None of the 32 sequences
contained leggings, so **no 06 is claimed**.

Worth flagging for the coordinator: White Fox's carousels are mostly creator-UGC sequences of
one outfit from several angles, or flat-lay accessory boards - not product-variant sequences.
A 06 call from the thumbnail alone would have been wrong in several of them. V30703/V30706/
V30707 in particular looked like fitted leggings at thumbnail size; card 4 at full size is a
wide-leg knit trouser that puddles at the ankle.

## Judgement calls I would like overruled if the verifier disagrees

1. **Both entries are capri / cropped leggings, not full-length.** V30702's hem sits just below
   the kneecap; V30742's sits mid-calf. Neither is the mid-thigh bike short the brief excludes,
   but neither is full-length either. If the verifier reads the eligibility list as
   full-length-only, both become rejections and this slice yields zero leggings.
2. **Neither ad names the legging as the product.** V30702's click destination is the
   "Stay For Life" funnel-neck jacket; V30742 links to a whole collection and the left half of
   its frame is wide-leg sweatpants. I kept both because the brief's test is the garment on the
   pixels rather than the destination SKU - but a reviewer applying "is the legging the
   advertised product?" would reject both.
3. **White Fox bike shorts were rejected consistently:** V30712, V30738, V30744, V30750, plus
   bike-short cards inside V30661. If branded bike shorts are later ruled in scope, that is
   where they are.
4. **FitMe chair-yoga creatives were rejected even where a model wears leggings** (e.g. V10177,
   V10181, V10209). The product sold is a printable program; no garment is purchasable.
5. **V30672** is a hoodie back view cropped at the hip - no bottoms are visible at all, so it is
   rejected as "no leggings shown" rather than as a positively identified other garment.

## Evidence language

`days` / `live` / `started` are the provider's recorded run duration and status only - never
spend, ROAS, purchases, CPA or profit. Both entries are labelled **longevity-based candidate**.
V30702 has 72 recorded days and is still flagged live. V30742 has 24 recorded days and is not
live, so it is a short-run reference and should not be presented as a longevity signal.
