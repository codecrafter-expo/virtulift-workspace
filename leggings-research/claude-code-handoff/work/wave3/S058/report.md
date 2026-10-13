# Wave 3 - reviewer S058

Reviewed 2026-10-12. Slice: `work/wave3/S058/assignment.json`, 15 contact sheets, 20 tiles each.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 (every tile on all 15 sheets) |
| Eligible (leggings) - full entries | **10** |
| Rejected (non-leggings / non-apparel advertiser) | **284** |
| Opened at full size beyond the contact sheet | **31** |

Format spread of the 10 entries: 05 x3, 06 x3, 07 x2, 08 x2.

Brands in the slice (14) and how they fell out:

| Brand (as listed) | Units | Eligible | Why |
|---|---|---|---|
| Decathlon Espana | 111 | 0 | summer/beach/camping/padel/swim/footwear/supplement/store-opening inventory; the few women's fitness creatives are shorts or a t-shirt |
| Hanes | 73 | 0 | underwear, bras, tees, socks, pyjama and lounge sets, sweats, plus-size jeans |
| Emily Pilates | 43 | 0 | wall-pilates / weight-loss **subscription** (harnafit.com, pilates-woman.com), not an apparel seller |
| icebreaker | 27 | 1 | merino tops, fleeces and hiking trousers; one genuine base-layer legging |
| Fitnessgruppen | 11 | 0 | home-gym equipment (racks, bikes, rowers, kettlebells) |
| Tiger Lilly Activewear | 11 | 6 | real multi-brand activewear retailer; the richest seam in this slice |
| ORA activewear | 5 | 1 | French multi-brand shop; mostly store photos, yoga props, a golf skort and shoes |
| Bo + Tee | 3 | 2 | one loungewear carousel, two duplicate Super Sculpt carousels |
| Carscoffeeandscrubs | 3 | 0 | bra + bike shorts (Wiskii Active) |
| activelyblackcotton | 2 | 0 | graphic hoodie |
| Move material | 2 | 0 | hand-crocheted toys and ornaments - wrong-entity match |
| Curves Photography Studios | 1 | 0 | boudoir photography service - wrong-entity match |
| L i n a | 1 | 0 | SilkSilky silk pyjamas |
| Seamless Gutters & Paint | 1 | 0 | gutter installation, Florida - wrong-entity match |

## Best candidate per format found

**05 Product-focused hero**
- `V28180` - Tiger Lilly / Fitness Fusion. Maroon high-waist leggings with white side piping run the full height of an empty studio sweep, model's head cropped out, no copy but a side band. The cleanest 05 in the slice. 3 recorded days, not live - longevity-based candidate, weak on longevity.
- `V13188` - icebreaker. Black merino base-layer leggings, branded waistband dead-centre, face hidden behind a book; only type is "Move to natural". 6 recorded days, live.
- `V28181` - Tiger Lilly / Naturally Evie. Sage-blue bra-and-legging set kneeling on a yoga mat on a wooden deck, brand mark only.

**06 Simple product carousel**
- `V18923` - ORA Activewear. Three cards of one outfit front, back and in motion; tie-dye leggings ankle-length, zero on-image text. 187 recorded days.
- `V3742` / `V3743` - Bo + Tee. Four cards of the plum Super Sculpt range across two models and four angles. 62 recorded days each. Caveat below.

**07 Product drop**
- `V28177` - Tiger Lilly / FIT.Gymwear. "FIT.GYMWEAR NEW ARRIVALS" is the largest element; studio hero in raspberry leggings plus four insets of the same set. Best 07 here.
- `V28176` - same campaign, "NEW ARRIVALS" band on a location portrait; the white jacket is the hero piece and the charcoal leggings the second garment.

**08 Lifestyle**
- `V28179` - Tiger Lilly / Naturally Evie. Four women mid-jump on a sunlit rocky outcrop in matching sage leggings; brand mark is the only type. Best 08 here.
- `V28175` - Tiger Lilly. Diagonal collage of a coastal shoot, "GYM & Activewear" over it.

## Formats found zero of - `not found in reviewed sample`

01, 02, 03, 04, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, and closing-funnel 21, 23, 24, 25, 26, 27, 28 are **not found in reviewed sample** on an eligible leggings creative.

Two near-misses are worth recording because they are textbook format over an ineligible garment, which is exactly the failure mode the brief warns about:

- **04 VIP list** - `V28174` (Tiger Lilly, "JOIN THE TIGERLILLY TRIBE / SIGN UP & GET A 20% OFF + access to exclusive promos", member-exclusive copy) is a perfectly built 04. All four models wear **bike shorts**. Rejected. `V28173` is the same campaign cropped at the waist with no legwear at all.
- **19 Special offer / 28 Urgency** - Decathlon runs dozens of large price-and-discount cards (`V7320`, `V7321`, `V7273`, `V12391`), none over leggings.

No 13 Social proof anywhere in this slice: not one review count, star row, customer total or trust badge appeared on any of the 294 images. The only aggregate-style numbers were Emily Pilates weight-loss figures, which are a programme claim, not social proof, and that advertiser sells no apparel.

## Brand-verification catches

- **Tiger Lilly Activewear is a retailer, not the product brand.** The ads carry four different garment labels - **FIT.Gymwear** (`V28176`, `V28177`), **Naturally Evie** (`V28179`, `V28181`), **Fitness Fusion** (`V28180`) and **Coconut Active** (`V28178`) - all landing on tigerlilly.co.za. Recorded in `brand_verified` per entry. If the library counts distinct product brands these are four, under one advertiser page; if it counts advertisers it is one. Do not count them as six brands.
- **ORA Activewear is also a multi-brand shop** (Saint Remy de Provence). On `V18923` no garment logo is legible on any card, so the legging's maker is unknown - `brand_verified` says so rather than guessing.
- **Carscoffeeandscrubs** is an affiliate/creator page; all three ads point at `wiskiiactive.com`. Rejected on the garment anyway (bike shorts).
- **"Emily Pilates"** sounds like an activewear label and the creatives are full of women in leggings. It is a subscription funnel (harnafit.com / pilates-woman.com). 43 units, zero apparel.
- **"Move material"**, **"Curves Photography Studios"**, **"Seamless Gutters & Paint"** and **"L i n a"** (destination silksilky.com) are wrong-entity name matches. All were looked at before rejecting.
- `V28172` is the Halara trap in miniature: the strapline reads "Joggers, Cardigans, **Leggings** & More" and the model wears joggers. Rejected on the pixels.
- `V7315` likewise: a Decathlon price card for a Kiprun **t-shirt**; dark leggings appear only as a sliver at the very bottom edge.

## Judgement calls I would accept being overruled on

1. **`V7334` (Decathlon "Sorteo") - rejected.** A giveaway flat-lay of four labelled items: fitness tee, leopard swim bra, men's khaki fitness shorts and "Mallas Domyos 100" - a real pair of black full-length leggings with its own leader-line label, about a quarter of the composition. I rejected it because the ad is a sweepstake for a mixed outfit and no one garment is the product; also no lesson format fits a giveaway (the arrows carry product names, not benefits, so it is not 01). A reviewer who reads "keep everything" strictly would make it an entry.
2. **`V28182` (FIT.Gymwear "NEW NEW NEW") - rejected as indeterminate.** Brown ribbed high-waist bottoms, cropped at mid-thigh, no hemline anywhere in frame. Could be leggings, could be bike shorts; the same advertiser's `V28174` turned out to be bike shorts throughout. Rejected rather than guessed. If a reviewer with the original asset can see a hem, it is a clean 07.
3. **`V3742` / `V3743` - kept, but half the garments are bike shorts.** On every card one model wears full-length plum leggings and the other wears bike shorts. Eligible on the leggings, but it is a range ad, not a leggings ad, and should not be used as a pure leggings reference. The two units are the **same four card images** (identical file hashes) under two ad ids - dedupe them before counting references.
4. **`V28176` - kept, but the hero garment is a white jacket.** The charcoal leggings are real and fill the lower-left quadrant; they are not what the photograph is about.
5. **`V13188` 05 vs 08.** Called 05 because the branded waistband is centred and the garment fills two thirds of the frame with only the brand line as type. The armchair/wallpaper/Icelandic-book styling is strong enough that a reviewer could defensibly call it 08; tagged 08 secondary either way.
6. **`V28181` 05 vs 08.** Same tension - plain deck and yoga mat, no activity. The deck was treated as a styled backdrop rather than a setting that carries the ad.

## Evidence language

`days` and `live` in every entry are the provider's recorded run duration and live status only - never spend, ROAS, purchases or profit. Every entry is labelled **longevity-based candidate**. Six of the ten entries have 1-6 recorded days (the Tiger Lilly September 2025 burst), so longevity support is thin; only `V18923` (187d), `V3742`/`V3743` (62d each) and `V28175` (24d) carry any duration at all.

No competitor review count, rating, customer total or endorsement appeared on any eligible creative, so no `claim_warning` was needed on any entry. For the record, the **rejected** Emily Pilates block is full of health and weight-loss claims ("lose 20 kg with wall pilates", "I've lost 22 pounds", "melt belly fat in 9 minutes", "25-year-old body at 55", menopause claims) with small-print "hypothetical user experience" disclaimers. None of it may be reused and none of it is a Celeste-usable claim.

## Method notes

- Every tile on all 15 sheets was read. 31 units were opened at full size (the original image or the full-resolution carousel strip, plus individual cards where the strip was ambiguous), including every unit classified 06 and every 05/07/08 put forward.
- Carousels were judged across the whole sequence; `carousel_cards` in each entry records the card count seen, and `why` states it.
- `headline` is stored byte-for-byte from `assignment.json`. On carousel units it is the **empty string** in the source, not null - the empty string was preserved rather than normalised. `primary` is null where the source is null.
- `V0589`/`V0590` each have a video first card that was not captured; the one available card (a graphic hoodie) was judged, and the rejection reason says so.
