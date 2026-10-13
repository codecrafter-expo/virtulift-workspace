# Wave 3 - reviewer S032 report

Reviewed 2026-10-12. Slice: `work/wave3/S032/assignment.json`, 15 contact sheets, 295 visual units.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings) entries | 17 |
| Rejected | 278 |
| Opened at full size | 32 |

Every unit appears exactly once across `entries` and `rejections` (asserted at write time).

Format counts across the 17 entries: **01** x1 - **02** x1 - **05** x2 - **06** x4 - **08** x5 - **19** x3 - **25** x1.

## What this slice actually contained

The slice is dominated by advertisers that sell no leggings at all:

| Brand | Units | Disposition |
|---|---|---|
| Fabletics Men | 127 | 125 rejected (men's woven shorts, joggers, chinos, golf pants, denim, tees), 2 eligible |
| Flagship Athletic Performance | 66 | all rejected - gym membership / studio-opening ads |
| Long Run Coffee | 37 | all rejected - electrolyte coffee |
| Zea Active | 22 | all rejected - magnesium oil spray |
| Ryderwear Gym | 14 | all rejected - gym memberships and building renders |
| Squatproof | 9 | 8 eligible, 1 rejected |
| VivaCuerpo Mexico | 6 | 3 eligible, 3 rejected |
| tammyhembrow | 4 | all rejected - wirefree bralette and briefs |
| SculptiSleek | 3 | all rejected - high-waist shaping thong |
| L.A Nation Activewear | 2 | both eligible |
| alehendez, Joelie Frenay (ICIW creator pages) | 2 | both eligible |
| Brayden Barrett, rachcollllins, "Saraprincess" | 3 | all rejected - bathroom remodel, Everlane denim, bodysuit |

Six distinct product brands produced the 17 entries: **VivaCuerpo**, **Squatproof**, **L.A Nation Activewear**, **Fabletics**, **ICIW** (two creator pages, counted once as a brand).

## Best candidate per format

- **01 Features / benefits - V29779 (VivaCuerpo, 322 days, live).** Four icon-and-text benefit rows beside a model in full-length black seamless leggings, with glowing hip and knee graphics pointing at the joints the copy names. The strongest single reference in the slice; carries a `claim_warning` for its joint-disorder, inflammation and swelling claims.
- **02 Benefits (Notes) - V26164 (Squatproof, 41 days).** White note card, bold colon headline, numbered emoji checklist over a four-photo collage that includes grey full-length leggings. See the judgement calls below - deliberately marked medium.
- **05 Product-focused hero - V26167 (Squatproof, 30 days).** Twelve-frame grid of one light-blue bra-and-legging colourway, front/side/back, zero competing text. Cleanest 05 here. Runner-up V14182 (L.A Nation): three models in branded sets, no text at all.
- **06 Simple product carousel - V26166 (Squatproof, 34 days).** Six cards of one legging silhouette across navy, taupe, grey and black on an identical studio backdrop, each with an inset back view. Runner-up V26165 (six named styles, same construction).
- **08 Lifestyle - V13688 (ICIW via Joelie Frenay, 17 days).** Five street cards of one black flare-legging outfit on the way to pilates, including a hem close-up.
- **19 Special offer - V29782 (VivaCuerpo, 57 days, live).** A sticky-note "50% OFF SOLO HOY" over an overstock carton of five legging colourways; unusually concrete offer staging. Runners-up V8935 and V8978 (Fabletics split-frame legging/short price promos).
- **25 Before & after - V29780 (VivaCuerpo, 164 days, live).** Illustrated DIA 1 / DIA 14 pair of the same compression legging. Carries a `claim_warning` for the implied 14-day body-shape change.

## Formats not found in reviewed sample

03, 04, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22 (as a primary), 23, 24, 26, 27, 28 - **not found in reviewed sample** as a primary format over an eligible leggings garment.

Worth stating explicitly, because they are the scarce targets:

- **13 Social proof:** zero. The only aggregate-proof pixels in the slice sit over non-leggings products - Zea Active's magnesium spray ("Over 500+ 5-Star Reviews", "Join over 150,000+ Aussies") and Flagship's embedded Google/Facebook review cards for a gym membership. VivaCuerpo's copy claims "mas de 500 opiniones ... 5 estrellas" on V29779/V29780/V29782 but **that text appears nowhere on the pixels** of any of the three. Exactly the trap the brief warns about.
- **09 / 17 PR and press:** zero. No publication masthead anywhere in the slice.
- **10 Review / testimonial:** zero over leggings. Flagship runs star-rated single-customer quotes, but the product is a gym.
- **12 Google screenshot, 11 samples/trial, 20 gift, 16 comparison, 18 bundles:** zero over leggings.

## Brand-verification catches

- **V26167 (Squatproof)** - the destination URL is a *shorts* PDP (`squatproof-shorts-sky-blue...`) and the caption calls it the "Skye set", but all twelve frames show full-length leggings. Pixels win; recorded as leggings.
- **V26168 (Squatproof)** - the inverse. Every card's Zalando link headline reads "SQUATPROOF EVE SEAMLESS - **Leggings**", but all five cards show blue cycling shorts. Rejected.
- **V8922 (Fabletics Men)** - headline and overlay both read "ALLE **LEGGINGS** 2 FUR 29 EUR"; the image is a flat-lay of seven pairs of men's woven shorts. Rejected.
- **V8927 / V8947 / V8949 / V8950 / V8955 (Fabletics Men)** - a circled "2 LEGGINGS POUR 24 EUR" / "2 SHORTS FUR 24 EUR" badge pasted over men's woven training shorts. Same generator, five rejections.
- **V29781 (VivaCuerpo)** - headline "Legging 3D VivaCuerpo"; the image is bare legs in socks with grey sweat shorts rolled at the thigh. Rejected.
- **V29783 (VivaCuerpo)** - garage overstock photo whose polybags are branded **"Grace & Ease"**, not VivaCuerpo, and whose headline and destination are for a blouse. Rejected.
- **V24068 / V24069 (SculptiSleek)** - a perfect four-arrow format-01 construction over a high-waist shaping **thong**. Format right, garment ineligible.
- **alehendez, Joelie Frenay, rachcollllins, "Saraprincess", tammyhembrow** - these are creator/profile pages, not brands. The real advertisers are ICIW (x2), Everlane, Zasuwa Sportswear and Nala respectively; recorded in `brand_verified`.
- **"Zea Active"** is a magnesium-spray line, not an activewear brand despite the name. **"Flagship Athletic Performance"** and **"Ryderwear Gym"** are gyms, not apparel.

## Judgement calls I would accept being overruled on

1. **V26164 -> 02 Benefits (Notes).** It has the note-card-plus-emoji-checklist treatment, but no iPhone Notes chrome, and the seven list items are generic wellness intentions, not product benefits. If the verifier holds 02 to "product benefits in a note", downgrade this to 08 or reject it as brand content. It is the only 02 in the slice, so it will carry weight either way.
2. **V14181 -> 06, and V26163 -> 08, both eligible on one card of four.** I applied one rule consistently: a carousel is eligible when at least one card shows a leggings garment that is itself an advertised product. V14181 card 2 is a dedicated full-length-gym-leggings SKU with name, price and model shot; V26163 card 3 is labelled "Exeros leggings" on a full-length taupe legging. A stricter "dominant garment" test would reject both.
3. **V8999 (Fabletics) rejected on the same axis.** Its card 4/4 does show women's leggings, but only as the right half of a sitewide "70% OFF EVERYTHING" banner with no leggings product named or priced, inside an otherwise all-menswear carousel. Closest call in the slice; the opposite decision is defensible.
4. **V14182 -> 05 rather than 08.** Three models in branded sets with no on-image text, posed on a styled gym set with plants and plyo boxes. I read the gym as a backdrop, not a lived activity. A reviewer who reads it as a real setting should move it to 08.
5. **V26169 -> 06 rather than 05 or 08.** Only three cards, the first of which is itself a nine-frame angle grid of the same tan flare legging. I treated "one product across many angles" as 06's job.
6. **V29780 -> 25 as a primary.** The task's scarce list includes 25, so I used it as a primary rather than forcing a main-20 label; the FORMAT_GUIDE otherwise treats 21-28 as secondary tags.

## Evidence language

All `days` / `live` / `started` values are the provider's recorded run duration and status only. Every entry is labelled **longevity-based candidate**; none of these fields indicates spend, ROAS, purchases or profit. Review counts, ratings and customer totals quoted inside competitor copy (VivaCuerpo's "500 resenas de 5 estrellas", Zea Active's "150,000+ Aussies", Flagship's Google reviews) are **those advertisers' own source claims** - unverified, and not claims Celeste may make. Health, medical and body-change claims are flagged per entry in `claim_warning` (V29779, V29780).

## Method notes

- All 15 contact sheets were read tile by tile. 32 units were then opened at full size: every unit classified as a scarce format (02, 06 x4, 25), every 05 and 01 put forward, every Fabletics unit whose copy mentioned leggings, and every unit where the thumbnail could not settle shorts-versus-leggings or garment-versus-no-garment.
- Carousels were judged across the whole filmstrip; the card count I saw is stated in each `why`, and card-level copy was read from `assignment.json` rather than merged into the parent `headline` / `primary`.
- `headline` and `primary` are copied byte-for-byte from `assignment.json` (verified programmatically; empty strings normalised to `null`). HTML entities such as `&#039;` and `<br />` are preserved as found.
- No network calls, downloads or image generation were performed; all evidence is local disk.
