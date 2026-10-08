# Black colorway — recreate Dawn Brown layout

Product: UltraSculpt™ High-Rise Pocket Legging (ID 7990595289139)
URL: https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95

**Goal:** the Black colorway gallery should be shot-for-shot identical to the Dawn Brown
gallery — same pose, same crop, same overlay text, same arrows — with the ONLY difference
being the legging fabric colour.

## Canvas (identical across all 8)

| Property | Value |
|---|---|
| Dimensions | 2414 × 2800 px (portrait, ratio 0.862) |
| Background | flat studio grey `#D7DBDE` (sampled; `#D8DCDF` in places) |
| Colour mode | RGB, no alpha |
| Format | 1–4 JPG, 5–8 PNG (match the source) |

## Fabric colour targets

| Zone | Dawn Brown (source) | Black (target) |
|---|---|---|
| Highlight / waistband top | `#8A7D6D` | `#3A3A3A` |
| Mid-tone body | `#786A5D` | `#202020` |
| Shadow / under-leg | `#6D5F54` | `#0E0E0E` |
| Seam topstitching | ~1 stop lighter than body | `#2E2E2E` (must stay visible) |

The Black colorway is a **matte, non-reflective** athletic nylon/spandex — no sheen, no
blue or brown cast, neutral neutral.

## Shot list — Dawn Brown source → what the Black version must reproduce

| # | File | Composition | Overlay text (verbatim) | Graphics |
|---|---|---|---|---|
| 01 | `01_Dawn_Brown.jpg` | Two-column infographic. LEFT: two white-bordered inset thumbnails (side hip/pocket crop top, rear glute crop bottom) with headline blocks under each, thin grey rule between. RIGHT: full side-view walking model, cropped at bust, cream/white chunky sneakers. | **Flat Tummy Effect** / "Stay-put, all-day comfort" · **Shape & Support** / "Confidence in every move" | White double-chevron arrow + curved sweep at the waist |
| 02 | `02_Dawn_Brown.jpg` | Tight crop, waist to mid-thigh, 3/4 front. Both hands relaxed at sides. | **A Slimming Look** (white, 2 lines, right of centre) | 2 white cinching arrows left + 2 right, curved tails wrapping the waistband |
| 03 | `03_Dawn_Brown.jpg` | Seated floor yoga pose — one leg extended, hand gripping the foot, torso twisted. Matching tonal sports bra. | **No Roll, No Slip** (white, 2 lines, lower right) | Single white curved arrow sweeping up along the waistband |
| 04 | `04_Dawn_Brown.jpg` | Extreme close crop of hip/pocket. Hand pinching and pulling the fabric away from the body to show stretch. | **1.5x** (large) / **Stretchier** (small, under) | None |
| 05 | `05_Dawn_Brown.png` | Rear close-up — waistband, yoke seam, glute curve, both arms down in frame. | *(none)* | None |
| 06 | `06_Dawn_Brown.png` | Side close-up — hand inserted into the side pocket, phone outline visible through the fabric. | *(none)* | None |
| 07 | `07_Dawn_Brown.png` | Full rear standing view, cropped at bust, cream sneakers. | *(none)* | None |
| 08 | `08_Dawn_Brown.png` | Full 3/4 front-side view, cropped at bust, hand resting in side pocket, cream sneakers. | *(none)* | None |

## ⚠ Known defects in the source — fix, do not reproduce

1. **Competitor logo.** Dawn Brown `05` and `07` carry a small circular bird mark on the
   waistband. The current live Black `05` carries the same mark, and Black `07` carries it
   on the sports bra. This is the Halara mark, not ours. Every recreated Black frame must
   have a **clean waistband** — remove the mark, or stamp the Celeste omega in its place.
   Do not let the generator trace it back in.
2. **Seam loss.** Black-on-black kills the pocket outline, the waistband yoke seam and the
   inseam topstitching — which is the entire selling point of frames 04/05/06. Keep the
   stitch lines at `#2E2E2E` against a `#202020` body so the construction still reads.
3. **Highlight blowout.** Do not let the glute/thigh highlight go grey-silver. Max
   highlight is `#3A3A3A`.

## Acceptance check

- [ ] 8 files, each 2414 × 2800
- [ ] Background within ±3 of `#D7DBDE`
- [ ] Overlay text matches the table above character-for-character, same font, same position
- [ ] Model, skin tone, nails, sneakers, sports bra unchanged from the Dawn Brown frame
- [ ] Pocket seam + waistband yoke seam visible in 01, 02, 04, 05, 06, 08
- [ ] Zero competitor logos anywhere in the set
