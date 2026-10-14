#!/usr/bin/env bash
# Six elevator look sheets, same 3-panel format as the article's.
# One sheet per brand archetype, each on a DIFFERENT real Celeste colourway.
# The legging CUT is identical in all six; only the colour changes.
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

MODEL=cbcbf1ed-d177-49a9-91e4-c15b4a2568f6   # redhead, black cami + black leggings
MODEL2=6f47f0d7-f67a-4ac5-bfcb-6c84f6012de6  # same woman, green knit + brown trousers
LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # UltraSculpt black legging, live PDP hero

SHEET='Fashion lookbook reference sheet, 16:9 landscape, built as THREE vertical panels side by side separated by thin cream-white gutters. LEFT PANEL: the woman head to toe, full length, standing squared to camera in a relaxed natural stance, her whole body and both shoes inside the frame with clear space above her head and below her feet. CENTRE PANEL: the SAME woman from directly BEHIND, full length, same stance, so the back of the outfit is fully readable. RIGHT PANEL: a head-and-shoulders portrait of her face, calm neutral expression, looking into the lens.

The woman is the EXACT same person as the attached reference in all three panels: same face, same long wavy copper-red hair, same fair complexion and light freckles, same slim build. Preserve her identity precisely.

Studio: a pale warm-grey seamless backdrop meeting a slightly darker grey floor, with one soft diagonal window shadow falling across the upper left of the backdrop. Soft natural daylight from the left, gentle contact shadows under her shoes. Muted filmic grade, fine photographic grain, realistic fabric texture and drape, sharp focus. Editorial e-commerce lookbook styling.

Every garment is plain and unbranded: no logos, no wordmarks, no prints, no slogans, no visible labels. No text anywhere in the image, no watermarks.'

# $1 = colour phrase. The CUT below is fixed and must read identically on every sheet.
legging () {
  echo "She wears $1 high-waisted full-length training leggings with a wide flat sandwich waistband, a shallow V-seam at the centre front of the waistband, a side pocket on each thigh, streamlined shaping seams, flatlock stitching and a matte four-way-stretch knit - the same cut of leggings in every panel, never shiny. The waistband and at least one side pocket stay clearly visible."
}

ONLY="${1:-}"   # optional: regenerate a single sheet, e.g. ./script e1-gym-black

gen () {
  [ -n "$ONLY" ] && [ "$ONLY" != "$1" ] && return 0
  echo "### $1"
  higgsfield generate create nano_banana_2 \
    --prompt "$SHEET

$(legging "$2")

OUTFIT: $3" \
    --aspect-ratio 16:9 \
    --image "$MODEL" --image "$MODEL2" --image "$LEG" 2>&1 | tail -2
  echo
}

# 1 — GYMSHARK archetype: matching two-piece set, gym floor.
gen "e1-gym-black" "true black" \
"Gym training set. Over the leggings she wears a fitted black ribbed sports bra in the same matte knit as the leggings, so the set reads as one piece. White chunky low-profile trainers with short white socks. Hair in a high ponytail. Nothing else - no jacket, no bag."

# 2 — SKIMS archetype: tonal elevated street, heels.
gen "e2-street-almond" "pale warm almond-cream" \
"Elevated city street. Over the leggings she wears a fitted ribbed long-sleeve top in the same almond-cream tone, tucked in. Slim black heeled sandals with a fine ankle strap. A small soft black leather shoulder bag on a short strap, hanging at her side. Hair down and loose."

# 3 — AYBL archetype: seamless tonal, weights room.
gen "e3-weights-fudge" "rich mid mocha-brown" \
"Weights-room training set. Over the leggings she wears a matching mocha-brown seamless sports bra with a wide underband, the same tone as the leggings. White chunky trainers with short white socks. Hair in a long low ponytail. Nothing else."

# 4 — ECHT archetype: oversized black layer, rooftop.
gen "e4-rooftop-red" "deep warm brick-red" \
"Rooftop streetwear. Over the leggings she wears an oversized plain black cotton hoodie worn loose with the hem falling to the top of the thigh and the sleeves long over her hands. Black chunky trainers with black socks. Hair down and loose. The brick-red leggings read clearly below the hoodie hem."

# 5 — VUORI archetype: open shirt over, elevated casual.
gen "e5-casual-carbon" "dark charcoal-grey" \
"Elevated casual. Over the leggings she wears a plain white fitted crew-neck top tucked in, and a relaxed cream linen shirt worn open over it, unbuttoned, sleeves loosely rolled. White low-profile leather trainers with no-show socks. Hair down, soft and natural."

# 6 — LULULEMON archetype: saturated studio set.
gen "e6-studio-indigo" "deep muted indigo-blue" \
"Studio set. Over the leggings she wears a fitted long-sleeve top in the same indigo-blue tone, cropped just above the waistband so the waistband reads clearly. Cream ribbed grip socks, no shoes. Hair in a loose low bun. Nothing else - no jacket, no bag."
