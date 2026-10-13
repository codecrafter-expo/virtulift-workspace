# Wave 3 - reviewer S045 report

Reviewed 2026-10-12. Slice: `work/wave3/S045/assignment.json`, 15 contact sheets, 14 advertisers.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 1 |
| Rejected (non-leggings / non-ad) | 293 |
| Opened at full size | 8 units (11 original images, counting carousel cards) |

Every unit appears exactly once across `entries` and `rejections`.

### Format counts among entries

| Format | Count |
|---|---|
| 06 Product focus - simple carousel | 1 |

## What this slice actually contains

This is an almost entirely wrong-entity slice. Of 294 units:

- **Holland & Barrett - 115 units (39%)**: a UK health-food and supplement retailer. Vitamin bottles,
  collagen, haircare, period care, food ranges, and the "Back Your Body" brand campaign (bare shoulder,
  back and midriff close-ups over a green lockup). Not one garment appears anywhere in the 115.
- **Talabat - 70 units (24%)**: Gulf food delivery and q-commerce. Burgers, shawarma, groceries,
  cosmetics, electronics, rewards.
- **Atalon Sportswear - 42 units (14%)**: a real Indonesian men's activewear brand, but its whole
  advertised window here is t-shirts, above-knee shorts, 2-in-1 running shorts, loose Performance
  Chinos, loose Performance Jeans, plus eight recruitment notices. No tights or leggings in any frame.
- **BetterMen: Workout Planner - 27 units (9%)**: a fitness app. Workout charts, meal-plan graphics
  and app-screen carousels.
- **Wildfire Lifts - 12**: garage car lifts. **Express Wear - 8**: Studio Anneloes womenswear
  (wide-leg trousers and jumpsuits). **Adre Sportswear - 6**: football-ultras scarves, hats and
  embroidery design packs. **Run Minnesota - 5**: a running nonprofit's race and hoodie ads.
  **The Curve - 3**: a Danish electric foot file. **Loods Essentials - 2**: men's upper-body
  compression shapewear. **Aquascutum Active - 1**: a neck snood. **Confusion Wear - 1**: a text-only
  discount card. **kathrineagergaard - 1**: wide-leg track trousers. **RVE Compression - 1**: the only
  unit with leggings in it.

## Best candidate per format

**06 Product focus - simple carousel - V23145, RVE Compression**
(`media/strips/strip_ImXdCX9LHqLWgYDffZBt.jpg`; cards at `media/8bd5d5...`, `media/a751fc...`,
`media/480b22...`, `media/f332ba...`).
Four plain in-gym product close-ups, one item per card - calf sleeves, compression shorts, arm sleeve,
then a full-length compression legging on a rower - with nothing burned into the pixels except the RVE
wordmark, and each card naming its own product in its own headline field. 115 recorded days, start
2025-05-18, status not live. **Longevity-based candidate.**

This is the only entry, so it is also the only best-of. I would not put it forward as a reference
*for leggings specifically* without the caveat below.

## Formats found zero of

All of these are **not found in reviewed sample**: 01 features/benefits, 02 benefits (Notes),
03 ingredients, 04 VIP list, 05 product-focused hero, 07 product drop, 08 lifestyle, 09 PR/review,
10 review/testimonial, 11 samples/trial, 12 Google screenshot, 13 social proof, 14 combination,
15 #1 best seller, 16 product comparison, 17 press/magazine, 18 bundles, 19 special offer, 20 gift,
and the closing-funnel approaches 21-28.

That is a statement about *eligible leggings creatives in this slice only*. Plenty of these formats are
present in the slice as non-leggings creatives - Atalon runs textbook 01 and 16 executions over
t-shirts and shorts, Holland & Barrett runs 19 and 18 over supplements, Talabat runs 19 over food -
but a textbook format over the wrong garment is still a rejection, so none of them are recorded as
entries.

## Brand-verification and category catches

Things the metadata said that the pixels contradicted:

1. **V2296, Atalon Sportswear - provider `product_category` is "Compression Leggings".** Opened full
   size: it is a pair of **white above-knee Core Running Pants shorts** laid over a tennis court. The
   primary text on the same ad also claims "50.000+ happy customer" - that number appears **nowhere on
   the image**. Two independent reasons not to trust the record.
2. **Holland & Barrett - 17 units carry `product_category` "fitness apparel" and one carries
   "activewear clothing".** Every one of the 18 is a supplement, protein, gut-health or bare-skin brand
   still. There is no apparel in the entire 115-unit Holland & Barrett set.
3. **V27174 and V27179, Talabat - `product_category` "fashion".** Both are 30%-off food carousels
   (shawarma, teriyaki, burgers, sandwiches).
4. **V2301, Atalon - the creative headline is "ARRIVAL PANTS".** Opened full size: three pairs of
   **above-knee woven shorts**. "Pants" in this brand's naming (also "Fundamental Pants", "Core Running
   Pants") consistently means shorts; the word is not evidence of a leg length.
5. **V13952, kathrineagergaard - `product_category` "athletic apparel", and the brand is a real
   athlete's apparel line.** All three carousel originals opened at full size: **loose wide-leg track
   trousers** with a side stripe, plus a puffer jacket. Not leggings.
6. **V15365 / V15366, Loods Essentials - `product_category` "shapewear", headline "Faja Reductora de
   Alto Rendimiento".** Shaping *tights* would be eligible; these are **upper-body** garments - a men's
   compression tank and a men's compression body shirt.

## Judgement calls I would accept being overruled on

**V23145 (RVE Compression) eligibility - the one call worth a second opinion.**
Only **1 of the 4 cards** is a legging. The sequence is a compression *range*: calf sleeves -> shorts
-> arm sleeve -> legging. I kept it because the brief says to judge the whole carousel sequence, the
legging card is unambiguous in the pixels (full-length, skin-tight, thigh-to-ankle, shot in close-up at
the same prominence as the other three products), and the brand genuinely sells compression tights. A
stricter reviewer could reasonably say the ad is not a leggings ad because leggings are a quarter of
it. If this slice's purpose is to supply *leggings* references rather than *brands that sell leggings*,
downgrade or drop it - the result would then be 0 entries from 294 units, which is an honest outcome
for this slice.

The format call on it (06) is separate and I am confident in it regardless.

**Atalon's "Performance Jeans" (V2272-V2274).** The brief admits jeggings - skin-tight, no fly or belt
loops. These are men's regular-fit stretch-woven jeans on a mid-stride model with clear leg volume, a
fly and a waistband. Rejected as trousers. If anyone wants to re-examine one, V2273 is the cleanest
full-length view.

## Evidence language

`days` / `live` / `started` on the single entry are the provider's recorded run duration and status
only. They are not spend, ROAS, purchases or profit, and the entry is labelled **longevity-based
candidate**. No review count, rating or customer total appears on the one entry's pixels, so no
competitor source claim is carried forward. `claim_warning` is `null`: nothing in the entry makes a
health, medical or drug-comparison claim. (For the record, the rejected Holland & Barrett and BetterMen
sets are full of health and body-transformation claims - but they are rejections, not references, so
they are not propagated.)

No API calls, no network requests, no downloads and no image generation were performed. All review was
against files already on local disk.
