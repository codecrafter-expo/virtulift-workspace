#!/usr/bin/env bash
# image_1 v2 — recast for the identity films.
#
# Casting brief taken from the supplied reference video. We build the TYPE, not
# the person: that video is a real creator (an ONER Active athlete, their strap
# is on screen), so her face is hers. We take the build, the colouring, the
# energy and the register, and give Celeste's model its own face and its own
# signature - no frangipani flower, which is hers.
#
# ATTEMPT 2. Attempt 1 (a5a53a93) got the colouring, the hair and the face right
# and rendered the build as a standard lean fashion-model figure - flat through
# the seat, no waist-to-hip difference, no leg development. nano_banana defaults
# hard to that body and a build sentence buried mid-prompt will not move it. So:
# the build now LEADS the prompt, is stated anatomically rather than in
# adjectives, carries explicit negatives, and the front panel is turned
# three-quarter so the waist-to-hip line actually has to be drawn.
#
#   usage: model-v2-athletic-generate.sh
#   cost:  nano_banana_2, 2 credits
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # UltraSculpt black legging, live PDP hero
FLAT=cd1e4c6e-d45f-4e65-b667-34a054955c2a    # flat product sheet: waistband + pocket detail

read -r -d '' P <<'EOF'
A fitness-campaign casting sheet for ONE woman with a STRONGLY BUILT, MUSCULAR, CURVY ATHLETIC PHYSIQUE. Her body is the entire point of this image and must be drawn exactly as described before anything else.

HER BUILD — the primary instruction:
She is a competitive-level gym athlete who has trained heavily for years, with a pronounced hourglass figure. GLUTES: large, full, round and visibly developed, projecting clearly behind the line of her back in profile and forming a wide, strong curve from behind — the most developed part of her body. HIPS AND THIGHS: wide, strong hips; thick, muscular quadriceps and hamstrings with visible sweep on the outer thigh; her thighs are substantially wider than her knees. WAIST: notably narrow and tight by contrast, with visible abdominal and oblique definition, creating a dramatic waist-to-hip difference. UPPER BODY: strong, defined shoulders, arms and upper back, with clear deltoid and tricep separation, athletic rather than slender.
She is THICK, STRONG AND MUSCULAR — substantial through the hips, seat and thighs. She is NOT slim. She is NOT slender. She is NOT willowy. She is NOT a straight-up-and-down runway or fashion-model figure. She is NOT flat through the seat. Draw a powerful, curvy, heavily trained athlete in peak condition.

HER APPEARANCE:
Latina, mid to late twenties, warm medium-tan olive complexion with an even natural tone. Very dark brown hair, long, pulled back tight and sleek into a low ponytail. Clean natural make-up, defined brows, a calm confident expression, no jewellery.

LAYOUT: 16:9 landscape, THREE vertical panels side by side separated by thin cream-white gutters, the SAME woman in all three.
LEFT PANEL — full length head to feet, turned about 30 degrees away from camera in a relaxed athletic stance with her weight on one leg and that hip set out, so the curve from her narrow waist over her hip and thigh is clearly drawn; her whole body and both shoes inside the frame.
CENTRE PANEL — the SAME woman from BEHIND but turned about 30 degrees, full length, weight on the near leg with that hip set, photographed slightly from behind and to one side so the PROJECTION and roundness of her glutes read against the background rather than flattening out; her narrow waist, the width of her hips and the sweep of her thighs all fully readable. This panel exists to show the developed lower body and must do so unmistakably.
RIGHT PANEL — a head-and-shoulders portrait of her face, looking into the lens.

OUTFIT, identical in every panel: true black high-waisted full-length training leggings with a wide flat sandwich waistband, a shallow V-seam at the centre front of that waistband, a side pocket on each thigh, streamlined shaping seams and a matte four-way-stretch knit, fitting close and smooth over her shape with no bunching and no sagging. A matching fitted black scoop-neck sports bra ending well above the waistband, so the whole waistband and the top of both side pockets stay visible from the front and from behind. White chunky low-profile trainers with short white socks.

Studio: a pale warm-grey seamless backdrop meeting a slightly darker grey floor, soft natural daylight from the left, gentle contact shadows under her shoes. Muted filmic grade, fine photographic grain, realistic fabric texture and skin texture, sharp focus.

Every garment is plain and unbranded: no logos, no wordmarks, no prints, no slogans, no visible labels, no care-tag text. No text anywhere in the image, no watermarks, no panel captions.
EOF

echo "prompt chars: ${#P}"
higgsfield generate create nano_banana_2 \
  --prompt "$P" --aspect-ratio 16:9 \
  --image "$LEG" --image "$FLAT" 2>&1 | tail -2
