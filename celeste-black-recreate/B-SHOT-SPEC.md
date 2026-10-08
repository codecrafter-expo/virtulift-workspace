# Product B — Black colorway, recreate the Carbon layout

Product: **Sculpt Scrunch Pocket Legging** (ID 7988997128243)
URL: https://celestelamour.com/products/lamour-ultrasculpt-high-waisted-scrunch-butt-lifting-tummy-control-pocket-shaping-training-leggings

**This is a different garment from the UltraSculpt High-Rise Pocket Legging.**
SKU prefix `hl-socinched-*`. It has a **ruched / scrunch centre seat panel** — the
other product does not. Do not reuse that product's images here.

**Goal:** Black becomes a shot-for-shot match of Carbon — same pose, same crop,
same overlays — with only the fabric colour changing.

## Current state

| | Frames | Notes |
|---|---|---|
| Carbon (reference) | 8 | 4 carry infographic overlays, 1 is a spec/size panel |
| Black (live now) | **7** | plain product shots only, no overlays, missing a frame |

Black is already first in the colour order and first in the gallery (set 1 Oct).

## Canvas

| Property | Value |
|---|---|
| Dimensions | 2414 × 2800 — **except frame 05, which is 2240 × 2800** |
| Background | flat studio grey `#D8DCDF` |
| Format | match the source per frame (see table) |

## Fabric colour targets

| Zone | Carbon (source) | Black (target) |
|---|---|---|
| Mid-tone body | `#2F3742` | `#262626` |
| Waistband / shadow | `#272E38` | `#202020` |
| Deep fold | darker navy | `#101010` |
| Topstitching | ~1 stop lighter | `#323232` (must stay visible) |

Carbon is a **dark slate-navy** — it is already dark, so the luminance shift is
small. The real job is **removing the blue cast**: target is fully neutral black,
R = G = B. A render that still reads navy has failed.

## Shot list

| # | File | Composition | Overlay text (verbatim) | Graphics |
|---|---|---|---|---|
| 01 | `01_Carbon.jpg` | Two-column. LEFT: one white-bordered inset (rear glute crop) over a headline block, thin grey rule beneath. RIGHT: side-view walking model, cream sneakers. | **Flat Tummy Effect** / "Stay-put, all-day comfort" | White arrow sweep at the waist |
| 02 | `02_Carbon.png` | Full front standing, cropped at bust, cream sneakers. | *(none)* | None |
| 03 | `03_Carbon.jpg` | Waist-to-thigh crop, 3/4 front, hands relaxed. | **A Slimming Look** | 3 white cinching arrows left + curved tails |
| 04 | `04_Carbon.jpg` | Seated floor pose, one leg extended, hand gripping foot. | **No roll, No slip** | White curved arrow along the waistband |
| 05 | `05_Carbon.jpg` **2240×2800** | Rear glute close-up, hand at lower back. | **Over ½-Inch** / **Lift Effect** | Dashed outline overlay tracing the lift curve + solid arc |
| 06 | `06_Carbon.jpg` | Split panel. LEFT: model rear view. RIGHT: **white spec card** — heading, body line, 4 icon rows, and a green size-matrix table. | see **Frame 06** below | Line icons, green table |
| 07 | `07_Carbon.png` | Side close-up, hand in the side pocket. | *(none)* | None |
| 08 | `08_Carbon.png` | Hip/waist close crop, 3/4 rear. | *(none)* | None |

## Frame 06 — the spec panel

Current text, exactly as it appears live:

```
Curve-Hugging,
Halara UltraSculpt™ Fabric          <-- COMPETITOR BRAND, MUST BE REPLACED

Highlight your curves with our
contour - sculpting fabric.

  [icon]  Breathable
  [icon]  Moisture-wicking
  [icon]  Soft and sleek
  [icon]  Compression for shaping

  [green size matrix: waist cm columns 65-67.5 / 68.5-71 / 72.5-77.5 /
   78.5-85 / 86.5-93 against hip cm rows 89-91.5 / 93-95 / 96.5-101.5 /
   103-109 / 110.5-117 / 119-128, cells XS/S/M/L/XL, "/" where unavailable,
   and "Try the plus-size option" in the last cell]
```

Required changes:
1. **"Halara UltraSculpt™ Fabric" → "Celeste L'Amour UltraSculpt™ Fabric".**
   This is competitor branding currently live on the PDP.
2. The size matrix is **measurement data, not decoration**. Do not let a
   generator redraw it — the numbers will drift. Reproduce it exactly, or
   rebuild this frame from the canonical size source rather than from the image.

## ⚠ Before publishing

1. **Halara wordmark** on frame 06 — fix as above.
2. **Waistband logo** — the Carbon frames carry a small circular mark. Every
   recreated Black frame must have a clean waistband, or the Celeste omega.
3. **Scrunch must survive.** The ruched centre seat panel is this product's
   whole proposition. Black hides gathers — if the scrunch flattens out in
   frames 05, 06 or 08, the render has failed.
4. **Black has 7 frames, Carbon has 8.** The output set is 8.

## Acceptance check

- [ ] 8 files; 7 at 2414 × 2800, frame 05 at 2240 × 2800
- [ ] Background within ±3 of `#D8DCDF`
- [ ] Fabric fully neutral (R = G = B), no navy cast anywhere
- [ ] Scrunch gathers clearly visible in 05, 06, 08
- [ ] Overlay text matches the tables above character-for-character
- [ ] Frame 06 reads "Celeste L'Amour", not "Halara"; size numbers unchanged
- [ ] Zero competitor logos or wordmarks anywhere in the set
