# Wave 3 — reviewer S049

Reviewed 2026-10-12. Slice: `work/wave3/S049/assignment.json`, 15 contact sheets, 20 tiles each.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings entries) | 7 |
| Rejected | 287 |
| Opened at full size | 32 |

Every unit appears exactly once across `entries` and `rejections`.

"Opened at full size" counts units whose own pixels I opened outside the contact sheet. Three of
those are duplicate groups that share byte-identical card media (the same `media/<sha256>.jpg`
files), so one open covers the group: the ten Vuori unitard records (V15225–V15232, V15234, V15236),
the three Vuori BlissBlend records (V15233, V15235, V15237) and the three Athleta Salutation cuts
(V2325, V2327, V2329 — same shoot, different crops and promo labels; V2329 also carries a second ad
id in `dup_ids`).

## The slice is mostly not apparel

Fourteen listed brands, of which only two sell leggings at all. The volume sits in three advertisers
that sell nothing wearable:

| Brand listed | Units | What the pixels actually sell |
|---|---|---|
| The Booty Co. | 114 | body skincare — lightening intimate gel, booty lotion, breakout bundle, pigmentation pack |
| Peach Up | 71 | BoomBoom Up / Fit Up / Sugar Up anti-cellulite and firming body creams |
| Athleta | 41 | real activewear, but mostly trousers, dresses, skorts, shorts, fleece and socks |
| Active&Fit | 27 | gym-network **membership** (activeandfitnow.com), no garment sold |
| Livvy Dunne | 13 | Vuori (10 are a one-piece unitard, 3 are leggings) |
| Fitish | 8 | skincare / beauty devices |
| Ashira | 6 | Boody bamboo underwear |
| Sculpt-Squad | 5 | med-spa facelift and body treatments |
| Tom's Seamless Gutters | 3 | gutter replacement |
| Louis Florea | 2 | adidas Samba sneakers |
| Association Soutien Commando | 1 | a biography book |
| Contour Spa Canton | 1 | cryo body-slimming package |
| kevin.makela | 1 | ICANIWILL men's tee and track pants |
| sannakarina_ | 1 | ICANIWILL slogan hoodie |

## Entries, by format

### 07 Product drop — 1

- **V2313 · Athleta · "Introducing the Transcend Tight"** — 3-card filmstrip, one teal full-length
  tight in three contexts, every card headed "Introducing the Transcend Tight". Newness of one named
  tight is the hook, so it is a drop rather than 06. `carousel` secondary. 217 recorded days, not
  live, started 2022-05-17 — longevity-based candidate.

### 08 Lifestyle — 3 (one creative, three ad records)

- **V15233 / V15235 / V15237 · Vuori (listed as Livvy Dunne)** — 5 cards, no on-image text at all:
  a creator in a pink BlissBlend bra and matching high-rise full-length leggings on a service road,
  a kerb and a grass bank at golden hour. The setting carries it, which is why it is 08 and not 06.
  `carousel` + `22` secondary. 89 / 74 / 50 recorded days, none live — longevity-based candidates.
  Best of the three: **V15233** (89 days, the longest recorded run of the group).

### 19 Special offer — 3 (one shoot, three cuts)

- **V2325 · Athleta · "40% OFF* SALUTATION"** — best example. Clean navy full-length legging on a
  pale sweep, barefoot side lunge, and the only copy on the pixels is the promotion plus "LIMITED
  TIME" (tagged `28`). 17 recorded days, live at snapshot.
- **V2327** — 1:1 cut, "FRIENDS & FAMILY" label. 16 days, live.
- **V2329** — 9:16 cut, "FRIENDS & FAMILY" label. 14 days, live.

These three are the cleanest thing in the slice for a Celeste offer static: one legging, one discount
line, a neutral backdrop, no borrowed proof.

## Formats found zero of

**Not found in reviewed sample:** 01 Features/benefits, 02 Benefits (Notes), 03 Ingredients,
04 VIP list, 05 Product-focused hero, 06 Simple product carousel, 09 PR/review,
10 Review/testimonial, 11 Samples/trial/welcome kit, 12 Google screenshot, 13 Social proof,
14 Combination, 15 #1 best seller, 16 Product comparison, 17 Press/magazine, 18 Bundles, 20 Gift.

Several of those formats are present in this slice **over the wrong garment**, which is why they are
zero rather than low:

- **12 Google screenshot** — Peach Up V20183 is a textbook Google results page with a sponsored
  result; it sells anti-cellulite cream.
- **13 Social proof** — Peach Up V20207 carries "4,9 estrelas / 578 avaliações" under a laurel, and
  the Fitish carousels carry a five-star rated lockup. Both over skincare.
- **17 Press/magazine** — The Booty Co. runs POPSUGAR, news.com.au and Daily Mail mastheads
  (V27407, V27422, V27430, V27441, V27443). All over body lotion.
- **25 Before & after** — Peach Up and The Booty Co. run dozens. All skin, never a garment.
- **18 Bundles / 16 Comparison** — Peach Up V20209 (Trio Poderoso vs one cream, ticked rows) and
  V20213 (common creams vs BoomBoom Up). Cream, not leggings.
- **02 Benefits (Notes)** — the closest thing is Active&Fit V0320, an iPhone *calendar* screen, plus
  V0325 / V0336 "in/out" note cards. Gym-membership ads, and a calendar is not Notes.
- **20 Gift** — Athleta V2349 "Galentine's Shop" is a genuine gift flat-lay, but one folded pink
  legging sits among roughly twelve items; see judgement calls.

## Brand-verification catches

- **"Livvy Dunne" is not a brand.** It is a creator page running **Vuori** ads; destinations are
  `vuoriclothing.com`, `vuoriclothing.ca` and `vuoriclothing.com/pages/vuori-blissblend`. All 13
  units are recorded against Vuori.
- **"Ashira" → Boody.** All six units point at `boody.com` / `boody.eu` / `boody.co.uk` and show a
  bralette-and-briefs set. Name mismatch, and underwear either way.
- **"sannakarina_" and "kevin.makela" → ICANIWILL** (`icaniwill.fi`), with the same
  "ICIW Sportswear | Training and Gym Clothes" title on every card.
- **"Louis Florea" → adidas Originals** (doubleclick redirect to `adidasoriginals.ro`).
- **"Active&Fit" sells gym access, not clothing**, despite activewear-heavy imagery and a "fitness"
  provider category. Twenty-seven units, zero garments for sale.
- **Athleta's provider category says "clothing" for all 41 units**; 37 of them are trousers,
  dresses, skorts, shorts, fleece, underwear, socks or landscape sale cards.

## Judgement calls I would accept being overruled on

1. **V15225–V15232, V15234, V15236 (10 units, Vuori) — rejected as a one-piece unitard.** The
   biggest call in the slice. Cards 2, 3 and 4 show a continuous scoop-neck bodice running into
   full-length legs: no waistband seam at the midriff, identical fabric above and below the waist.
   Card 1 is a back view with a bomber covering the waist, so on its own it is ambiguous and reads as
   leggings in the thumbnail. Jumpsuits and bodysuits are not eligible, so all ten are rejected.
   If a verifier can show a waistband, these become ten 08 Lifestyle entries.
2. **Mixed-garment collection creatives — rejected on a stated rule.** I treated a creative as
   eligible only where a leggings-type garment is the advertised subject. Where leggings appear in a
   minority of panels or cards and the named subject is something else, I rejected and named the
   panel: V2342 (Vera colour drop, 1 of 5 panels is capri leggings), V2349 (Galentine's gift
   flat-lay, 1 of ~12 items), V2350 and V2351 (Friends & Family sale, Salutation is card 5 of 5),
   V2315 (new arrivals, card 7 of 7), V2318 (Allyson Felix layers capsule, 2 of 4 cards).
   A reviewer who counts "leggings visible anywhere in the sequence" would add six units, and V2349
   would be the slice's only format-20 reference.
3. **V2324 / V2333 (Athleta, "40% OFF SIGNATURE RIB TOPS") — rejected.** The model wears a black
   bottom that may well be a flare legging, but the crop stops mid-thigh and the offer names tops.
4. **V23365 (ICANIWILL) — rejected.** Black leggings are worn in 3 of 4 cards and card 3 is a
   legs-on-the-leg-press shot, but the slogan hoodie is the hero of the other three cards and the
   card titles are generic brand titles.
5. **V2325 / V2327 / V2329 classified 19, not 05.** The composition is a clean product hero; what
   makes it 19 is that the only copy on the pixels is a discount naming the legging line. If the
   house rule is "the discount must be the physically largest element", these move to 05 and the
   slice gains three product-hero references instead of three offer references.

## Evidence language

`days` and `live` are the provider's recorded run duration and status at snapshot. They are not
spend, ROAS, purchases or profit. Every entry is labelled **longevity-based candidate**. Four of the
seven entries are old inactive records (V2313 at 217 days; the three Vuori records at 89 / 74 / 50) —
historical references, not currently running ads. The three Athleta Salutation cuts were live at
snapshot but have short recorded runs (17 / 16 / 14 days), so they are format references, not
longevity-proven winners.

No accepted entry carries a review count, rating, customer total or endorsement, so nothing in this
slice's accepted set could be mistaken for a claim Celeste may make. `claim_warning` is null on all
seven.

Health and medical claims **do** appear across the rejected material and must not be reused in any
form: Peach Up advertises lipedema pain and swelling relief, "dermatologist reveals" framing and
"reduces cellulite in 7 days"; Sculpt-Squad advertises "permanent fat reduction"; The Booty Co.
advertises skin lightening and GLP-1 rapid-weight-loss positioning. All are those advertisers' own
source claims, never verified facts.

## Files written

- `work/wave3/S049/classifications.json`
- `work/wave3/S049/report.md`
