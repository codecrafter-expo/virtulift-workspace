# Wave 3 — slice S098 review report

Reviewer: W3-S098. Reviewed 2026-10-13. No network, no API calls, no downloads, no image generation —
every judgement is from the local contact sheets, the local carousel strips and the local original card
and image files.

## Counts

| | |
|---|---|
| Units assigned | 294 |
| Units reviewed | 294 |
| Eligible (entries) | 37 |
| Rejected | 257 |
| Opened at full size (original card / image file, not the derived strip) | 30 |
| Carousel units in slice | 195 of 294 |

Every unit appears exactly once across `entries` and `rejections`.

Verified brands behind the 37 entries: **NVGTN (31), Fanka (4), GORNATION (1), Zasuwa Sportswear (1)**.
Primary formats found: **06 Simple product carousel (21), 08 Lifestyle (13), 19 Special offer (3)**.

All duration and status figures are the provider's recorded run duration and live flag only. Everything
here is a **longevity-based candidate**; nothing in this slice evidences spend, ROAS, purchases or profit.

## What the slice actually contained

The slice is 14 advertisers, and 11 of them have no leggings in their window at all:

- **ActiveHerb (18)** — Chinese herbal supplements. Wrong-entity match.
- **Compression Socks World (90)** — knee-high graduated compression socks, nothing else. This is the
  single biggest block in the slice and it is entirely socks. It also contains the best format-13
  construction I saw anywhere in the slice (a `200,000+ HAPPY CUSTOMERS` / Trustpilot lockup) over a
  bare calf in a sock. Rejected on the garment, exactly as the brief's Cellumove example requires.
- **GORNATION (84)** — calisthenics equipment: rings, parallettes, dip bars, pull-up bars, weight vests,
  grips, plus men's shorts and tees and some recruiting posts. One single ad out of 84 shows leggings.
- **RHINO Performance (17)** — air-compression recovery boots and motivational quote carousels for runners.
- **Gracemurrphy (7)** — Peachy Den bowler bags.
- **GFF (6)** — one 10-card creator photo dump, replicated six times, destination Aerie new arrivals,
  no identifiable leggings on any captured card.
- **I'm Alyssa Lau (3)** — Athleta new arrivals; the bottom worn is a loose black wide-leg trouser.
- **eviepenington (2)**, **Squat University (2)**, **FitnessFuse (1)**, **The Run Hub (1)** — see below.

The leggings work is concentrated in **NVGTN (58 units, 31 eligible)** plus four **Fanka** creator ads
running under the page name *Jackie Baker*, and one **Zasuwa Sportswear** creator carousel under *mjose_gp*.

## The eligibility line I drew, and why

More than half of NVGTN's window is **bike shorts**, which the brief excludes. Many of its carousels mix
shorts and leggings in one sequence, so a single rule had to cover them. I used:

> A carousel is eligible when full-length, cropped or flare leggings are worn in **at least 40% of the
> captured cards, or on the lead card**. Otherwise it is rejected as a shorts-dominated sequence.

That rule is applied uniformly and is stated in each entry's `leggings_evidence` with the actual card
counts, so a verifier can re-run it. It produces, for example:

- V18587/V18588 — **rejected**: lead card (opened full size) is a pink bike short and 7 of 10 cards are
  shorts, leggings on 3.
- V18591 — **kept**: lead card is four poses in full-length flare yoga pants, 2 of 5 cards leggings.
- V18597 — **rejected**: leggings on one of two models in one card out of four.

I also rejected three NVGTN carousels (V18611/V18612, V18616, V18625) made entirely of folded-garment
still lifes. They may well be leggings, but the pixels show only a folded pile or a waistband crop, and
the cut cannot be determined. That is a deliberate conservative call, flagged below.

**Flares and wide-leg jersey pants.** A large share of NVGTN's leggings work is the flare / wide-leg yoga
pant. I treated these as eligible (the brief lists “flared/cropped-flare yoga pants”) when the garment is
fitted through the hip and thigh and flares from the knee. Where the leg was loose from the hip and
drapey — the Oner Active card 4 and the Athleta trousers — I rejected it as a wide-leg trouser.

## Best candidates per format

### 06 Simple product carousel — 21 entries

| Code | Brand | Days / status | Why it is the best of its kind |
|---|---|---|---|
| **V13438** | Fanka | 440d, off, 2024-03-01 | Longest-running creative in the slice. 5 creator cards that work entirely through the garment: full-length mirror selfie, top crop, side crop of the ribbed thigh panel, rear crop of the contoured seat seams with the Fanka waistband logo, closing selfie. No text at all on the pixels. |
| **V18641** | NVGTN | 1d, off | The cleanest textbook 06 construction: three models walking one set in three colourways against a dark concrete studio — a pure colourway line-up with nothing else in frame. |
| **V18589** | NVGTN | 279d, off, 2024-10-01 | Longest-running NVGTN 06: ten cards of one seamless range across colourways, models and locations, no text anywhere. Mixed — four cards are bike shorts. |
| V18593 | NVGTN | 151d, off | One outfit front / back / detail crop / three-quarter on a teal cyclorama with the light stand left in shot. |
| V18644 | NVGTN | 1d, off | Pair, rear, waistband crop, front — the crop is the clearest legible NVGTN waistband logo in the slice. |

### 08 Lifestyle — 13 entries

| Code | Brand | Days / status | Why |
|---|---|---|---|
| **V13439** (and its twins V13440, V13441) | Fanka | 394d / 389d / 369d, off | Three separate long-running ad records of one 6-card creator set: hot-pink Fanka set, skipping and deadlifting on her own garden decking. The home-workout setting carries it completely. |
| **V18590** | NVGTN | 219d, off, 2024-11-30 | Two women in cowboy hats with a lasso in an open field at dusk, all four cards in flare yoga pants. The strongest setting-led execution here. |
| **V18617** | NVGTN | 1d, off | A mother carrying an infant car seat down a driveway in cropped leggings, closing on the boot packed with folded stock — the most ordinary, most reproducible real-life use in the slice. |
| V18607 | NVGTN | 3d, off | Mountain-summit pose, brown flares, four cards. |
| V18605 | NVGTN | 3d, off | Boardwalk-over-water set with two tight fabric crops in the middle. |

### 19 Special offer — 3 entries

| Code | Brand | Days / status | Why |
|---|---|---|---|
| **V18591** | NVGTN | **191d, LIVE**, started 2026-04-04 | The only live entry in the slice and the longest-running offer creative: `WE'RE LIVE` / `CODE: UNLOCK20` / `48 HOURS ONLY` set in heavy white type over a four-pose line-up in flare yoga pants. |
| **V18608** | NVGTN | 2d, off | The most interesting 19 execution: the offer is hand-lettered on cardboard signs carried through a hitch-hiking road-trip sequence — `BUY ONE` on one card, `GET ONE FREE` on the next. Craft worth studying; the mechanic is that advertiser's own, not Celeste's. |
| V11513 | GORNATION | 1d, off | `BLACK WEEKEND` wordmark, a dated five-day window, a `LIVE NOW` bar and a `SHOP NOW` button over a model in black high-rise leggings. Medium confidence — see judgement calls. |

## Formats found zero of — `not found in reviewed sample`

01, 02, 03, 04, 05, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20 — all
**not found in reviewed sample**, and likewise the closing-funnel approaches 21, 23, 24, 25, 26, 27
(22 and 28 appear only as secondary tags).

Two of those deserve a note, because the slice *looked* like it would deliver them:

- **13 Social proof.** Compression Socks World carries textbook aggregate-proof lockups — a six-figure
  customer count and a Trustpilot rating — but every one of them sits over knee-high socks. Rejected on
  the garment. This is the Cellumove failure mode exactly; no format-13 leggings reference exists here.
- **05 Product-focused hero.** 99 of the 294 units are single images, and every single one of those
  belongs to ActiveHerb, Compression Socks World, GORNATION, FitnessFuse or The Run Hub — none of which
  sell leggings. Every leggings unit in this slice is a carousel, so 05 could not occur.

## Brand-verification catches

The listed advertiser is a creator page rather than the product brand in five cases. Each was resolved
from the destination host and, where possible, from branding on the pixels:

| Listed | Actually advertising | Evidence |
|---|---|---|
| Jackie Baker | **Fanka** | `fanka.com` destination; pink Fanka logo stitched on the legging waistband, seen full size |
| mjose_gp | **Zasuwa Sportswear** | `zasuwasportswear.com` destination |
| eviepenington | Oner Active | `us.oneractive.com` / `uk.oneractive.com` — rejected on garment anyway |
| I'm Alyssa Lau | Athleta | `athleta.gap.com` / `athleta.gapcanada.ca` — rejected on garment |
| GFF | Aerie | `ae.com/.../aerie/new-arrivals` — rejected, no leggings on the pixels |

Also worth recording for the coordinator: **GORNATION's provider category is “Clothing (Brand)” and
“Sports Instruction”, but 83 of its 84 units are hardware.** The category field is no guide here.

## Duplicates inside the slice

Several ad records share an identical card set. Grouped by card hashes:

- NVGTN: V18587=V18588 (both rejected); V18595=V18596 (both rejected); V18611=V18612 (both rejected);
  **V18598 = V18599 = V18601 = V18633** (one creative, four entries); **V18610 = V18613**.
- Fanka: **V13439 = V13440 = V13441** (one creative, three entries; V13441 points at the product page
  while the other two point at an advertorial).
- Rejected blocks with heavy duplication: Compression Socks World (3 carousel creatives across 34 records),
  GORNATION (12 groups), GFF (6 records = 1 creative), Gracemurrphy (7 = 1), I'm Alyssa Lau (3 = 1).

So the 37 entries represent **31 distinct creatives**, and the two long-running Fanka creatives account
for four of them. I kept every record as its own entry per the “keep everything” instruction, but the
coordinator should not count 37 independent references.

## Judgement calls I would like overruled if the verifier disagrees

1. **V11513 (GORNATION, 19).** The pixels show black high-rise leggings on the model, so it passes the
   garment test, but the ad is a storewide calisthenics-equipment-and-clothing sale. If the standard is
   “the ad must be selling leggings” rather than “leggings are the garment on the pixels”, this becomes
   a rejection and the slice's 19 count drops to 2. I kept it and set confidence to medium.
2. **V16535 (Zasuwa Sportswear, 06).** Only 3 of 9 cards show the legging set; the back half of the
   sequence is a faux-leather jacket. It passes on the lead-card limb of my rule. A stricter reviewer
   would reject it, and the slice would then carry no Zasuwa brand at all.
3. **The three folded-garment NVGTN carousels** (V18611/V18612, V18616, V18625). Rejected because the
   cut cannot be read from a folded pile or a pegged waistband crop. If the verifier is willing to infer
   leggings from NVGTN's range, V18611/V18612 in particular is a clean `SUMMER SALE / UP TO 70% OFF /
   48 HOURS ONLY` format-19 lockup and would be a useful 19 reference.
4. **V18610 / V18613 primary format.** I called 06 with an urgency tag. The four small captions
   (`wtf is full price` … `wtf is missing the sale`) are sale-flavoured, but there is no discount, code
   or deadline on the pixels, so I did not promote it to 19. A reviewer who weights the copy more
   heavily would call it 19, or 14 Combination.
5. **06 versus 08 on the NVGTN studio-with-a-location sets** (V18642 warehouse, V18643 roller shutter,
   V18637 theatre curtain). I used 06 where the location is only a backdrop and 08 where an activity or
   a lived scene is present. That line is defensible but not the only possible one.

## Claim handling

No entry carries a health, medical or drug-comparison claim, so `claim_warning` is `null` throughout.
No competitor review count, rating or customer total appears on any eligible creative's pixels in this
slice — the only such claims sit on the rejected Compression Socks World sock ads, and those are that
advertiser's own source claims, not verified facts and not claims Celeste may make.
