# Wave 3 — reviewer S035 report

Reviewed 2026-10-12. Slice `work/wave3/S035/assignment.json`, 15 contact sheets, 294 visual units.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (leggings entries) | 14 |
| Rejected (non-leggings / non-apparel) | 280 |
| Opened at full size | 35 (all 14 entries + 21 rejections that turned on a hemline, a hidden card or a garment silhouette) |

Every unit appears exactly once across `entries` and `rejections`.

Distinct advertisers in the slice: 14. Advertisers contributing eligible entries: **3** — Rhone, Athleta (running on a creator page) and Zasuwa.

### Eligible entries by format

| Format | Count | Units |
|---|---|---|
| 05 Product-focused hero | 5 | V22681, V32224, V32226, V32232, V32233 |
| 07 Product drop | 4 | V22664, V22671, V22686, V22738 |
| 08 Lifestyle | 3 | V25121, V25122, V25123 |
| 19 Special offer | 2 | V32225, V32234 |

## Best candidates per format

**05 Product-focused hero — V32226 (Zasuwa, 381 recorded days).** The cleanest hero in the slice: olive scrunch-back leggings filling the frame on a plain light-grey ground, and the only text is the brand name plus “Workout Compression Leggings>>”. No offer, no rating, no setting. Longevity-based candidate.

**05 runner-up — V22681 (Rhone, 40 recorded days).** Four-panel colourway hero; three panels are leggings (hip close-up with the curved pocket yoke, a full-length emerald pair to the ankle, a full-length blue pair). Text is two colour swatches and the wordmark. Useful because it sells two colourways without a price.

**05 — V32224 and V32233 (Zasuwa).** Black scrunch and black studded-cutout leggings on a plain studio ground, the only text a category line. Same construction as V32226 at a wider crop.

**05 — V32232 (Zasuwa).** “SHEER MESH LEGGING” with the mesh stripe shown rather than annotated — a clean example of naming a construction detail without pretending to be an ingredients ad.

**07 Product drop — V22664 / V22671 / V22686 (Rhone, 58 / 49 / 34 recorded days).** One “New: Pool Blue” collage in three aspect ratios. A colourway launch carried entirely by the garment: a leggings hip close-up showing the pocket yoke, a full-length reclining shot to the ankle, and a tee in the same colour. Three records, one creative — deduplicate before counting.

**07 — V22738 (Rhone, 9 recorded days).** Five-card women’s-launch carousel. See the judgement call below; it is also the slice’s only press-device evidence.

**08 Lifestyle — V25121 / V25122 / V25123 (Athleta, 6 recorded days, live).** Creator-shot maternity leggings across five cards each, in real settings, no on-image text. Three near-identical sets from the same creator; treat as one reference.

**19 Special offer — V32234 (Zasuwa, 374 recorded days).** “BUY 3 GET 1 FREE” under a “Summer Sale” script line with a boxed Shop Now button, set over a close crop of black leggings. The quantity promotion is unambiguously the loudest element — the structural analogue of Celeste’s own multi-buy ladder.

**19 runner-up — V32225 (Zasuwa, 386 recorded days).** “FISHNET LEGGINGS” with “Discount Up To 25%” at display size and an ORDER NOW button. Marked medium confidence: the product name is physically larger than the discount, so a reviewer may prefer 05 with 19 secondary.

## Formats found zero of — not found in reviewed sample

01, 02, 03, 04, 06, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18 and 20 are **not found in reviewed sample** as a primary format over an eligible garment.

Worth recording as near misses, because the construction exists in this slice but sits over an ineligible garment:

- **16 Product comparison** — V22666 (Rhone) is a six-card “The pant guide: Commuter Pro” with five numbered fits and matched descriptions. Textbook 16, over men’s woven commuter trousers with a fly and belt loops.
- **17 Press / magazine** — V22738 card 1 reproduces a WWD masthead, headline and article body over a leggings photo. Carried as a secondary tag; see below.
- **03 Ingredients** — V22726 card 3 (Rhone Strata) lists “Seamless / 4-way stretch / GOLDFUSION Anti-Odor Technology / Machine washable”. Over a loose relaxed trouser.
- **10 Review / testimonial** — V22712 (board shorts) and V22743 card 4 (Reign Tee) both carry an attributed five-star customer quote. Over swim shorts and a tee.
- **19 Special offer** — V32221 is a clean “BUY 3 GET 1 FREE” over mid-thigh scrunch **shorts**, not leggings.

No 13 Social proof anywhere in this slice: no review count, star row with a count, customer total or trust badge appeared on any pixel I reviewed, on an eligible garment or otherwise.

## Brand-verification catches

- **V25121 / V25122 / V25123 are Athleta, not “shey.hutzler”.** The listed advertiser is a creator page; all three destinations are `athleta.gap.com` (and `athleta.gapcanada.ca` on V25123). Recorded under Athleta with the creator page noted. If another reviewer’s slice also contains Athleta, these are the same brand for the one-brand-per-set rule.
- **V22738’s destination is `wwd.com`, not rhone.com** — the ad clicks through to the trade-press article itself. The promoted brand is still Rhone, named throughout the reproduced article.
- **Klompenfabriek Traa trades as “Klompenkoning”** (`klompenkoning.nl` on the pixels). Same entity; rejected on garment regardless.
- **Three wrong-entity / non-apparel advertisers in the slice**: Training121 (basketball coaching drills), VAURA Pilates (studio and franchise recruitment) and Klompenfabriek Traa (wooden clogs). Ally Maki, Bryce Hirschberg, judit.castilla and regitzepontoppidan are personal or creator pages with no leggings in their window.
- **Zasuwa’s own copy disagrees with its own pixels on V32225**: the ad record’s headline says “10% Off Your First Order” while the image says “Discount Up To 25%”. Flagged in `claim_warning`. Both are the advertiser’s claims; neither is verified.

## Judgement calls I want overruled if the coordinator disagrees

**1. All 68 Pure Barre units rejected.** Every Pure Barre creative in this slice advertises a barre class or membership — free intro and foundation classes, open houses, new-studio openings, class formats, a franchise location. Participants and instructors wear leggings in almost every frame, and some shots (V21786 “STRONG LOOKS DIFFERENT HERE”, V21754) are strong leggings imagery. But no garment is offered for sale, named, priced or linked: the product is a service. I applied `CLAUDE.md`’s “exact leggings relevance, destination page, match to our product and offer” and rejected all 68 consistently. **If the coordinator wants worn-leggings imagery retained as 08 Lifestyle composition reference, this is the single largest block to reverse, and it reverses cleanly** — the rejection reason is identical on all 68.

**2. V22711 (Rhone “DoubleTake”) rejected on an undeterminable hemline.** A model seated on a yoga mat in blue, back three-quarter. The bottoms show the same curved pocket yoke and waistband construction as the Rhone leggings I did accept (V22681, V22664), and no bare calf is visible — both of which point to leggings. But the pose folds both legs underneath and the hem is never in frame, even zoomed. I did not use copy to classify, but I note that the record’s headline and destination both name a *skort*, which removes the benefit of the doubt. Rejected rather than entered at low confidence.

**3. V22738 classified 07, not 17.** Card 1 alone is a clean format-17 construction (WWD masthead, headline, article body over a product photo). Cards 2–5 are straight product shots of the new women’s range. I followed the brief’s instruction to classify the sequence rather than the first frame, and the sequence announces a collection launch — so 07 primary with 17 carried as a secondary tag. **If the coordinator judges the lead card decisive, this is a legitimate 17 and would be the only one in the slice.** Caveat for whoever promotes it: the carousel is a mixed-garment collection — leggings on cards 2 and 3, but also bike shorts and two skorts — and it ran only 9 recorded days.

**4. V32225 classified 19, not 05.** The product name is the physically largest text; the discount and its ORDER NOW button are the strongest call to action. Marked medium confidence.

**5. Three Rhone “Pool Blue” records and three Athleta creator records are each one creative.** V22664 / V22671 / V22686 are the same collage at 1:1, 9:16 and square; V25121 / V25122 / V25123 are the same five-card creator set across two storefronts. Kept as separate entries because they are separate ad records with separate run durations, but **they must not be counted as six distinct references.** Effective distinct creatives in this slice: 8, across 3 brands.

## Evidence discipline

All `days` / `live` / `started` values are the provider’s recorded run duration and status. Everything here is labelled a **longevity-based candidate**: none of it establishes spend, ROAS, purchases or profit. Every discount, pack offer, press quote and five-star rating noted above is the respective advertiser’s own source claim, captured as research — never a verified fact and never a claim Celeste may make. Health, medical and drug-comparison claims: none found in this slice. No API calls, network requests, downloads or image generation were performed; all work was on local disk.
