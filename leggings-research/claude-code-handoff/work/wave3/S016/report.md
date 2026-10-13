# Wave 3 - reviewer S016 report

Reviewed 2026-10-12. Package root: `leggings-research/claude-code-handoff`.
Output files: `work/wave3/S016/classifications.json`, `work/wave3/S016/report.md`.

## Counts

| | |
|---|---|
| Units assigned (`assignment.json`) | **295** |
| Units reviewed | **295** |
| Eligible (leggings) - full entries | **3** |
| Rejected (non-leggings / non-apparel) | **292** |
| Opened at full size | **18** |

The task text said "~294 visual units"; `assignment.json` actually contains 295. Every one of the 295
appears exactly once across `entries` + `rejections` (asserted in the build).

Media mix: 209 single image, 77 carousel-format records (73 with a derived filmstrip; the other 4 are
Curva records flagged `carousel` that carry a single still), 9 multi-image.

## Format counts, eligible units only

| Format | n | Units |
|---|---|---|
| 05 Product-focused hero | 2 | V16511, V16485 |
| 08 Lifestyle | 1 | V18818 |

**Not found in reviewed sample:** 01, 02, 03, 04, 06, 07, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19,
20, and every closing-funnel tag 21-28 - *over an eligible leggings garment*. See "Textbook formats
that failed on the garment" below: this slice contains clean 02, 03, 16, 25 and 13 constructions, but
all of them sit over shapewear, bras or supplements.

## Best candidates per format

**05 Product-focused hero**

- **V16511 - Miss Mary of Sweden - 374 recorded days, not live, started 2024-04-19 - longevity-based
  candidate.** One model seated against a white wall in full-length black leggings with a scalloped
  lace panel above the ankle; skin-tight waist-to-ankle, no fly, no belt loops, bare feet, zero
  on-image text. The leggings fill the lower two thirds of the frame. This is the cleanest hero
  construction in the slice and the only unit whose own copy names the garment ("...but also a maxi
  panty, tank top, nightie and leggings"). Confidence **high**.
- **V16485 - Miss Mary of Sweden - 393 recorded days, not live, started 2024-04-19 - longevity-based
  candidate.** Same Cool Sensation shoot: two models on a white studio cyclorama, foreground model in
  the cropped lace-hem leggings. No text, no badge, no offer. Confidence **medium** - the second
  model wears a bra and high-waist shorts, so the frame sells a collection; a reviewer who reads the
  bra as the advertised garment would reject it. Flagged for overrule below.

**08 Lifestyle**

- **V18818 - listed "OLIVIA", verified Velocity Activewear - 9 recorded days, live, started
  2026-10-03 - longevity-based candidate (short run; keep as a dated reserve, not a longevity pick).**
  Two models inside a working gym in full-length fold-over-waist leggings (burgundy and black) with
  matching sports bras. Cable machine, treadmills with lit screens, wall mirror and floor markings
  all read clearly, so the setting carries the ad. No on-image text. Confidence **medium**.

## Brand-verification catches

- **"OLIVIA" is not the product brand.** V18818's destination host is
  `velocityactivewear.com.au/collections/coming-soon`, and zooming the full-size file shows a
  reflective logo tab reading **VELO** on the underbust band of both sports bras. Recorded as
  **Velocity Activewear**; "OLIVIA" is a creator/affiliate page.
- **"pantea.fit" is an Alphalete affiliate.** V19530/V19531/V19532 all point at
  `alphaleteathletics.com`. Rejected anyway on the garment (bike shorts, sweatpants, wide-leg track
  pants), so no brand row is added.
- **"yiliph06" sells Zasuwa Sportswear jumpsuits.** Destination
  `zasuwasportswear.com/collections/jumpsuits`; the creative is a sheer bodystocking/catsuit with
  hosiery. Excluded garment class.
- **"Her Fashioned Life" is a Boston Proper partner** (`#BostonProperPartner` in the copy); the cards
  are Boston Proper dresses and a wide-leg jumpsuit.
- **"w_warunchai" is a GQ (Thailand) creator page** - GQ Cool Tech men's denim jacket and chinos.
- **"Motion Science" has nothing to do with movement apparel** - it is a motion-design course
  membership. Name-match only.
- **"Quick Lift USA" / "Sculpt Away Body Shaping" / "Move To Cascais" / "PeachyMe"** are automotive
  lifts, a med spa, a Portuguese residence-visa agency and an oral supplement respectively. All
  category or name coincidences.

## Textbook formats that failed on the garment - the "pixels decide" catch of this slice

These would each be a strong reference if the garment were eligible. Recorded as rejections, listed
here so the gap is visible rather than silently filled:

- **V6730 (Curva Shapewear) - a genuine iPhone Notes creative, format 02.** "5 reasons to try Curva"
  with the real Notes chrome, circle checkboxes and underlined links. Opened at full size: **no
  garment appears anywhere on the image**, and the brand sells bodysuits and mid-thigh shaping
  shorts. Rejected.
- **V16400 (Miss Mary) - a 6-card "Our premium materials" carousel, format 03.** Cotton / Spacer /
  Merino Wool / WinCool named as composition with a paragraph each. Every garment shown is a bra, a
  nightdress or a top.
- **V6748 / V6749 / V6750 (Curva) - clean US-vs-THEM format 16 comparisons** with aligned
  green-tick / red-cross feature rows. Over shapewear bodysuits.
- **V6732 / V6737 (Curva) - a 7-card MYTH/FACT carousel** (value-education style, with a fake
  "BREAKING NEWS" search card as the last frame). Over bodysuits and bike shorts.
- **V6731 / V6733 / V6745 / V6755 / V6772 / V6773 (Curva) - 8-card before/after sequences (format 25)
  ending on a `5-star Over 5000+ Happy Women` lockup (format 13).** The aggregate-proof bar is exactly
  the construction wave 3 wants - and it is over a shapewear bodysuit and mid-thigh shorts.
- **V6766 (Curva) - headline and on-image strap line both say "ACTIVEWEAR THAT TURNS HEADS".** At
  full size the garment is a red scrunch **bike short**, hem well above the knee. Rejected.
- **V20608 / V20623 (PeachyMe) - black leggings are visibly worn in both.** The product being sold is
  a capsule bottle ("natural BBL" supplement), so these are not apparel creatives at all.

## Judgement calls I want overruled if the verifier disagrees

1. **V16485 eligibility.** The cropped lace-hem leggings are unmistakable and occupy the lower-left
   third, but the creative sells a bra-plus-leggings collection and the standing model is in a bra and
   shorts. If the panel's rule is "the advertised garment must be the leggings", drop this one and
   keep only V16511 from Miss Mary.
2. **V18818 format.** I called it 08 Lifestyle because the gym reads as a real setting and the brief
   says a real-life setting outranks 05. There is, however, no activity and the pose is a frontal
   lookbook pose with the product filling the lower half - 05 is defensible. Format only; eligibility
   is not in doubt.
3. **V18818 longevity.** 9 recorded days and live. It is the only eligible unit here from an actual
   activewear brand, but it is not a longevity pick. Treat as a dated reserve with its real dates.
4. **V16503 / V16533 (Miss Mary bra carousels).** Card 2 of each shows the same model in opaque black
   bottoms cropped at upper thigh. They could be the same Cool Sensation leggings. I rejected both
   because the bra is plainly the advertised garment and the bottoms are not identifiable from the
   pixels. Opened both strips at full size before deciding.

## Evidence language

`days` and `live` are the provider's recorded run duration and status only - never spend, ROAS,
purchases or profit. Every entry carries `evidence_label: "longevity-based candidate"`. Any review
count, rating or customer total seen inside a competitor creative (e.g. Curva's "Over 5000+ Happy
Women", PeachyMe's "100,000+ women joined - 5.0 star average - 18K+ reviews") is **that advertiser's
own source claim**, not a verified fact and never a claim Celeste may make. No `claim_warning` is set
on any of the three entries - none of them makes a health, medical or drug-comparison claim. The
PeachyMe units are saturated with such claims ("Natural BBL in 30 days", "supports hormone balance",
before/after body transformations) but they are rejections, not references.

## Incident note

My scratchpad build script was overwritten mid-session by a concurrent reviewer's script (slice
**S020**), and I executed it once before noticing. That run wrote `work/wave3/S020/classifications.json`
with S020's own intended content - it did not touch S016 and did not corrupt anything, but S020's
reviewer should confirm that file is theirs. I re-wrote my own script under
`scratchpad/s016/build_s016.py`, verified the slice constant and destination path before running, and
asserted the output path contains `S016`. No other agent's folder was written from this session after
that point.

## Method notes

- Read all 15 contact sheets tile by tile (20 tiles each, sheet 15 has 15).
- Built local montages of all 73 carousel filmstrips to triage every card sequence, then opened 15
  individual strips / stills at full resolution where the call turned on a hemline, a logo or a badge.
- Zoomed the V18818 full-resolution file to read the sports-bra logo tabs for brand verification.
- No network calls, no downloads, no image generation. All review aids were produced locally from
  files already in the package and written only to the session scratchpad.
