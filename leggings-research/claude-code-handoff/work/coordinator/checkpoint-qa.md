# Coordinator QA — independent re-check of `checkpoint/shortlist.json`

Reviewer: coordinator (Claude Opus 5) · Review date: 2026-10-11 · Method: every image opened at
full size from `checkpoint/images/`, judged against the lesson's own canonical frames
(`references/frames/1290.jpg` for 05, `.../1800.jpg` for 13, `.../1890.jpg` for 14,
`.../1950.jpg` for 15, `.../2100.jpg` for 17, `.../2190.jpg` for 19).

The checkpoint was explicitly *not* a finished result. This pass confirms which parts survive.

## Product-focused hero (15 candidates) — 13 confirmed, 2 challenged

| # | Brand | Verdict | Note |
|---|---|---|---|
| 1 | PACT | **confirm 05** | Studio fit shot, short positioning line, colour swatches. Swatch row is a mild features crossover but the garment still dominates. |
| 2 | LSKD | **confirm 05** | Closest match in the whole set to the lesson's Dohn Ash frame: single product, pale studio sweep, one hairline of rotated type. |
| 3 | Ryderwear | **confirm 05** | Plain grey wall, rear fit photograph, no competing text. |
| 4 | Zasuwa | **confirm 05** | Leopard print legging, textured backdrop, one script line. |
| 5 | FunAvocado | **confirm 05, brand challenged** | Three garment angles on white — valid product hero. But "FunAvocado It" reads as a reseller storefront, not a product brand, and the headline is Italian (`ELITEFIT® leggings sportivi`). Needs brand verification before it occupies a unique-brand slot. |
| 6 | ICANIWILL | **confirm 05, weak** | Model walking by a concrete wall — real setting, so it leans toward 08 Lifestyle. Holds as 05 only because the wall is blank and the garment is the subject. Replace if a cleaner ICIW hero exists. |
| 7 | STRONGER | **confirm 05, weak** | "POWER PIECES" is large, co-dominant with the waistband crop. Short positioning line, so still 05, but typography-led. The `BESTSELLER IS BACK IN STOCK` string is the **link headline only** — it is not on the pixels, so this is not format 15. |
| 8 | Yeoreo | **confirm 05** | Three angles plus a product-name strip. The `UP TO 60% OFF` string is link-headline only and absent from the image, so 19 Special offer does not apply visually. |
| 9 | Mooslover | **confirm 05** | Cutout plus worn fit on white. `Free shipping over $49` is link-headline only. |
| 10 | Go Colors | **confirm 05** | Folded colour stack, one positioning line, small shop button. Collection hero. |
| 11 | BLANQI | **confirm 05** | Split panel, maternity fit image, one benefit line. Mild features crossover, acceptable. |
| 12 | BARA Sportswear | **confirm 05** | Tight crop on pocket leggings. Pocket-demo crossover but the garment dominates. |
| 13 | FIGS | **challenged → 07 Product drop** | On-image text is `OUR FIRST-EVER SCRUBLEGGING™`. "First-ever" is a launch announcement, which the guide separates as format 07. Should be relabelled and the hero slot refilled. |
| 14 | FIERCEPULSE | **confirm 05** | Printed legging on flat pink, one playful callout box. |
| 15 | Fanka | **confirm 05** | Fanned colourway array, three-word positioning line. Collection hero. |

**Net:** 13 clean 05s, 1 relabel (FIGS → 07), 1 brand-identity question (FunAvocado).

## Social proof (3 claimed strict + 3 mixed) — only 1 strict survives

| # | Brand | Checkpoint | My verdict | Reason from the pixels |
|---|---|---|---|---|
| 1 | LSKD | strict | **CONFIRM strict 13** | `13,000+ 5 STARS` set in the largest type on the frame, over a clean leggings fit shot. Aggregate rating volume is unambiguously the dominant message. This is the one textbook match. |
| 2 | Ionix Labs | strict | **OVERTURN → 14 Combination** | The dominant elements are the claim headline `Not a miracle. But it actually works.` and a boxed `BUY 1 GET 1 FREE`. The aggregate (`75,000+ women`) sits in small body copy, not as the hero device. Mechanism mix: benefit claim + social proof + special offer. |
| 3 | Cellumove | strict | **OVERTURN → 14 Combination, and leggings visibility fails** | `LOVED BY 25,000 USERS` is the top banner, but it shares the frame with a named five-star testimonial (`Floryn J.`) and a `BUY 1 = GET 1 FREE / EXCLUSIVE DEAL!!!` badge. Separately and more seriously: **the leggings are never visible** — the model holds a sealed poly bag. A creative that does not show the garment is a poor leggings reference regardless of format. |
| 4 | Merino Country | mixed | **EXCLUDE from 13 → closer to 17** | `AS SEEN ON I'M A CELEBRITY GET ME OUT OF HERE` is a broadcast endorsement, not aggregate adoption. Also a men's merino thermal base-layer set, marginal as a leggings reference. |
| 5 | Fanka | mixed | **EXCLUDE from 13 → 14 Combination** | One named testimonial (`Christie S.`) + a masthead wall (PureWow, health, Women's Health, WELL+GOOD) + a `10k+ Active Fanka Fans` footer bar. Three devices; the press column is visually dominant. |
| 6 | Forme | mixed | **EXCLUDE from 13 → 18 Bundles / 19 Special offer** | `The Healthy Aging Posture Bundle` with `$365 → Now $299 / Save $66`. The `Clinicians' Choice` badge is small and peripheral. Bundle and discount are the message. |

**Net: 1 strict social-proof match confirmed, not 3.** The checkpoint's own README warned the six
must not be reported as six strict matches; this pass finds the strict count is lower still.

## Consequence for the brief

Format 13 is the binding constraint on this task. Reaching 15 unique-brand strict social proof
requires 14 more brands beyond LSKD, each with an aggregate trust signal prominent in the image.
The parallel workers are sweeping all 849 visual units for exactly this. Whatever they return is
the honest ceiling: there are **0 API credits** and no key, so no gap-fill query is possible.
