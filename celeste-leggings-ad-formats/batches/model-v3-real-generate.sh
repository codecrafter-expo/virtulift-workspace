#!/usr/bin/env bash
# image_1 v3 — the same woman, photographed like a real person.
#
# Why this exists: the v2 sheet (650f7b1f) got the build right after three
# attempts, but it is a glossy studio render with airbrushed skin, and a
# hyper-polished reference propagates hyper-polish into every frame of the film.
# The 20s draft looked like a render partly because its reference looked like a
# render.
#
# This takes 650f7b1f as the reference so the identity and the build carry over
# unchanged, and asks for the same woman shot on a phone in daylight with real
# skin: pores, fine lines, a little unevenness, flyaway hairs, no retouching.
#
#   usage: model-v3-real-generate.sh
#   cost:  nano_banana_2, 2 credits
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

V2=650f7b1f-9d69-4316-9cc9-3631968386fc      # model v2: correct identity + build
FLAT=cd1e4c6e-d45f-4e65-b667-34a054955c2a    # flat product sheet

read -r -d '' P <<'EOF'
Three casual phone photographs of ONE woman, arranged as THREE vertical panels side by side in a 16:9 landscape frame, separated by thin white gutters.

THE WOMAN IS EXACTLY THE PERSON IN THE ATTACHED REFERENCE. Same face, same features, same warm medium-tan Latina complexion, same very dark hair in a sleek low ponytail, and above all THE SAME BODY: the same strong curvy athletic build with full round developed glutes, wide strong hips, thick muscular thighs and a narrow defined waist. Preserve her identity and her build exactly — change nothing about who she is or how she is built.

WHAT CHANGES IS HOW SHE IS PHOTOGRAPHED. These are NOT studio or editorial images. They are ordinary photographs taken on a current smartphone in available daylight — the kind of picture a friend takes of you:
- REAL SKIN. Visible pores and natural skin texture, fine lines at the eyes when she moves, faint natural unevenness in tone, a few small freckles and marks, a natural shine on the forehead and nose. NO airbrushing, NO beauty retouching, NO smoothing, NO wax or plastic finish.
- Real hair: a few flyaway strands escaping the ponytail, not every hair in place.
- Phone camera look: everything in focus front to back with deep depth of field, slightly contrasty, mild highlight clipping on the brightest areas, natural colour, a little sensor noise in the shadows. NO shallow cinematic background blur. NO cinema grain. NO colour grade.
- Natural imperfect framing, as if handheld: not perfectly centred, not perfectly level.
- Her expression is relaxed and ordinary, not posed and not model-like.

PANEL 1 — full length head to feet, standing on a pavement in flat daylight beside a plain wall, turned about 30 degrees away from camera with her weight on one leg and that hip set, so the line from her narrow waist over her hip and thigh is clearly visible.
PANEL 2 — the SAME woman from BEHIND but turned about 30 degrees, full length, weight on the near leg with that hip set, photographed slightly from behind and to one side so the projection and roundness of her glutes, the width of her hips and the sweep of her thighs all read clearly against the background.
PANEL 3 — a head-and-shoulders photograph of her face in soft daylight, looking at the camera, relaxed, with every bit of real skin texture visible.

OUTFIT, identical in all three panels: true black high-waisted full-length training leggings with a wide flat sandwich waistband, a shallow V-seam at the centre front of that waistband, a side pocket on each thigh, streamlined shaping seams and a matte four-way-stretch knit, fitting close and smooth with no bunching; a matching fitted black scoop-neck sports bra ending well above the waistband so the whole waistband stays visible front and back; white chunky low-profile trainers with short white socks.

Every garment plain and unbranded: no logos, no wordmarks, no prints, no visible labels. No text anywhere in the image, no watermarks, no captions.
EOF

echo "prompt chars: ${#P}"
higgsfield generate create nano_banana_2 \
  --prompt "$P" --aspect-ratio 16:9 \
  --image "$V2" --image "$FLAT" 2>&1 | tail -2
