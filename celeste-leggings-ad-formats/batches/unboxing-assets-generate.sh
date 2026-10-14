#!/usr/bin/env bash
# Active references for the desk-unboxing film, mirroring the source's set.
#
#   image_1  PACKAGING   the box, closed and open          (source: HIGGS box)
#   image_2  BLACK       legging flat, front and back      (source: black-and-lime)
#   image_3  TIBETAN RED legging flat, front and back      (source: burgundy)
#   image_4  ALMOND MILK legging flat, front and back      (source: cream)
#   image_5  reuse cd1e4c6e - the flat sheet whose waistband and pocket panels
#            are this garment's equivalent of the source's crest lock
#
# Colourway choice mirrors the source's dark / rich / light trio, and all three
# are real SKUs from the product's own eleven.
#
# The box carries NO invented wordmark. We do not have Celeste's real packaging
# artwork, and inventing a logo would put a mark on screen that is not theirs.
# It is an ivory rigid box with a tone-on-tone deboss, which reads premium
# without asserting a brand identity we made up.
#
#   usage: unboxing-assets-generate.sh [box|black|red|almond]
#   cost:  nano_banana_2, 2 credits each, 8 total
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # UltraSculpt black legging, live PDP hero
FLAT=cd1e4c6e-d45f-4e65-b667-34a054955c2a    # flat product sheet: front/back/waistband/pocket

ONLY="${1:-}"

CLEAN='No text anywhere in the image, no wordmarks, no logos, no printed labels, no care tags, no watermarks, no panel captions.'

# ---------------------------------------------------------------- image_1
gen_box () {
  [ -n "$ONLY" ] && [ "$ONLY" != "box" ] && return 0
  echo "### image_1  PACKAGING"
  higgsfield generate create nano_banana_2 \
    --prompt "Product packaging reference sheet, 16:9 landscape, TWO panels side by side separated by a thin white gutter, showing the SAME single box in both.

LEFT PANEL: the box CLOSED, seen from above and slightly to one side on a plain pale surface. A premium rigid flat apparel box in warm ivory matte board, about 34 cm wide, 26 cm deep and 9 cm tall, with clean square corners, a close-fitting lid and a subtle tone-on-tone blind-deboss ornament centred on the lid — pressed into the ivory board, the SAME ivory colour as the box, readable only as a shallow shadow. No printing, no ink, no foil, no lettering of any kind.

RIGHT PANEL: the SAME box OPEN and EMPTY, the lid hinged back and standing upright at the rear edge, seen from above and slightly to one side. The interior is lined in soft warm ivory; two overlapping sheets of pale ivory tissue paper lie folded open against the walls, their edges soft and creased. The inside of the upright lid is plain ivory with the same blind deboss. The box is empty: no garment, no filler, nothing inside.

Soft natural daylight from the right, gentle shadows to the left, a plain pale neutral background. Crisp e-commerce product photography, honest matte board texture and real paper fibre, visible tissue crinkle, sharp focus throughout, muted natural grade.

$CLEAN" \
    --aspect-ratio 16:9 2>&1 | tail -2
  echo
}

# ---------------------------------------------------------------- colourways
gen_colour () {
  key="$1"; name="$2"; desc="$3"
  [ -n "$ONLY" ] && [ "$ONLY" != "$key" ] && return 0
  echo "### $key  $name"
  higgsfield generate create nano_banana_2 \
    --prompt "Product reference sheet for ONE garment, 16:9 landscape, TWO panels side by side separated by a thin white gutter. No person, no mannequin, no hands — the garment alone.

The garment is ONE pair of $desc high-waisted full-length training leggings in a matte four-way-stretch knit, never shiny. The SAME single pair appears in both panels, and it is FOLDED exactly the same way in both: folded in half lengthways so the two legs lie together, then folded once across, into a neat flat stack about 30 cm wide and 38 cm tall, waistband uppermost and facing the camera, with the folded-over ANKLE CUFFS clearly visible resting at the lower edge of the stack. The stack must read unmistakably as a FULL-LENGTH ankle-length legging folded down - NEVER as shorts, NEVER as a cropped, short or cycling-length garment.

LEFT PANEL — the folded rectangle seen from directly above, FRONT face up: the wide flat sandwich waistband across the top of the fold with its shallow centre-front V-seam, and one side pocket opening visible on the folded thigh, with the shaping seams and flatlock stitching readable.
RIGHT PANEL — the SAME folded rectangle turned over, BACK face up, same fold and same size: the centre back rise seam and the curved seat shaping seams readable across the fold, waistband uppermost.

Colour: the knit is $desc throughout, true and even, the same in both panels, holding its seam detail rather than blocking up.

Surface: a flat pale warm-grey studio sweep, even soft daylight from above and slightly left, a soft contact shadow under the fold. Crisp e-commerce product photography, realistic knit texture and fold edges, sharp focus throughout.

$CLEAN" \
    --aspect-ratio 16:9 \
    --image "$LEG" --image "$FLAT" 2>&1 | tail -2
  echo
}

gen_box
gen_colour black  "BLACK"       "true black"
gen_colour red    "TIBETAN RED" "deep warm brick-red"
gen_colour almond "ALMOND MILK" "pale warm almond-cream"
