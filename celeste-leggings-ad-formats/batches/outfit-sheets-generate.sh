#!/usr/bin/env bash
# Four legging outfit reference sheets, same 3-panel format as the article's.
# Model identity + the Celeste legging are both passed as references.
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

MODEL=cbcbf1ed-d177-49a9-91e4-c15b4a2568f6   # redhead, black cami + black leggings
MODEL2=6f47f0d7-f67a-4ac5-bfcb-6c84f6012de6  # same woman, green knit + brown trousers
LEG=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a     # UltraSculpt black legging, live PDP hero

# Shared sheet construction - matches the supplied reference sheets exactly.
SHEET='Fashion lookbook reference sheet, 16:9 landscape, built as THREE vertical panels side by side separated by thin cream-white gutters. LEFT PANEL: the woman head to toe, full length, standing squared to camera in a relaxed natural stance, her whole body and both shoes inside the frame with clear space above her head and below her feet. CENTRE PANEL: the SAME woman from directly BEHIND, full length, same stance, so the back of the outfit is fully readable. RIGHT PANEL: a head-and-shoulders portrait of her face, calm neutral expression, looking into the lens.

The woman is the EXACT same person as the attached reference in all three panels: same face, same long wavy copper-red hair, same fair complexion and light freckles, same slim build. Preserve her identity precisely.

Studio: a pale warm-grey seamless backdrop meeting a slightly darker grey floor, with one soft diagonal window shadow falling across the upper left of the backdrop. Soft natural daylight from the left, gentle contact shadows under her shoes. Muted filmic grade, fine photographic grain, realistic fabric texture and drape, sharp focus. Editorial e-commerce lookbook styling.

Every garment is plain and unbranded: no logos, no wordmarks, no prints, no slogans, no visible labels. No text anywhere in the image, no watermarks.'

LEGGING='She wears black high-waisted full-length training leggings with a wide flat sandwich waistband, a side pocket on the thigh, streamlined shaping seams and a matte four-way-stretch knit - the same leggings in every panel, true black and never shiny.'

gen () {
  echo "### $1"
  higgsfield generate create nano_banana_2 \
    --prompt "$SHEET

$LEGGING

OUTFIT: $2" \
    --aspect-ratio 16:9 \
    --image "$MODEL" --image "$MODEL2" --image "$LEG" 2>&1 | tail -2
  echo
}

gen "01-pilates-studio" \
"Pilates studio. Over the leggings she wears a fitted black ribbed cropped tank top, and an open oatmeal-cream cropped zip-up sweat jacket worn loose off the shoulders with the sleeves pushed up. On her feet, cream ribbed grip socks, no shoes. Hair in a loose low ponytail. The waistband and the side pocket of the leggings stay clearly visible."

gen "02-school-run-errands" \
"School run and errands on a cold morning. Over the leggings she wears a plain white crew-neck tee tucked loosely in, and an oversized cream borg sherpa-fleece jacket worn open and unzipped. White chunky low-profile trainers with white crew socks. A small tan leather crossbody bag on a thin strap across her body. Hair down and loose."

gen "03-work-casual" \
"Work-casual, office to coffee. Over the leggings she wears a fine-gauge black ribbed knit long-sleeve top tucked in, and a long unstructured charcoal-grey wool coat worn open, falling below the knee. Black leather ankle boots with a low block heel. A soft black leather tote carried in one hand. Hair down, neat."

gen "04-dinner-day-to-night" \
"Dinner, day to night. Over the leggings she wears a black silk camisole with fine straps, and a tailored longline black blazer worn open with the sleeves slightly pushed up. Black heeled ankle boots. Small gold hoop earrings and one fine gold chain. Hair down with soft waves."
