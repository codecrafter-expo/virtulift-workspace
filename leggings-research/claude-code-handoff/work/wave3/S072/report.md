# Wave 3 — reviewer S072 report

Reviewed 2026-10-12. Slice: `work/wave3/S072/assignment.json`, 294 visual units across 14 listed
advertisers, rendered as 15 contact sheets of 20 tiles.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings) entries | 1 |
| Rejected (non-leggings) | 293 |
| Opened at full size | 8 |

Every unit appears exactly once across `entries` and `rejections`.

Format mix of the entries: **06 Simple product carousel — 1**. Every other format is
`not found in reviewed sample` (see the gap list below).

Units opened at full size: V7672 (strip + card 6 original), V8499, V18819 (strip + card 6
original), V18820, V21281, V21282, V21284, V25614.

## What this slice actually is

This is almost entirely a wrong-entity slice. The 14 advertisers break down as:

| Advertiser | Units | What the pixels show |
|---|---|---|
| Mandala | 99 | perfume bottles and fragrance-dupe price offers (Mexican perfume brand, not the yoga-apparel label of the same name) |
| peach fuzz | 76 | Danish women's razors, blades and starter boxes |
| Bartek Śnieciński Sculptures | 52 | bronze and stone gallery sculptures |
| Kali Pilates | 23 | a portable pilates bar and band kit |
| The Learning Curve | 14 | children's magnetic tiles and puzzles |
| Pretty as Peaches | 8 | Shapermint bras/bodysuit, SGX NYC haircare, Nurtec ODT medication |
| Essentrics Workout | 6 | a workout-video subscription |
| Barrel Exhaust | 4 | motorcycle exhausts |
| Fit & Fun | 3 | sauna blanket and PEMF mattress |
| Barrett Official | 2 | men's suede loafers |
| Olivia Ponton | 2 | Vuori loose jersey sets and bike shorts |
| DomiJay | 1 | **Fanka leggings — the single eligible unit** |
| Skyler Springstun Model Page | 1 | Alphalete bra and bike shorts |
| Linda ' s Livestyle und Beauty Tests | 1 | supplements |

## Best candidate, per format

**06 Simple product carousel — V7672 (Fanka, via the DomiJay creator page).**
Six cards in order, no on-image text on any of them: three-quarter side, mid-stretch, front,
rear crop of the glute/thigh seaming, full front, waist-to-ankle detail crop. One product
photographed across angles plus a detail crop — the textbook 06 sequence. Confirmed leggings by
opening card 6 at full size: high-waisted, ankle-length, side thigh pocket, raised 3D line
detailing over the knee, and a separate cropped top above the waistband on card 4 rules out a
bodysuit. 367 recorded days, not live, started 2024-07-05 — **longevity-based candidate**, which is
run duration and status only, not spend, ROAS or profit.

## Formats with zero examples

`not found in reviewed sample` in this slice: 01, 02, 03, 04, 05, 07, 08, 09, 10, 11, 12, 13, 14,
15, 16, 17, 18, 19, 20, and the closing-funnel tags 21–28. Plenty of textbook *constructions* of
13 (social proof), 15, 16, 18, 19 and 12 appear here — peach fuzz's `Over 10.000 kvinders
favoritskraber` and Trustpilot lockups, Mandala's `+80,000 clientes felices` star rows and `3x2`
pack maths, Kali's `TRUSTED BY 12,350+ CONFIDENT WOMEN` grid, peach fuzz's literal Google
search-results screenshot (V19911) — but every one of them is over a razor, a perfume bottle or a
pilates bar. Per rule two they are rejections, not format references.

## Brand-verification catches

- **V7672 is not DomiJay.** The listed advertiser is a creator page. The destination is
  `fanka.com` with a creator discount code, so the promoted brand is **Fanka**. Recorded as
  `brand_listed: DomiJay` / `brand_verified: Fanka`.
- **Mandala here is the Mexican perfume brand**, not the German yoga-apparel label of the same
  name. All 99 units are fragrance pixels; `mandala.mx` appears on-image repeatedly.
- **Olivia Ponton and Skyler Springstun are creator pages running brand ads** — Vuori and
  Alphalete respectively. Both rejected on the garment, not the brand.
- **Pretty as Peaches runs three unrelated advertisers' creative** — Shapermint, SGX NYC haircare
  and Nurtec ODT (a prescription migraine drug). The Nurtec unit (V21285) carries a full
  prescribing-information card; flagged as pharmaceutical and rejected.

## Judgement calls I would like overruled if the verifier disagrees

1. **Kali Pilates (23 units) rejected wholesale.** Several — V13910, V13912, V13923, V13924,
   V13927 — show models in unmistakable full-length leggings. I rejected them because the
   advertised product in every case is the pilates bar, band kit and video workouts; no legging is
   for sale. If the sweep wants "leggings visible in the pixels" rather than "leggings is the
   product", those five flip to eligible.
2. **V8499 (Essentrics) rejected.** Card 3 shows sheer black dance tights under a leotard. Hosiery
   is not eligible and the product is a subscription, so it is out twice over, but the legwear is
   visible enough that I am flagging it.
3. **V25614 (Alphalete via Skyler Springstun) rejected.** Its destination URL explicitly lists
   `womens-amplify-pump-legging-scarlet`, but all six cards show high-rise bike shorts. Pixels
   decided it. If a verifier reads the URL instead, the call reverses — I think it should not.
4. **V7672 primary format.** I called 06 rather than 08 Lifestyle. The brick wall and pavement are
   a backdrop rather than a setting that carries the ad, and the sequence is angles plus a detail
   crop. I did not add a `22` UGC secondary tag because these are posed, well-framed stills rather
   than casual creator footage; a reviewer who reads the creator framing differently could add it.

## Evidence language

`days` and `live` throughout are the provider's recorded run duration and status only — never
spend, ROAS, purchases or profit. Every candidate is labelled **longevity-based candidate**. Any
review count, rating, customer total or Trustpilot badge seen inside these creatives is that
advertiser's own source claim, never a verified fact and never a claim Celeste may make. No
health, medical or drug-comparison claim appears in the one eligible entry (`claim_warning: null`);
the Nurtec unit V21285 is the only drug creative in the slice and it is rejected.
