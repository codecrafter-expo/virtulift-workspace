#!/usr/bin/env bash
# Celeste leggings — UGC multi-look, four outfits, 13s.
# Built on the recipe validated by recreating the source article's bag video (v6).
#
#   model      seedance_2_5        (the article's own video model)
#   mode       omni_reference      (the only mode that takes a reference set)
#   flag       --image             NOT --image-references
#   duration   13                  (12 is not the cap; 13 works)
#   output     1080p 9:16          ~156 credits
#
# If it returns "Unsupported validation rules ... supported limits", that is the
# API's flaky validator, not a real limit. RESUBMIT; do not trim the prompt.
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=bbf8b9b9-515d-4e84-9d59-7db8d9ebb728   # image_1  PILATES  look sheet
R2=703a1f78-a8fe-436d-ace2-cc352d1f8f3f   # image_2  ERRANDS  look sheet
R3=eb12f31f-d987-423f-85a2-aba1cc79f3bc   # image_3  WORK     look sheet
R4=f50770a3-8375-4f9b-88c6-2988310be215   # image_4  DINNER   look sheet
R5=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a   # image_5  LEGGING  live PDP hero

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> = WOMAN / PILATES LOOK — her face and the full outfit only: black ribbed crop tank, open oatmeal cropped zip-up, cream grip socks, no shoes. 100% match at every distance.
<<<image_2>>> = WOMAN / ERRANDS LOOK — same face; outfit only: oversized cream sherpa worn open, white crew tee, white chunky trainers, tan crossbody.
<<<image_3>>> = WOMAN / WORK LOOK — same face; outfit only: fine black ribbed knit tucked in, long charcoal wool coat worn open, black ankle boots, black tote.
<<<image_4>>> = WOMAN / DINNER LOOK — same face; outfit only: black silk camisole, longline black blazer worn open, black heeled boots, gold hoops and a fine chain.
<<<image_5>>> = LEGGING — the black high-waisted training legging exactly: wide flat sandwich waistband with a shallow front V-seam, a side pocket on the right thigh, shaping seams, flatlock stitching, matte four-way-stretch knit, full length to the ankle. 100% match at every distance.
Zero video references, zero audio references.
Outfit order, one per stage, never mixed, never repeated: <<<image_1>>> PILATES -> <<<image_2>>> ERRANDS -> <<<image_3>>> WORK -> <<<image_4>>> DINNER. A different top layer in each stage; the <<<image_5>>> black legging is worn in all four.

STYLE
Real phone UGC, 9:16, shot on a current iPhone main camera: phone contrast, slight edge stretch, everything in focus, no cinema grain. Four real, well-kept locations that read instantly.
PILATES: a reformer studio — pale oak floor, white walls, a row of reformer beds with black straps and chrome rails, a low shelf of rolled mats and hand weights, tall windows with sheer linen shades.
ERRANDS: a residential front path on a cold morning — red brick house front, clipped hedge, a parked dark estate car with its tailgate open, a paper grocery bag on the step.
WORK: an open-plan office corner — pale concrete floor, a glass partition, light oak desks, a potted olive tree, a long window wall.
DINNER: a restaurant at night — amber pendants over a dark timber bar, a leather banquette, shelves of bottles soft behind.

LIGHTING
PILATES: low warm early-morning light through the sheer shades from camera-right, dim and moody with the far side of the room in shadow, long soft shadows raking the oak floor. ERRANDS: flat cold daylight, crisp shadows. WORK: cool daylight from the window wall. DINNER: warm amber pendants, low key, background falling into darkness.

COLOR
Phone-neutral. Oatmeal and pale oak at pilates; cream and red brick on a cold morning; charcoal and concrete at work; amber and black at dinner. The legging is TRUE BLACK matte knit (never charcoal, never navy, never shiny) and is the one constant across all four.

CAMERA
13 seconds, four stages separated by three hard cuts, one location each. Handheld at chest height, natural sway. PILATES begins in EXTREME MACRO on the legging's waistband V-seam and the top edge of the side pocket, that detail filling the whole frame, and the camera then PULLS STRAIGHT BACK in one continuous unbroken move across the first three seconds: macro, hips and torso, chest-up, full length. The camera retreats straight away along her line of travel and never drifts sideways, never orbits, never pushes back in. ERRANDS and WORK stay full-length. DINNER starts full-length and the camera holds still while she walks into it, ending on the legging close.

PHYSICS
She WEARS the <<<image_5>>> legging in every frame. The waistband sits flat and high and never rolls, folds or gaps, even in a deep bend. The knit stretches visibly at the knee and seat under load and recovers the moment it comes off. A plain dark phone sits in the right side pocket and stays seated throughout. The sherpa and the coat move loose around her; heels contact the floor audibly.

RULES
1. Same face in every stage but a DIFFERENT TOP LAYER per stage, exactly as the references define: crop tank and oatmeal zip only at PILATES, cream sherpa and white tee only at ERRANDS, black knit and charcoal coat only at WORK, silk camisole and black blazer only at DINNER. No mixing, no repeats.
2. The LEGGING is WORN and VISIBLE IN ALL FOUR STAGES, unchanged: same waistband, side pocket, seams and full length to the ankle; never swapped, never hidden under a long coat, never cropped out of frame.
3. Follow the prescribed action sequence exactly; no extra gestures, no phone in hand, no extra props.
4. Every prop and surface plain and unbranded: reformers, mats, weights, car, desks, tote, bar, bottles, footwear. The legging carries no waistband logo and no care-tag text.
5. Background people far and blurred; nobody comes near her.

CHARACTER
WOMAN — late twenties, model-tier, relaxed confident walk, chin level, small closed-mouth smile, one glance to the lens per stage, no posing; she moves like someone who dressed once this morning and has not thought about her clothes since.

ACTING TASKS
0-4s PILATES: rises from a deep squat beside a reformer, walks two steps to camera, stops, one slow full 360 so the back of the legging is seen, small smile.
4-7.2s ERRANDS: steps off the back of the car, pulls the open sherpa closed across her chest against the cold and lets it fall open again, settles the crossbody strap on her shoulder, walks to camera, stops, small nod.
7.2-10.2s WORK: walks to camera past the olive tree, coat swinging open, stops one step short.
10.2-13s DINNER: walks to camera past the bar while it holds its ground, until the legging fills the frame.

ACTION TIMING
0-4s — SHOT 1 — PILATES, handheld: frame one is an EXTREME MACRO of the waistband V-seam and the top edge of the side pocket, filling the frame edge to edge, very shallow depth of field, the knit texture and flatlock stitching readable, her hand soft and out of focus in the lower foreground; across 0-3s the camera pulls straight back in one smooth continuous move revealing her hips, her torso, then her full length as she rises from the squat and walks toward it; she stops, turns one slow full 360, small smile. END STATE: full-length frontal, waistband flat, reformers and window behind her.
4-7.2s — SHOT 2 — ERRANDS, handheld: hard cut; frame one is the cream borg sherpa of <<<image_2>>> already filling the left of frame as she turns from the open car tailgate, the white tee beneath it and the tan crossbody strap across her chest; she pulls the sherpa closed against the cold and lets it fall open again, settles the strap, then walks down the brick path toward camera in white chunky trainers, the hedge behind her, stops, nods. END STATE: full-length frontal one step from camera, sherpa open over the white tee, waistband flat, phone seated in the side pocket.
7.2-10.2s — SHOT 3 — WORK, handheld: hard cut; full-length, she walks toward camera across the office concrete in the <<<image_3>>> charcoal coat and black knit, glass partition and olive tree behind, the coat swinging open to keep the legging fully visible, stops. END STATE: full-length frontal, coat open, legging visible head to ankle.
10.2-13s — SHOT 4 — DINNER, handheld: hard cut; full-length, she walks toward camera past the lit bar in the <<<image_4>>> blazer and camisole, amber pendants above; she grows in frame until the last second is the LEGGING and blazer hem filling it. END STATE: legging close, blazer hem and waistband visible, the knit catching the warm light.

AUDIO
[Sound design] Room tone per stage: bare feet and a reformer carriage rolling; outdoor air and footsteps on paving; office hum and heels on concrete; restaurant murmur, glassware and heels on timber. No dialogue, no music, no subtitles.

HOLD FOR THE FULL TIMELINE
<<<image_1>>>-<<<image_4>>> same face, <<<image_5>>> same legging, at every distance.
Four different top layers, one per stage, in order, each appearing in its own stage ONLY: the pilates crop tank and grip socks never appear outdoors, and the errands sherpa, white tee, trainers and crossbody appear in stage 2 and nowhere else. The black legging is WORN in ALL FOUR stages, unchanged, waistband flat and never rolling.
Frame one is the macro waistband detail; the camera pulls straight back across 0-3s and never drifts sideways.
The phone stays seated in the right side pocket; no phone in her hands.
One location per stage, the specified action sequence only; hard cuts between locations.
No text, no logos, no watermarks.

Export at 1080x1920, 24 fps, H.264, progressive, Rec.709, AAC audio at 48 kHz.
EOF

echo "prompt chars: ${#PROMPT}"
higgsfield generate create seedance_2_5 \
  --prompt "$PROMPT" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 13 \
  --mode omni_reference \
  --image "$R1" --image "$R2" --image "$R3" --image "$R4" --image "$R5" 2>&1 | tail -3
