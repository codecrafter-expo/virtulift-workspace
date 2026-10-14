#!/usr/bin/env bash
# Two active references for the UGC hard-cut film, mirroring the source's pair.
#
#   image_1  THE MODEL   identity + complete worn outfit + footwear  (3 panels)
#   image_2  THE LEGGING laid FLAT, front and back, plus the two details
#                        that carry this garment's identity            (4 panels)
#
# Why image_2 is new work: every legging reference in this repo is 370d9304, the
# live PDP hero, which is a WORN shot. It says what the legging looks like on a
# body and nothing about how it reads lying flat with the waistband and pockets
# open to camera - which is exactly what the first two shots of this film are.
# The source's own image_2 is a flat garment sheet and its prompt enumerates the
# features individually (fabric, neckline, sleeve patch, lettering, 54); this
# does the same for a waistband, a V-seam, two pockets and the shaping seams.
#
# Flaky validator: on "Unsupported validation rules ... supported limits",
# RESUBMIT UNCHANGED. It took three attempts on one of the elevator sheets.
#
#   usage: ugc-hardcut-sheets-generate.sh [model|product]
#   cost:  nano_banana_2, 2 credits each, 4 total
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

MODEL=cbcbf1ed-d177-49a9-91e4-c15b4a2568f6   # redhead, black cami + black leggings
MODEL2=6f47f0d7-f67a-4ac5-bfcb-6c84f6012de6  # same woman, green knit + brown trousers
LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # UltraSculpt black legging, live PDP hero

ONLY="${1:-}"

CLEAN='Every garment is plain and unbranded: no logos, no wordmarks, no prints, no slogans, no visible labels, no care-tag text. No text anywhere in the image, no watermarks, no panel captions.'

# ---------------------------------------------------------------- image_1
gen_model () {
  [ -n "$ONLY" ] && [ "$ONLY" != "model" ] && return 0
  echo "### image_1  MODEL"
  higgsfield generate create nano_banana_2 \
    --prompt "Fashion lookbook reference sheet, 16:9 landscape, built as THREE vertical panels side by side separated by thin cream-white gutters. LEFT PANEL: the woman head to toe, full length, standing squared to camera in a relaxed natural stance, her whole body and both shoes inside the frame with clear space above her head and below her feet. CENTRE PANEL: the SAME woman from directly BEHIND, full length, same stance, so the back of the outfit and the seat of the leggings are fully readable. RIGHT PANEL: a head-and-shoulders portrait of her face, calm neutral expression, looking into the lens.

The woman is the EXACT same person as the attached reference in all three panels: same face, same long wavy copper-red hair, same fair complexion and light freckles, same slim build. Preserve her identity precisely.

OUTFIT, identical in every panel: true black high-waisted full-length training leggings with a wide flat sandwich waistband, a shallow V-seam at the centre front of the waistband, a side pocket on each thigh, streamlined shaping seams and a matte four-way-stretch knit. Over them a fitted cream ribbed cropped tank that ends ABOVE the waistband, so the whole waistband and the top of both side pockets stay visible from the front and from behind. White chunky low-profile trainers with short white socks. Hair in a high ponytail. No jacket, no bag, no jewellery, no cap.

Studio: a pale warm-grey seamless backdrop meeting a slightly darker grey floor, soft natural daylight from the left, gentle contact shadows under her shoes. Muted filmic grade, fine photographic grain, realistic fabric texture and drape, sharp focus.

$CLEAN" \
    --aspect-ratio 16:9 \
    --image "$MODEL" --image "$MODEL2" --image "$LEG" 2>&1 | tail -2
  echo
}

# ---------------------------------------------------------------- image_2
gen_product () {
  [ -n "$ONLY" ] && [ "$ONLY" != "product" ] && return 0
  echo "### image_2  LEGGING, FLAT"
  higgsfield generate create nano_banana_2 \
    --prompt "Product reference sheet for one garment, 16:9 landscape, built as FOUR vertical panels side by side separated by thin cream-white gutters. No person anywhere in the image, no mannequin, no hands - the garment alone.

The garment is ONE pair of true black high-waisted full-length training leggings in a matte four-way-stretch knit, never shiny. The same single pair appears in all four panels.

PANEL 1 - FRONT, LAID FLAT: the leggings laid perfectly flat and smooth, front face up, waistband along the top edge of the panel, both legs straight and parallel, the whole garment from waistband to ankle cuffs inside the panel. Clearly readable: the wide flat sandwich waistband across the top, the shallow V-seam at the centre front of the waistband, a side pocket on each thigh with its opening visible, the streamlined shaping seams running down the front of each leg, and the flatlock stitching.

PANEL 2 - BACK, LAID FLAT: the SAME leggings laid flat, back face up, same orientation, waistband along the top edge. Clearly readable: the centre back rise seam, the curved shaping seams across the seat, the waistband seen from behind, and the ankle cuffs.

PANEL 3 - WAISTBAND DETAIL: a close straight-on crop of the waistband alone, filling the panel, showing its full flat height, the double-layer sandwich construction, the shallow centre-front V-seam and the stitching along both edges.

PANEL 4 - SIDE POCKET DETAIL: a close crop of one thigh pocket, filling the panel, the pocket opening held slightly open so its depth is visible, the flatlock stitching around it and the knit texture of the surrounding fabric.

Surface: a flat pale warm-grey studio sweep, even soft daylight from above and slightly left, soft contact shadow under the garment, no harsh highlights. Crisp e-commerce product photography, true black that keeps its seam detail rather than blocking up, realistic knit texture, sharp focus throughout.

$CLEAN" \
    --aspect-ratio 16:9 \
    --image "$LEG" 2>&1 | tail -2
  echo
}

gen_model
gen_product
