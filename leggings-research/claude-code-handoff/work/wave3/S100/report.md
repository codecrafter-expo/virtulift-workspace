# Wave 3 slice S100 - reviewer report

Reviewer: **W3-S100** - reviewed 2026-10-13 - package root `leggings-research/claude-code-handoff`

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 (every tile on all 15 contact sheets) |
| Eligible (entries) | **8** |
| Rejected | **286** |
| Opened at full size | 23 (8 entries + 15 rejections that needed the pixels before I could reject them) |
| Distinct verified brands in entries | 3 - Zasuwa Sportswear, WiSKii Active, Organic Basics |
| Distinct creatives behind the 8 entries | 6 (two near-duplicate pairs) |

This slice is dominated by wrong-entity name matches. Of the 14 listed advertisers, **nine sell no
apparel at all**: ACTIVE (household cleaning chemicals, 57 units), STRETCHIT (a stretching app, 84
units), Activeshop.pl (barber and nail salon equipment, 16), Activel.lt (an electric leg-compression
massager and shoe insoles, 19), gymfactory.eu (strength machines, 6), XPro Training (coaching,
Infrabike pods and a marketing course, 8), Squlpt Body Shaping (cosmetic surgery, 2), Fitnesspoint
Lady (a gym membership, 1) and Fitanu.com (a running-interview post and a Puma shoe campaign, 2).
That is 195 of 294 units before a single garment judgement. A tenth, Organic Basics, is a real
apparel brand with 90 units of which **87 are tops, bras, thongs, swimwear, sweatpants, joggers or
straight-leg trousers**.

## Formats found

### 05 Product-focused hero - 3 entries

| Code | Brand | Recorded run | Why it is the pick |
|---|---|---|---|
| **V18928** | Organic Basics | 365d, **live** | Best longevity-based candidate in the slice: a black ribbed legging-cut bottom filling nine tenths of a plain studio frame, one small centred line of type, nothing else competing. |
| V18954 | Organic Basics | 57d | The cleanest full-length read of the silhouette - foldover waist, moulded thigh, flare from the knee, straight on, both legs in frame. |
| V18957 | Organic Basics | 56d | Same product, taupe, side profile; the angle pair to V18954. |

V18954 and V18957 put a single fibre line (`Made with 88% organic cotton`) in the largest type, so
they are tagged **03** secondary. I did not promote 03 to primary because there is no ingredient
breakdown, no named components and no callout lines - one composition sentence is short of the
Ingredients construction in the guide.

### 06 Simple product carousel - 1 entry

| Code | Brand | Recorded run | Why |
|---|---|---|---|
| **V13320** | Zasuwa Sportswear | 19d | 4 cards, all the same khaki mesh-panel legging set on one model, varying only pose and angle. Product photographs across angles, no text anywhere. Tagged `carousel` + `22`. |

### 08 Lifestyle - 4 entries (2 creatives)

| Code | Brand | Recorded run | Why |
|---|---|---|---|
| **V14156** | WiSKii Active | 48d, **live** | 2 cards at the shoreline, sunlit sea behind; pale-pink crossover-waist full-length leggings, zero on-image text. The setting is the whole creative. |
| V14157 | WiSKii Active | 47d | Identical card media to V14156, separate ad id, run ended. |
| V14154 | WiSKii Active | 49d, **live** | 2 cards at a WISKII x ONIRIQ beach-club activation. See the judgement call below. |
| V14155 | WiSKii Active | 48d, **live** | Identical card media to V14154, separate ad id. |

### Formats with zero matches

**02, 03, 04, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20** and the closing-funnel approaches
**21, 23, 24, 25, 26, 27, 28** - *not found in reviewed sample*. 03 and 22 appear only as secondary
tags. Nothing in this slice carried a review count, a rating lockup, a star row, a bestseller claim,
a press masthead, a pack or bundle, a gift framing or a discount **over an eligible garment**.

Worth recording because it is exactly the trap the brief warns about: the slice is **full** of those
devices over the wrong product. ACTIVE alone supplies a textbook 13 (`100,000+` five stars under a
full product range, V0226), a textbook 15 (`#1 SELLING MOLD STAIN GEL`, V0243), a 09/13 hybrid
(`AMAZON'S CHOICE 4.7 STARS TOP RATED`, V0252), five 25 before/afters and a dozen 12-adjacent social
screenshots - all over washing-machine cleaner. STRETCHIT supplies 84 near-perfect 25 before/afters
and several 19 offer carousels (`40% OFF FOR LIFE`) - all over an app subscription. None of them
belongs in a leggings format set.

## Brand-verification catches

- **`irayasweet` is not a brand.** It is a creator page; the destination is `www.zasuwasportswear.com`.
  Recorded as **Zasuwa Sportswear** (V13319, V13320, V13321).
- **`kowalska.mon` is not a brand.** Creator page; destination `wiskiiactive.com`, and card 1/2 of
  V14154 carries a printed `WISKII x ONIRIQ` backdrop. Recorded as **WiSKii Active**.
- **`Moa Gustafzzon` is not a brand.** Creator page; destination `icaniwill.fi`, cards carry the ICIW
  mark. Rejected on garment (running shorts), not on name.
- **`The Style Cat` is not selling its own product.** Destination `nike.com/gb/nike-fleece`; the
  creative is Nike Sportswear Fleece. Rejected on garment (baggy fleece sweatpants).
- **`Active` is not activewear.** `activecleanco.com` / `activecleaningshop.com` - household cleaning
  chemicals. 57 units.
- **`Activel.lt` is not compression tights.** `CompreLax` is an electric leg-compression massager;
  the rest of the account sells gel shoe insoles. Compression *tights* would be eligible; a massage
  sleeve is a device.
- **`Fitanu.com`** is a real sportswear retailer, but both its units are a marathon-runner interview
  teaser and a Puma Speedcat shoe campaign.

## Copy-versus-pixels mismatch (flagged, not acted on)

**V18928** - headline `NEW Pointelle` and primary `Meet our adorable new Pointelle collection, with
sweet details and cozy, breathable knits.` describe a pointelle knit collection, and the destination
is `/collections/pointelle`. The pixels are a plain black ribbed bottom with no pointelle detail
anywhere. Classified from the pixels, per rule one. Carried as `copy_vs_pixels_flag` on the entry.

## Judgement calls I would accept being overruled on

1. **V14154 / V14155 (WiSKii lemon) - eligibility.** Card 1/2 is two models in bike **shorts**;
   card 2/2 has one model in shorts and one in full-length leggings. Leggings are therefore present
   in half the sequence and on half the models. I kept them as entries with `confidence: medium`
   because a full-length high-waist legging is unmistakably worn and occupies a large part of card
   2/2 - but if the bar is "leggings must be the garment the sequence is selling", these two should
   move to rejections. The card headlines name bras (`Cross back sports bra`, `Riviera Floral Bra`),
   which cuts against me; I did not let that decide it, since copy does not decide eligibility
   either way.
2. **V18928 - hem out of frame.** The crop runs waist to mid-thigh. I can prove skin-tight through
   hip and thigh with the leg split readable; I cannot prove the ankle finish. Confidence medium.
   I separated it from the `Core Straight Leg Pants` units by comparing the thigh: V18976 drapes
   from the hip down, V18928 is moulded.
3. **V18954 / V18957 - 05 vs 03.** The biggest type on both is a composition claim. I ranked the
   composition as a secondary mechanism because it is one fibre statement, not an ingredient
   breakdown. A reviewer who reads "composition is central" literally would flip these to 03.
4. **V13320 - 06 vs 08 vs 22.** Four angles of one outfit on a terrace. I called 06 because the
   location does nothing; a reviewer could reasonably argue the creator-phone look makes 22 the
   primary presentation. I tagged 22 rather than leading with it.
5. **V18931 (Organic Basics, red legwear) - rejected.** The product named on the rail is
   `THE KNIT RIB COLLECTION` and the red legwear reads as opaque hosiery tights (no cuff, no
   waistband seam, feeding straight into the shoe), which the brief excludes. If the verifier reads
   that legwear as leggings, this becomes an entry and a strong 07 Product drop (`Just Dropped`).
6. **V18955 (cream legwear) - rejected** for the same reason, with the hero being an oversized
   sweatshirt.

## Evidence language

Every `days` / `live` / `started` value is the provider's **recorded run duration and status only**.
No spend, ROAS, purchases, CPA or profitability is implied or available. All eight entries are
labelled **longevity-based candidate**. No review count, rating, customer total or endorsement
appears on any eligible creative in this slice, so there is nothing here that could be mistaken for
a verified fact or reused as a Celeste claim. `claim_warning` is `null` on all eight entries. The
health and medical claims I did see - Squlpt's surgical before/afters (V26241, V26242), XPro
Training's "burn up to 1 800 kcal in one session" Infrabike claim and its cryolipolysis offer
(V31379, V31380, V31385), and STRETCHIT's back-pain copy - are all on **rejected**, non-apparel
units and are recorded there.

## Method notes

- All 294 tiles were read on the contact sheets first, then 23 units were opened at full size: all 8
  entries (including individual carousel cards for V13320, V14154 and V14156), plus V13319, V16537,
  V27966, V18931, V18949, V18955, V18965, V18976, V19000 and V19013, which could not be rejected
  safely from a thumbnail.
- The two WiSKii pairs share identical card media; recorded as `duplicate_group`
  `wiskii-lemon-bagatelle` and `wiskii-pink-shoreline`, kept as separate entries because they are
  separate ad ids with their own run data.
- V18954 and V18957 share `duplicate_group` `ob-core-foldover-pants` as a composition pair (same
  product, different colourway and angle), not as identical media.
- Every unit appears exactly once across `entries` and `rejections`; verified programmatically
  (294 = 8 + 286, no overlap, no gaps). Headline, primary, CTA, URLs and every carousel card's copy
  were copied byte-for-byte from `assignment.json` and re-checked against it after writing.
- No API calls, no network, no downloads, no image generation. Only
  `work/wave3/S100/classifications.json` and `work/wave3/S100/report.md` were written.
