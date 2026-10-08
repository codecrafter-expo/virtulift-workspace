# ChatGPT recolour prompts — Carbon → Black (Sculpt Scrunch Pocket Legging)

Same flow that worked for the UltraSculpt Pocket Legging. Two parts:
- **Part A** — operator prompt for the Claude Chrome extension.
- **Part B** — the prompts pasted into ChatGPT, one per frame.

Source colourway is **Carbon**, a dark slate-navy. It is already dark, so the
main job is killing the blue cast, not darkening.

---

# PART A — Operator prompt for the Claude Chrome extension

```
Open a new chat at chatgpt.com and run 8 image edits, one per message. Do not
batch them -- one reference image and one prompt per message, wait for the
render before moving on.

Source folder:  C:\Users\keita\OneDrive\Desktop\celeste-black-recreate\B-refs-carbon
Output folder:  C:\Users\keita\OneDrive\Desktop\celeste-black-recreate\B-output-black

For each of the 8 files in order (01 ... 08):
  1. Attach that one file as the reference image.
  2. Paste the matching prompt from PART B (the shared BASE block + that
     frame's ADDENDUM).
  3. Wait for the image to finish rendering.
  4. Open the result at full resolution before saving -- the inline thumbnail
     is a downscaled proxy. Click through to the full-size asset and save THAT.
  5. Save as B-output-black\NN_Black.png using the same NN as the source.
  6. Dedupe by the ?id query param on the asset URL -- ChatGPT reuses
     filenames across renders and you will silently overwrite a good frame
     with a retry otherwise.
  7. If Chrome blocks the download, re-trigger the save from a direct user
     gesture on the image rather than from the context menu.

Check each frame against these gates before saving, and regenerate rather than
accepting a near-miss:
  - Nothing was cropped, zoomed or re-framed.
  - The fabric is NEUTRAL black -- no navy or blue left anywhere.
  - The ruched / scrunch gathers on the seat are still clearly visible.
  - Every word of overlay text is present and correctly spelled.
  - No logo on the waistband, and no "Halara" anywhere.

Frame 06 is a spec panel containing a size table. Do not accept a render where
any number in that table differs from the source. If the numbers drift after
two attempts, stop and report it rather than saving.

After all 8 are saved, list which frames needed a retry and why. Do not upload
anything to Shopify -- this run is local only.
```

---

# PART B — Image prompts

## BASE block (prepend to every frame)

```
Recolour the leggings in this product photo from dark slate-navy to neutral
black. This is a colourway swap for the same garment -- treat it as a retouch,
not a new photograph.

KEEP IDENTICAL -- do not redraw, reinterpret or re-pose any of this:
- The model: same body, same pose, same hands and finger positions, same skin
  tone, same nail colour, same hair.
- The framing: same crop, same camera angle, same scale. Do not zoom, pan,
  extend or letterbox the frame.
- The background: flat studio grey #D8DCDF, same soft gradient and floor shadow.
- Everything that is not the leggings: the sports bra, the cream/off-white
  sneakers, and any white graphic overlays -- all unchanged.
- The garment construction: the high-rise waistband, the curved yoke seam, the
  RUCHED / SCRUNCH GATHERED PANEL across the seat, the side pocket outline, the
  inseam and the flatlock topstitching all stay in exactly the same place with
  exactly the same shape.

CHANGE ONLY the fabric colour of the leggings:
- Mid-tone body: #262626
- Waistband and shaded areas: #202020
- Deep folds: #101010
- Topstitching and seam lines: #323232, one stop lighter than the body so the
  construction still reads
- Matte athletic nylon/spandex. No sheen, no gloss, no highlight blowout.

CRITICAL -- NEUTRAL BLACK: the source is a dark BLUE-leaning slate. Remove the
blue entirely. In the output the red, green and blue values of the fabric must
be equal. Any remaining navy or charcoal-blue cast is a failure.

CRITICAL -- KEEP THE SCRUNCH: this garment has gathered, ruched fabric across
the centre of the seat. Black hides gathers. The ruching must stay clearly
visible as distinct fabric folds -- do not smooth the seat into a flat panel.

The light direction, the fold geometry and the shading pattern must match the
reference exactly -- only the hue and luminance of the fabric change.

CRITICAL: the waistband must be completely plain. Do not add, invent, keep or
trace any logo, emblem, bird mark, swoosh, monogram, brand name or printed
label anywhere on the garment or the sports bra.

Do not add a watermark, a border, a caption or any text not specified below.
```

## Frame addenda

### 01 — Infographic, two-column
```
ADDENDUM -- frame 01.
Composed infographic, not a single photograph. Preserve the whole layout:
- Left column: one white-bordered inset thumbnail (rear glute crop) above a
  headline block, with a thin grey horizontal rule beneath it.
- Right: the side-view walking model, cropped at the bust, cream sneakers.
- Keep the white arrow sweep at the waist, white, same place.
Reproduce this text exactly, same typeface, weight, size and position:
  "Flat Tummy Effect"
  "Stay-put, all-day comfort"
Headline in dark charcoal bold, subhead in lighter grey regular, left-aligned.
Recolour the leggings in the main shot AND inside the inset thumbnail.
```

### 02 — Full front
```
ADDENDUM -- frame 02.
Full front standing view, cropped at the bust, cream sneakers.
No text, no arrows. Keep the full-length leg seam and the ankle hem visible.
```

### 03 — Waist crop, cinching arrows
```
ADDENDUM -- frame 03.
Waist-to-mid-thigh crop, three-quarter front, both hands relaxed at the sides.
Keep all white cinching arrows entering from the left with their curved tails
wrapping the waistband. Same shape, same weight, same place.
Reproduce this text exactly, white, two lines:
  "A Slimming"
  "Look"
```

### 04 — Seated pose
```
ADDENDUM -- frame 04.
Seated floor pose: one leg extended, hand gripping the foot, torso twisted.
The sports bra here is TONAL -- recolour it to the same black as the leggings
in this frame only.
Keep the white curved arrow sweeping along the waistband.
Reproduce this text exactly, white, two lines:
  "No roll,"
  "No slip"
```

### 05 — Lift effect  (NOTE: 2240 x 2800, not 2414)
```
ADDENDUM -- frame 05.
This frame is 2240 x 2800 -- narrower than the others. Keep that aspect ratio.
Rear glute close-up, hand resting at the lower back.
Keep the dashed outline overlay that traces the lift curve and the solid arc
beneath it -- same line weight, same dash pattern, same position, white.
Reproduce this text exactly, white, two lines:
  "Over 1/2-Inch"   (render as the fraction glyph, exactly as in the source)
  "Lift Effect"
This is the frame that sells the scrunch. The ruched gathers across the seat
must read clearly against the black -- if they flatten, the render has failed.
```

### 06 — Spec + size panel  (HANDLE WITH CARE)
```
ADDENDUM -- frame 06.
Split layout. LEFT: the model, rear view, leggings recoloured to black.
RIGHT: a WHITE spec card -- leave the card white, do not darken it.

Reproduce the card exactly, with ONE change: replace the brand name.

  Heading, two lines:
    "Curve-Hugging,"
    "Celeste L'Amour UltraSculpt(TM) Fabric"
       ^^ the source reads "Halara UltraSculpt(TM) Fabric".
          Replace "Halara" with "Celeste L'Amour". Keep the trademark symbol.
          The word "Halara" must not appear anywhere in the output.

  Body, two lines:
    "Highlight your curves with our"
    "contour - sculpting fabric."

  Four icon rows, same line-art icons, same order:
    Breathable
    Moisture-wicking
    Soft and sleek
    Compression for shaping

  Then the green size matrix. Reproduce EVERY number and letter exactly as in
  the source -- the column headers, the row headers, each XS/S/M/L/XL cell,
  each "/" where a size is unavailable, the green shading levels, and the
  "Try the plus-size option" cell. These are body measurements. If any digit
  changes, the frame is wrong and must be regenerated.
```

### 07 — Pocket in use
```
ADDENDUM -- frame 07.
Side close-up with a hand inserted into the side pocket. No text, no arrows.
The pocket opening seam and the waistband yoke seam are the subject of this
frame -- keep them clearly readable against the black.
```

### 08 — Hip / rear close crop
```
ADDENDUM -- frame 08.
Close crop of the hip and waist, three-quarter rear. No text, no arrows.
Keep the scrunch gathers, the yoke seam and the pocket outline readable.
```

---

## Retry prompts

Reply in the same ChatGPT thread rather than starting over:

| Failure | Reply |
|---|---|
| Still navy | `There is still a blue cast. Make the fabric fully neutral black -- the red, green and blue values must be equal. No navy, no charcoal-blue.` |
| Scrunch flattened | `The ruched gathers on the seat have smoothed out. Regenerate keeping the scrunch folds clearly visible as distinct fabric gathers against the black.` |
| Seams vanished | `The seams are lost. Regenerate with the topstitching and pocket outline at #323232 against a #262626 body so the construction is clearly visible.` |
| Logo returned | `Remove the logo from the waistband. The fabric there must be completely plain with no mark, emblem or label.` |
| "Halara" present | `The card still says "Halara". It must read "Celeste L'Amour UltraSculpt(TM) Fabric". The word "Halara" must not appear anywhere.` |
| Size numbers drifted | `A number in the size table changed. Reproduce the table exactly as in the reference image -- every measurement range and every size letter.` |
| Re-framed | `You changed the crop. Keep the identical framing and do not zoom or re-pose.` |

---

## Notes

- **Different garment.** This is the scrunch legging (`hl-socinched-*`), not the
  UltraSculpt High-Rise Pocket Legging. Do not reuse that product's frames here.
- **Resolution.** ChatGPT returns roughly 1164 x 1351. That is what went live on
  the other product and it reads fine on the PDP. Upload the raw downloads --
  do not post-process them.
- **Frame 06 may be better rebuilt than regenerated.** It is mostly a white card
  of text and a data table. If two attempts drift the numbers, compose it
  directly from the canonical size source instead.
