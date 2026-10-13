# Wave 3 - reviewer S081 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Slice: `work/wave3/S081/assignment.json`, 15 contact sheets, 294 visual units.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 23 |
| Rejected | 271 |
| Opened at full size | 49 units (23 entries + 26 rejections that turned on a hemline, a card I could not resolve in the thumbnail, or a format that would have been scarce if it had held) |

Every unit appears exactly once across `entries` and `rejections` (verified programmatically: 294 unique codes).
`headline` and `primary` were copied byte-for-byte from `assignment.json` and re-checked against it after writing.

## What this slice actually contained

The 14 advertisers break down as: one global sportswear brand (adidas, 80 units), one mass apparel
retailer (Old Navy, 55), and twelve advertisers that sell no leggings at all - a rucking-backpack
company (Wild Gym, 96 units, a third of the slice), a sneaker boutique (Laced Run, 20), a waist-trainer
brand (Redu Sculpt / Copper Slim, 15), a bespoke men's tailor (Seamless Bespoke, 8), a slimming-supplement
brand (Fitbodycurve, 6), an aesthetics clinic (Contour ink, 4), two fitness studios (Flagship Training,
Pure Barre Boston), a padel production company, a lingerie account, a swimwear creator and an AG1 affiliate.

Only adidas and Old Navy produced entries. **23 eligible units, 2 distinct brands** - this slice does
not contribute brand breadth.

## Format coverage found

| Format | Units | Note |
|---|---|---|
| 05 Product-focused hero | 1 | V18789 only, and its eligibility is the weakest call in the file |
| 06 Simple product carousel | 6 | 2 distinct creatives at adidas + 1 creative x 4 ad ids at Old Navy |
| 07 Product drop | 1 | V0687, a store-opening announcement - a stretch, see below |
| 08 Lifestyle | 1 | V0625 |
| 09 PR / review | 5 | 1 creative x 5 ad ids - the best find in the slice |
| 10 Review / testimonial | 2 | 1 creative x 2 ad ids |
| 18 Bundles | 1 | V18779 |
| 19 Special offer | 6 | 2 creatives x 3 ad ids each |

**Not found in reviewed sample:** 01 Features/benefits, 02 Benefits (Notes), 03 Ingredients,
04 VIP list, 11 Samples/trial/welcome kit, 12 Google screenshot, 13 Social proof *as a primary*,
14 Combination, 15 #1 best seller, 16 Product comparison, 17 Press/magazine *as a primary*,
20 Gift, and closing-funnel 21-28 as primaries.

Near-misses worth recording so nobody re-reviews them hoping for a hit:

- **13 Social proof** - the only aggregate devices on leggings pixels in this slice are the star rows
  and rating counts inside the Old Navy "The Reviews Are In" quote cards (V18767 / V18813). They sit
  *under* a first-person quote, so I made them a secondary tag rather than a primary. There is no
  standalone "trusted by N customers" badge over leggings anywhere in the 294.
- **04 VIP list** - Old Navy's Navyist Rewards cardmember carousel (V18768) is a textbook 04 construction,
  but the only garments on its three cards are kids' rompers and men's shorts. Rejected on the garment,
  exactly as rule two requires.
- **17 Press/magazine** - the three mastheads are present (V18787 family) but as an overlay on a
  photograph, not as an editorial layout, so 09 is primary and 17 is secondary.

## Best candidate per format

- **09 PR/review - V18787** (`media/strips/strip_YsUnJ2lQA8LJdkO68qCG.jpg`). Three cards, three different
  publications: a lilac-legging outdoor shot under "AS SEEN IN InStyle", a barre shot under "AS SEEN IN
  TODAY", and a black-legging floor lunge under "AS SEEN IN Women's Health", each with its own quote.
  The clean structural reference in this slice. Four further ad ids run the identical three cards
  (V18791, V18792, V18805, V18806).
- **10 Review/testimonial - V18767** (`media/strips/strip_GVJDiwaXzaYXvPUnWXer.jpg`). Eight cards, each a
  plain studio shot with a blue quote card: customer sentence, product name, five stars, rating count.
  182 recorded days and still flagged live, the longest-running leggings creative I found.
- **06 Simple product carousel - V0673** (`media/strips/strip_iz0lgk9rkVV3s6uHQOR3.jpg`). One periwinkle
  Optime set across seven angles in a mirrored studio, "OPTIME" the only text. Preferred over V0654
  because its leggings are unambiguously full length.
- **18 Bundles - V18779** (`media/f0e5db388f04ebe2504d1923dc60e627d63a56b215854b73138a3ef438e06cd5.jpg`).
  Five pairs of one legging style in five prints, fanned on white, no text at all.
- **08 Lifestyle - V0625** (`media/31d89339faf359822f0b18fc153ecb6eb10480e5ecbc393824fc25090355bf5e.jpg`).
  Lilac 3-stripe leggings mid box-squat in a real gym, "LEGGINGS POUR SQUATS / OPTIME". 434 days, live.
- **19 Special offer - V0663.** Red 50%-off panels alternating with lifestyle cards. Recorded for
  completeness, not recommended: the leggings are on one card of four.
- **05 Product hero - V18789.** The only 05 in the slice and the shakiest entry in the file; see below.
- **07 Product drop - V0687.** Recorded with low confidence; see below.

## Judgement calls I would like overruled if a verifier disagrees

1. **V18789 (Old Navy Active, red set) - eligibility, not format.** The leg is unmistakably legging-cut
   from hip to ankle, but her arm and the "OLD NAVY ACTIVE" lockup cover the waist, so I cannot prove
   it is a separate legging rather than a one-piece unitard. Unitards/bodysuits are ineligible. I kept
   it at `confidence: low`; drop it if you read a unitard.
2. **V0654 (adidas Optime olive) - capri length.** The hem is at mid-calf, clearly below the knee on
   cards 3 and 7, so I treated it as cropped athletic tights rather than bike shorts. If the project
   wants full-length only, this one goes.
3. **V18779 - 18 vs 05.** Five units are grouped, but there is no pack-size or savings wording on the
   pixels. If the five are colourways rather than a 5-pack, reclassify to 05.
4. **V0625 - 08 vs 05.** The crop is tight enough on the legging to argue 05; I applied the brief's
   stated boundary ("a real-life setting is 08") and the gym is unmistakably real.
5. **V18767 / V18813 - 10 vs 14.** Each card carries both a personal quote and an aggregate rating count.
   I ranked the quote (large, leading) over the count (small, supporting). A verifier who reads them as
   co-equal should move these to 14 Combination with tags 10 + 13.
6. **V0687 - 07 for a store opening.** "adidas OUTLET LLEGO AL VALLE DE LOS CHILLOS" is an arrival
   announcement, but what arrives is a shop, not a product. Nothing in the 20 fits cleanly. Happy to see
   it moved to 19 or dropped.

## The rule I applied for "is this a leggings creative"

Several rejected advertisers show leggings on the models. I kept a unit only when the leggings are
**among the goods being advertised** by an apparel advertiser, and rejected when they are **incidental
clothing on someone selling something else**. That is why Wild Gym (96 units of rucking backpacks worn
over leggings), Pure Barre Boston (free barre class), Flagship Training (gym membership), Redu Sculpt
(a waist-trainer band worn over white leggings) and the Fitbodycurve supplement ads are all rejections
despite visible leggings, while adidas and Old Navy general-sale creatives that include a legging card
are kept at low confidence. If the project wants the opposite rule, roughly 40-60 further Wild Gym and
Pure Barre units would become low-value entries.

## Brand-verification catches

- **adidas via WhatsApp / dealer links.** V0628-V0630 resolve to `wa.me/593990639777`, V0663-V0665 to
  `wa.link/...`, and V0687 to a Google Maps pin at Plaza Doral. These are Ecuadorean adidas franchise or
  dealer accounts advertising under the adidas page, not adidas.com. Brand verified from the on-image
  adidas badge, with the destination recorded in `brand_evidence`.
- **Old Navy via two hosts.** Most units resolve to `oldnavy.gap.com`; V18779 resolves to
  `oldnavy.gapcanada.ca`. Same brand, Canadian storefront - its headline prices are in CAD.
- **No wrong-entity matches needed correcting.** Every advertiser name in this slice matched the pixels;
  the problem here was category, not identity. "Seamless Bespoke" is a men's tailor, not seamless
  activewear, and "Contour ink Aesthetics" is a clinic - both are genuine name-collision rejections.

## Duplicate groups (so they are not counted as independent creatives)

- `V18787 = V18791 = V18792 = V18805 = V18806` - identical three press cards, five ad ids.
- `V18767 = V18813` - identical eight review cards, two ad ids.
- `V18763 = V18764 = V18765 = V18766` - identical ten category cards, four ad ids.
- `V0628 = V0629 = V0630` and `V0663 = V0664 = V0665` - identical four cards, three ad ids each.

**23 entries represent 11 distinct creatives.**

## Evidence language

`days` and `live` are the provider's recorded run duration and status only. Every entry is labelled a
**longevity-based candidate**; nothing here establishes spend, ROAS, purchases or profit. The rating
counts, star rows and publication mastheads inside the Old Navy creatives are that advertiser's own
source claims about its own products and are not verified facts, nor claims Celeste may make. Health,
medical and body-transformation claims appear only in rejected units (Fitbodycurve supplements,
Contour ink body sculpting, Redu Sculpt / Copper Slim waist trainers) and are noted in those rejection
reasons; no retained entry carries one.
