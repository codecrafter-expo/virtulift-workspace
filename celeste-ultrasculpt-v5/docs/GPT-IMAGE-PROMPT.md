# Recolouring the missing V5 colourways — prompt to paste into GPT

Two colourways on V5 carry photographs of the wrong colour, because the option values were
renamed to match the supplier rather than re-shot:

| Celeste colourway | Frames to make | Base set to recolour from | Target |
|---|---|---|---|
| **Midnight Navy** | 8 | the old **Volcanic Ash** frames (grey) | supplier **Navy** `#1B2A41` |
| **Army Olive** | 8 | the old **Grass Grey Green** frames (sage) | supplier **Army Green** `#4B5320` |

Both base sets are already on the product and are pixel-aligned with every other
colourway — the whole library is one shoot, recoloured. So this is a recolour job, not a
generation job: nothing about the garment, the model or the frame may move.

Also worth a look, not a rebuild: **Evening Red** `#5E2129` already has 10 frames. Check
them against the supplier's Wine before shipping; if they read as a bright red rather than
a wine, add it as a third colourway below.

The page shows **8 frames per colourway** (`sq_gallery_max: 8`), so 8 is what to make. All
sources are **1254 × 1254 PNG**.

## Frame list

Use the matching frame from the base colourway for each. The alt text is how the gallery
filters by colour, so the output naming has to follow it exactly.

| # | Frame | Output alt text (Midnight Navy) |
|---|---|---|
| 1 | The legging (hero) | `Midnight Navy - The legging` |
| 2 | A Slimming Look | `Midnight Navy - A Slimming Look` |
| 3 | Flat tummy and support | `Midnight Navy - Flat tummy and support` |
| 4 | No roll, no slip | `Midnight Navy - No roll, no slip` |
| 5 | Product photo 2 | `Midnight Navy - Product photo 2` |
| 6 | Product photo 3 | `Midnight Navy - Product photo 3` |
| 7 | Product photo 4 | `Midnight Navy - Product photo 4` |
| 8 | Product photo 5 | `Midnight Navy - Product photo 5` |

Same list for Army Olive with the name swapped.

---

## The prompt

Paste this once per colourway, attaching the 8 base frames for that colourway. Replace the
two bracketed values and nothing else.

> You are recolouring product photographs of one pair of women's high-waisted leggings. I
> am attaching 8 photographs of the same garment in a single colour. Return 8 images, one
> for each attachment, in the same order.
>
> **The only thing you may change is the colour of the leggings themselves.**
>
> Recolour the leggings to **[Midnight Navy, a deep desaturated navy, hex #1B2A41]**. Match
> that hex at the garment's mid-tone — the flat, evenly-lit area on the front of the thigh.
> Do not match it in the shadows or the highlights; those must stay darker and lighter than
> the mid-tone by the same amount they do now.
>
> Hold all of this exactly as it is in the source:
>
> - the model, her pose, her skin, her hair, her hands and her shoes
> - the garment's shape, seams, waistband panels, stitching and pocket openings
> - every fold, crease and wrinkle, in the same place
> - the shading and the specular sheen across the fabric — the fabric must still read as
>   the same slightly lustrous four-way-stretch knit, not as matte cotton
> - the background, the floor, the lighting and the drop shadow under the model
> - the framing, the crop, the subject's size and position in the frame
> - the image size: 1254 × 1254 pixels, square, PNG
>
> Do not restyle, retouch, smooth, beautify, relight or reframe anything. Do not change the
> model's body. Do not add, remove or redraw any logo, label, tag or text. Do not add a
> watermark. Do not sharpen or upscale. Do not crop or pad.
>
> The colour must be uniform across all 8 images — the same garment colour in every frame,
> so they can sit next to each other in one gallery without one looking like a different
> product. Work out the colour once and apply it consistently.
>
> If an attachment shows a detail crop where the leggings fill most of the frame, recolour
> it the same way; do not treat it as a different garment.
>
> Return the 8 images with no commentary.

---

## Checking the result before it goes on the product

Four things, in this order. The third is the one that catches the usual failure.

1. **Geometry.** Flip between the source and the render at full size. Any fold that moved,
   any seam that softened, any change to the model — reject the frame. A recolour that
   redraws the garment makes the colourways stop being pixel-aligned, and the gallery
   relies on that.

2. **Logos.** Zero tolerance, per the standing rule: check every frame for a logo that the
   recolour has resurrected or invented, at the waistband and the hem especially. A
   detector reporting clean is not evidence — look at the frames.

3. **Colour, measured away from shadow.** Sample a patch on the flat front of the thigh,
   not a median over the whole garment — the garment median is shadow-weighted and will
   read far too dark, which is how a correct render gets rejected and a wrong one passed.
   Compare **hue** and **saturation** against the target separately from **lightness**:
   hue within a few degrees is the thing that matters, lightness will legitimately differ
   between frames because the lighting does.

4. **As a set.** Put all 8 side by side at thumbnail size. If one frame reads as a
   different colour from the rest, redo that frame alone against the others, not the whole
   set.

Ship the renders as they come out. Do not upscale them — it has previously made the result
visibly worse and brought back a logo that had been removed.

## Putting them on the product

The two base colourways' media is still on product `8034505982003` with the new alt text
already applied, so the gallery filter works today — it is just showing the old colour.
Replace frame by frame, keeping the alt text identical, and the page needs no change.

Target product: `ultrasculpt-high-waisted-tummy-control-leggings-v5-0`
Swatch hexes are on the product at `custom.pdp_swatch_hex_map`, so the swatch dot and the
photographs are driven from the same place — update both together if a hex changes.
