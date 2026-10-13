# Wave 3 slice S094 — reviewer report

Reviewer: **W3-S094** · reviewed 2026-10-13 · 15 contact sheets, 294 units.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | **62** |
| Rejected | **232** |
| Opened at full size | **74** (all 62 entries + 12 rejections that turned on a hemline or a garment call) |
| Distinct creatives behind the 62 entries | **36** (26 single-image, 10 carousels; the rest are byte-identical re-runs, recorded in `identical_creative_in_slice`) |
| Distinct verified brands among entries | **3** — Peachista (58), HyperLuxe Activewear (2), ICIW (2) |

Every unit appears exactly once across `entries` and `rejections`. `headline` and `primary` are
byte-for-byte from `assignment.json` (empty strings and HTML entities preserved; `null` only where
the source was `null`). Carousel card copy is stored per card under `carousel.card_copy` and is never
merged into the parent `headline`/`primary`.

All date/status fields are the provider's recorded run duration and live flag only — **longevity-based
candidate** is the evidence label on every entry. Nothing here is spend, ROAS, purchases or profit.
Every review count, rating, "sold monthly" figure and endorsement quoted below is **that advertiser's
own source claim**, never a verified fact and never a claim Celeste may make.

## Primary-format distribution (entries)

| Format | Units | Distinct creatives |
|---|---|---|
| 01 Features / benefits | 5 | 1 |
| 05 Product-focused hero | 2 | 2 |
| 06 Simple product carousel | 2 | 2 |
| 08 Lifestyle | 17 | 15 |
| 10 Review / testimonial | 4 | 1 |
| 14 Combination | 15 | 2 |
| 16 Product comparison | 9 | 9 |
| 17 Press / magazine | 3 | 3 |
| 19 Special offer | 5 | 1 |

**Not found in reviewed sample:** 02 Benefits (Notes), 03 Ingredients, 04 VIP list, 07 Product drop,
09 PR / review, 11 Samples / trial / welcome kit, 12 Google screenshot, 13 Social proof (as a
*primary*; see the judgement call below), 15 #1 best seller, 18 Bundles, 20 Gift.

Note on 12 and 17: Peachies ran a convincing Google-results creative (V20271) and a clean
Mother&Baby press build (V20306). Both are **nappies**, so both are rejections. Those formats exist
in this slice — just not over an eligible garment.

## Best candidate per format, one line each

| Format | Pick | Days / status | Why it is the pick |
|---|---|---|---|
| 01 | **V20386** (Peachista) | 366d, off | One benefit per card across 5 cards — Butt-lifting, Stretch-resistant, Anti-slip no-roll waistband, Big pockets, Soft and breathable — each pinned to the product with an arrow or cut-away. Cleanest 01 in the slice; 4 identical re-runs behind it. |
| 05 | **V20360** (Peachista) | 382d, off | Two waistband/seat crops plus a full-length model under the wordmark, one short benefit line, no offer and no proof device. |
| 05 (alt) | **V20368** (Peachista) | 376d, off | Five-panel "Bow" collage of one mustard legging including a wide crop of the tied back waist; pure product, no text beyond the logo. |
| 06 | **V13075** (HyperLuxe Activewear) | 224d, off | Front / rear / side / two styled cards of one espresso shape set, zero overlay — the textbook simple product carousel, and the only non-Peachista 06. |
| 08 | **V20372** (Peachista) | 371d, off | Nine cards: six living-room phone photos of one customer cycling through six colourways, then three studio colourway shots. |
| 08 (alt brand) | **V25221** (ICIW, via creator page `sibelkartal_`) | 113d, off | Home-wellness set — mat, singing bowl, smudge still life — where the setting, not the garment, carries the ad. |
| 10 | **V20390** (Peachista) | 366d, off | Seven cards, each a separate named five-star customer review beside that customer's own photo, with no aggregate number anywhere. |
| 14 | **V20380** (Peachista) | 367d, off | "Never Falling Down LEGGINGS" name block + a named five-star quote + two construction crops + "UP TO 50% OFF" + four plain studio cards. Four devices, none subordinate. |
| 16 | **V20361** (Peachista) | 381d, off | Peachista 3XL against "Other leggings brands" 3XL with six ticked rows facing five crossed rows, aligned line for line. Five more colourway variants of this build exist (V20362/63/65/66/67). |
| 16 (alt build) | **V20369** (Peachista) | 376d, off | The leader-line build: four ticked benefits off the Peachista pair above four crossed faults off the grey pair. |
| 17 | **V20357** (Peachista) | 383d, off | `health` masthead, serif article headline, standfirst, author avatar and publication date above the product — the longest-running creative in the slice. |
| 19 | **V20403** (Peachista) | 364d, off | "Buy 2 get 15% OFF / Buy 3 get 20% OFF" in the loudest type on all three cards, above a feature line and a four-up detail grid. |

Longevity context: 58 of the 62 entries are Peachista creatives recorded at 363–383 days, all now
`off`. They are historical references with long recorded runs, not currently-delivering ads, and the
duration says nothing about spend or profitability.

## Brand-verification catches

1. **Three "brands" in this slice are creator pages, not advertisers.** `Emelie Nyman Wänseth` and
   `sibelkartal_` both point at ICIW (`icaniwill.se` / `icaniwill.nl`, ICIW wordmark on the bra band
   and sock); `millie_marshall` points at Oner Active (`uk.oneractive.com`). The two eligible units
   are filed as **brand_verified: ICIW (I Can I Will)** with the creator page kept in `brand_listed`.
2. **Peachies is not Peachista.** 92 units of UK baby nappies and 61 units of plus-size leggings sat
   side by side in one slice under near-identical names. All 92 Peachies units are rejected.
3. **Peachista borrows the `health` masthead** on its advertorial and comparison builds. That is the
   advertiser's own layout; nothing here verifies a Health-magazine endorsement, and it is logged in
   `claim_warning` on all nine affected creatives.
4. **"Other leggings brands" over bike shorts (V20364).** A perfect 16 construction — matched panels,
   5-star vs sad-face, ticks vs crosses — where *both* garments stop mid-thigh. Rejected on the
   garment despite the caption. The exact mirror image of the Cellumove trap in the brief.
5. **Garment traps the copy would have passed:** HyperLuxe's `Shape Set` copy (V13074) is a short-leg
   onesie; its "Perfect Addition For Yoga, Pilates & Walking" (V13076) is bike shorts;
   `millie_marshall`'s Oner Active carousel is bike shorts; two Gerlinéa diet-programme carousels show
   a torso in dark leggings while selling meal replacements; all ten VivoFlex units show a model in
   leggings while selling an orthopaedic stretching strap.
6. **Category labels were unreliable both ways.** Haura Wear's `product_category` reads "unknown
   product" / "women's fashion" and the pixels are pleated skirts and wide-leg denim; Peachista units
   are labelled "clothing", "apparel" and "fashion" interchangeably.

## Claim warnings

42 of the 62 entries carry a `claim_warning`. The serious ones:

- **V20407 group (8 units, 363d)** — "Say goodbye to joint pain", "Alleviate lower joint pain",
  "Treat varicose veins", "Tone leg fat", printed beside an anatomical skeleton with red joint
  markers. Explicit medical claims. Also carries "10k+ Sold Monthly" and "98% positive user reviews".
- **V20357/58/59 (3 units, 383d)** — "can also help improve your abdominal fat accumulation and
  alleviate waist pain" and "Abdominal fat terminator", under a `health` masthead with a named
  publisher and date.
- **V20361 group (6 units)** — "Improve belly fat and skin tissue".
- **V20369 group (3 units)** — "Flattens tummy fat", "Enhances body shape".

None of these may be reused, recreated or paraphrased for Celeste.

## Judgement calls I want someone to overrule

1. **V20385 / V20402 rejected as hosiery (2 units, 367d/365d).** Opened card 3 at native resolution:
   the black legwear is sheer enough to read skin through it and has a visible gusset seam over a
   separate brief. The brief admits "shaping tights" and excludes "hosiery/pantyhose"; I read this as
   hosiery. If the project treats sheer shaping tights as eligible, these become two 08 entries.
2. **V20407 group called 14, not 13 (8 units).** The "10k+ Sold Monthly / 5 stars / 98% positive user
   reviews" lockup is a genuine aggregate-trust device and the only one in the slice. I kept it as a
   co-equal component of a Combination because the problem/solution panel beside it is larger, owns
   the headline and owns the CTA. Anyone needing 13 evidence should look here first — but the medical
   claims make it unusable as a model regardless.
3. **V20380 group called 14, not 10 or 19 (7 units).** Card 1 leads with a named five-star quote and
   card 2 shouts "UP TO 50% OFF". Neither outweighs the other, and four plain product cards follow.
4. **V20369/70/71 called 16, not 01 (3 units).** The leader lines are the eye-catching device, but
   there is an explicit "Other leggings brands" baseline with matched rows, and the guide puts an
   explicit alternative under 16. 01 is tagged secondary.
5. **The 14 UGC carousels called 08, not 06 (14 units).** Several run a customer through multiple
   colourways, which is a 06 idea. My rule was **the lead card decides**: if card 1 is a real person
   in a real setting, the ad reads as lifestyle. V20375 is closest to the line (3 street cards then
   3 studio cards).
6. **V20379 kept (368d).** Cards 1–4 are bike shorts; cards 5–7 are full-length leggings and the
   closing SKU panel names two leggings styles. Kept on the leggings cards, but an adversarial pass
   could call the sequence mixed-garment and drop it.
7. **V20357/58/59 called 17, not 09.** The publication treatment is the whole page furniture —
   masthead, headline, standfirst, byline, date — rather than a quote lifted into a product ad.

## Method notes

- All 15 contact sheets were read tile by tile before anything was opened.
- Full-size opens were done for every unit classified as one of the scarce formats (05, 06, 10, 14,
  16, 17, 19 appear here), every 01 and 05 put forward above, and every rejection that turned on a
  hemline — V8393, V8394, V11346, V11347, V12476, V13073, V13074, V13076, V16370, V20364, V20385,
  V20402.
- Carousels were judged as whole sequences from the full-width strips; card counts are stated in each
  `why`. Where several units share a byte-identical card set I opened one representative and recorded
  the rest in `identical_creative_in_slice` (the largest group is 8 units behind V20407).
- No network calls, no downloads, no image generation. Everything read from local disk.
