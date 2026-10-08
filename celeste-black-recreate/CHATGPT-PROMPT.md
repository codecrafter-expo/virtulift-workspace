# ChatGPT recolour prompts — Dawn Brown → Black

Two parts:
- **Part A** — the operator prompt you give the Claude Chrome extension (it drives chatgpt.com).
- **Part B** — the image prompts the extension pastes into ChatGPT, one per frame.

---

# PART A — Operator prompt for the Claude Chrome extension

> Paste this into the Claude Chrome extension with the `refs-dawn-brown` folder open.

```
Open a new chat at chatgpt.com and run 8 image edits, one per message. Do not batch them —
one reference image and one prompt per message, wait for the render before moving on.

Source folder:  C:\Users\keita\OneDrive\Desktop\celeste-black-recreate\refs-dawn-brown
Output folder:  C:\Users\keita\OneDrive\Desktop\celeste-black-recreate\output-black

For each of the 8 files in order (01 … 08):
  1. Attach that one file as the reference image.
  2. Paste the matching prompt from PART B (the shared BASE block + that frame's ADDENDUM).
  3. Wait for the image to finish rendering.
  4. Open the result at full resolution before saving — the inline thumbnail is a
     downscaled proxy. Click through to the full-size asset and save THAT.
  5. Save as output-black\NN_Black.png using the same NN as the source.
  6. Dedupe by the ?id query param on the asset URL — ChatGPT reuses filenames across
     renders and you will silently overwrite a good frame with a retry otherwise.
  7. If Chrome blocks the download, re-trigger the save from a direct user gesture on the
     image rather than from the context menu.

Before saving each frame, check it against these four gates and regenerate (same prompt,
"try again") rather than accepting a near-miss:
  - Canvas is still 2414 x 2800 and nothing was cropped, zoomed or re-framed.
  - Every word of overlay text is present, spelled correctly, in the same position.
  - The pocket seam and waistband yoke seam are still visible against the black.
  - There is NO logo of any kind on the waistband or the sports bra.

After all 8 are saved, list which frames needed a retry and why. Do not upload anything to
Shopify — this run is local only.
```

---

# PART B — Image prompts

## BASE block (prepend to every frame)

```
Recolour the leggings in this product photo from warm taupe-brown to black. This is a
colourway swap for the same garment — treat it as a retouch, not a new photograph.

KEEP IDENTICAL — do not redraw, reinterpret or re-pose any of this:
- The model: same body, same pose, same hands and finger positions, same skin tone, same
  nail colour, same hair.
- The framing: same crop, same camera angle, same scale. Output 2414 x 2800 pixels. Do not
  zoom, pan, extend or letterbox the frame.
- The background: flat studio grey #D7DBDE, same soft gradient and same floor shadow.
- Everything that is not the leggings: the sports bra, the cream/off-white sneakers, and
  any white graphic overlays — all unchanged.
- The garment construction: the high-rise waistband, the curved yoke seam under the
  waistband, the side pocket outline, the inseam and the flatlock topstitching all stay in
  exactly the same place with exactly the same shape.

CHANGE ONLY the fabric colour of the leggings:
- Mid-tone body: #202020
- Highlight on the waistband top, the glute curve and the thigh front: no brighter than
  #3A3A3A
- Shadow under the leg, behind the knee and in the fabric folds: #0E0E0E
- Topstitching and seam lines: #2E2E2E, one stop lighter than the body so the
  construction still reads against the black
- Matte athletic nylon/spandex. No sheen, no gloss, no highlight blowout, no blue cast,
  no brown or warm cast left anywhere. Neutral black.

The light direction, the fold geometry and the shading pattern must match the reference
exactly — only the hue and luminance of the fabric change.

CRITICAL: the waistband must be completely plain. Do not add, invent, keep or trace any
logo, emblem, bird mark, swoosh, monogram, brand name or printed label anywhere on the
garment or on the sports bra. Clean fabric only.

Do not add a watermark, a border, a caption or any text that is not specified below.
```

## Frame addenda

### 01 — Infographic, two-column
```
ADDENDUM — frame 01.
This is a composed infographic, not a single photograph. Preserve the whole layout:
- Left column: two white-bordered inset thumbnails (upper = side hip and pocket crop,
  lower = rear glute crop), each with a headline block beneath it and a thin grey
  horizontal rule separating the two blocks.
- Right: the full side-view walking model, cropped at the bust, cream chunky sneakers.
- Keep the white double-chevron arrow and its curved sweep at the waist, white, same place.
Reproduce this text exactly, same typeface, weight, size and position:
  "Flat Tummy Effect"  /  "Stay-put, all-day comfort"
  "Shape & Support"    /  "Confidence in every move"
Headlines in dark charcoal bold, subheads in lighter grey regular, left-aligned.
Recolour the leggings in the main shot AND inside both inset thumbnails.
```

### 02 — Waist crop, cinching arrows
```
ADDENDUM — frame 02.
Tight crop, waist to mid-thigh, three-quarter front, both hands relaxed at the sides.
Keep all four white cinching arrows — two entering from the left, two from the right —
with their curved tails wrapping around the waistband. Same shape, same weight, same place.
Reproduce this text exactly, white, two lines, right of centre over the hip:
  "A Slimming"
  "Look"
```

### 03 — Seated yoga pose
```
ADDENDUM — frame 03.
Seated floor pose: one leg extended upward, hand gripping the foot, torso twisted. The
sports bra in this frame is TONAL — it matches the leggings, so recolour the bra to the
same black as the leggings in this frame only.
Keep the single white curved arrow sweeping up along the waistband.
Reproduce this text exactly, white, two lines, lower right:
  "No Roll,"
  "No Slip"
```

### 04 — Stretch pinch
```
ADDENDUM — frame 04.
Extreme close crop on the hip and pocket. A hand pinches the fabric and pulls it away from
the body. Keep the stretched fabric tent and its cast shadow exactly as they are — the
pulled area is the lightest part of the garment but still must not exceed #3A3A3A.
The pocket opening seam and the curved side seam must stay clearly visible.
Reproduce this text exactly, white, left-aligned, two lines:
  "1.5x"       (large, bold)
  "Stretchier" (smaller, regular, directly beneath)
```

### 05 — Rear close-up
```
ADDENDUM — frame 05.
Rear close-up: waistband, curved yoke seam, glute curve, both arms down in frame. No text,
no arrows, no graphics of any kind.
The reference has a small circular logo mark on the waistband — REMOVE IT. Leave smooth,
unbroken black fabric there.
This frame exists to show the yoke seam and the pocket seam, so keep both at #2E2E2E
against the #202020 body. Do not let them disappear.
```

### 06 — Pocket in use
```
ADDENDUM — frame 06.
Side close-up with a hand inserted into the side pocket. Keep the faint phone outline
pressing through the fabric and the pocket opening seam. No text, no arrows.
The pocket outline and the waistband yoke seam are the subject of this frame — keep them
clearly readable against the black.
```

### 07 — Full rear
```
ADDENDUM — frame 07.
Full rear standing view, cropped at the bust, cream sneakers. No text, no arrows.
The reference has a small circular logo mark on the waistband — REMOVE IT. Plain waistband.
Keep the full-length leg seam and the ankle hem visible.
```

### 08 — Full three-quarter front
```
ADDENDUM — frame 08.
Full three-quarter front-side view, cropped at the bust, one hand resting in the side
pocket, cream sneakers. No text, no arrows.
Keep the waistband yoke seam, the pocket outline and the ankle hem readable.
```

---

## Retry prompts

If a render misses, reply in the same ChatGPT thread rather than starting over:

| Failure | Reply |
|---|---|
| Seams vanished | `The seams are lost. Regenerate with the topstitching and pocket outline at #2E2E2E against a #202020 body so the construction is clearly visible.` |
| Too grey / washed | `Too light. The body of the fabric should be #202020 with highlights capped at #3A3A3A. Darken and remove the grey cast.` |
| Warm cast left | `There is still a brown cast in the shadows. Make the black fully neutral — no warm or blue tint.` |
| Logo came back | `Remove the logo from the waistband. The fabric there must be completely plain with no mark, emblem or label.` |
| Text wrong | `The overlay text changed. Reproduce it exactly as: "<text>" — same wording, same position, same typeface.` |
| Re-framed | `You changed the crop. Keep the identical framing and output 2414 x 2800. Do not zoom or re-pose.` |

---

## Note on the method

ChatGPT regenerates rather than edits, so each frame will drift slightly in the model, the
hands and the seam geometry even with the prompt above. If any frame comes back close but
not clean, a masked recolour of the Dawn Brown pixels (desaturate + luminance remap on the
garment only) gives a pixel-exact layout match, since the background, model and shoes are
already identical between the two colourways. Say the word and I'll build that pass.
