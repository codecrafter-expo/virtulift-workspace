# Wave 3 — reviewer S007 report

Reviewed 2026-10-12. Slice: `work/wave3/S007/assignment.json`, 15 contact sheets, 295 visual units
across 13 listed advertisers.

## Counts

| | |
|---|---|
| Units assigned | 295 |
| Units reviewed | 295 |
| Eligible (leggings) entries | 1 |
| Rejected (non-leggings / non-apparel) | 294 |
| Opened at full size | 5 units (plus 5 individual carousel cards of V12537) |

Every unit appears exactly once across `entries` and `rejections`.

## The one eligible creative

**V29234 — Unfazed Activewear — 08 Lifestyle** (secondary: 01-style callouts, shop-the-look).
211 recorded days, not live, started 2025-02-10. **Longevity-based candidate** — recorded run
duration and status only, not spend, ROAS or purchases.

Five-panel at-home-workout collage. Full-length opaque black high-waist leggings are worn in three
panels (ankle-length, over trainers) and are named by a handwritten arrow reading `sky leggings`.
The living room, kettlebell beside a laptop, green juice, slouch socks over New Balance trainers and
a yoga mat are what carry the ad, so the primary is Lifestyle, not Features/benefits: the three
handwritten arrows label *product names* (`core sportsbra`, `slouch socks`, `sky leggings`), not
reasons to buy. Opened at full size; the `unfazed` wordmark is legible on the sports-bra underband.

Copy is Dutch and is reproduced byte-for-byte in `classifications.json`. No health, medical or
drug-comparison claim is present, so `claim_warning` is null.

**This is a judgement call I would accept being overruled on.** A reviewer who reads the three
leader lines as the dominant device would classify it 01 Features / benefits. I put the device
secondary because the labels carry no benefit language at all.

## Formats found zero of in this slice

All of the following are **not found in reviewed sample**: 01, 02, 03, 04, 05, 06, 07, 09, 10, 11,
12, 13, 14, 15, 16, 17, 18, 19, 20, and closing-funnel approaches 21–28. Only format 08 is
represented, by the single entry above.

No scarce-format candidates are being put forward. There is nothing in this slice I would defend
through an adversarial re-check as a 13, 06, 16, 18 or any other scarce format on *leggings*.

## Why 294 units were rejected

Judged from the pixels in every case; the brand name and provider category were never the deciding
factor, but they happened to agree with the pixels throughout this slice.

| Advertiser | Units | What the pixels actually show |
|---|---|---|
| Motion | 186 | Two different software companies, both called "Motion" (`usemotion.com` AI calendar, `motionapp.com` ad-creative analytics, plus `runneth.com`). App UI, 3D blob mascots, wojak memes, Slack/iMessage mockups, webinar posters. No garment anywhere. |
| Haven Athletic | 39 | Organized gym duffels and backpacks. The bag is the product in all 39. |
| Red Light Contour | 29 | Local clinic offers — red-light body contouring, hydration-glow medi-facials, spinal decompression. Treatment beds, underwear/bikini torsos, faces. No apparel. |
| Michi D'Amato | 12 | Italian menswear boutique — blazers, suits, coats, loafers, `SALDI` typography. |
| Lift Glucose | 9 | Glucose chews, effervescent tubes, shot bottles. |
| Moby Move | 6 | Dublin/Wicklow e-bike share; bikes and riders in jeans. |
| Nation Athletic | 4 | BJJ no-gi sets = short-sleeve rash guard + loose fight shorts. Shorts are excluded. |
| movement.so | 3 | Creator app-builder SaaS; phone and laptop mockups. |
| Gymgasm | 2 | Oversized anime graphic t-shirts, flat on a coloured backdrop. |
| Vortex Wear | 2 | Anime graphic t-shirts on hangers against brick. |
| Heist Studios | 1 | See below. |
| NEXES Pilates | 1 | See below. |

## The two rejections worth challenging

**V12537 — Heist Studios, 7-card carousel.** Card 7's own headline is
`Your favourite tights, now in bundles`, the destination is a multipack collection, and the copy
reads exactly like an eligible shaping-tights bundle. The pixels say otherwise. I opened five of
the seven cards individually at full resolution: card 3 shows a visibly sheer mesh hip panel and a
foot fully enclosed inside the shoe; card 6 shows the same footed construction. These are
footed hosiery/pantyhose worn with heels, plus a seamless shaping bandeau-and-brief set on cards 4
and 7. The brief excludes hosiery/pantyhose and shaping *shorts*, so the whole sequence is rejected
despite being a clean 18/06 construction. This is the one place in my slice where copy and pixels
disagree and the copy would have pulled it through.

**V17896 — NEXES Pilates, 3-card carousel.** Three women in full-length leggings on a Cadillac
frame and a wunda chair. Every card is dominated by the wooden apparatus, the destination is the
studio's Instagram profile, and there is no garment name, callout, price, logo or brand mark on any
pixel. I read the leggings as incidental studio wardrobe rather than the advertised product and
rejected it. A reviewer who weights "leggings clearly visible and prominent" over "what is being
sold" would keep it — I would not defend it as a leggings *ad*.

## Brand-verification notes

- **"Motion" is two separate advertisers under one listed name** — brand_ids `fzhd57KzbAuGAD1molgB`
  (120 units, `usemotion.com`) and `pycr9qFCdqVU06CUbUBS` (64 units, `motionapp.com`), plus
  `5LSzpniB4f5CwtRGlsKj` (2). Both are software; neither is apparel. Worth splitting in the index.
- **Haven Athletic**, **Nation Athletic** and **Gymgasm** are genuine athletic-apparel/equipment
  advertisers with no leggings in their window — rejected after looking, not on category.
- **Red Light Contour** creatives carry body-transformation, weight-loss, cellulite-reduction and
  spinal-condition claims. They are rejected as non-apparel, but if any are ever retained elsewhere
  they need a `claim_warning`: these are health/medical claims and are that advertiser's own.
- **Unfazed Activewear** verified from the destination host plus the on-garment `unfazed` wordmark.

## Evidence language

All `days` / `live` / `started` values recorded here are the provider's run duration and status
only — never spend, ROAS, purchases or profit. Everything is labelled
**longevity-based candidate**. No competitor review count, rating or customer total appears on any
pixel in this slice, so there is nothing in it that Celeste could or should restate.
