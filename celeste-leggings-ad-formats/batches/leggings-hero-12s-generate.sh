#!/usr/bin/env bash
# Celeste leggings — THE EARLY HOUR, 12s. The hero cut.
#
# WHY THIS REPLACES THE 20s VERSION
# The 20s draft had the right locations and the right feeling and still read as
# a render. Three causes, all mine, all in the prompt:
#
#  1. DEPTH OF FIELD, INVERTED. The source jersey prompt asks for "phone-natural
#     depth of field". I asked for "shallow natural depth of field". Phones have
#     DEEP depth of field - everything in focus. Shallow DOF is a cinema-camera
#     signal and in AI video it is one of the strongest tells that you are
#     looking at a render. I asked for the opposite of real.
#  2. I OPENED STYLE WITH "Premium activewear brand film... Cinematic" where the
#     source opens with "filmed on a handheld phone". The model made exactly the
#     glossy commercial I asked for.
#  3. NO OPERATOR. The source says "the model films the product himself at home;
#     a friend films him outside", which gives the camera a human behind it and
#     therefore imperfect, human framing. Mine had an omniscient cinema camera,
#     which is inherently unreal.
#
# This project already had the validated recipe sitting in article-recreate-v6:
# "Real phone UGC ... phone contrast, slight edge stretch, everything in focus,
# no cinema grain." It is now used.
#
# image_1 is also replaced: the old sheet was a glossy studio render with
# airbrushed skin, and a polished reference propagates polish. v3 is the same
# woman and the same build, photographed on a phone with real skin.
#
# Six beats in 12s, mirroring the source's own rhythm of short product beats
# then long worn beats. The steps beat is dropped - the model merged it away at
# 20s anyway - and the close rear tracking shot that violated the framing rule
# is now banned by a named minimum distance.
#
#   duration   12      draft 36 credits, full 192
#   usage      leggings-hero-12s-generate.sh        (GO=1 to fire)
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=d151e571-636d-43c7-8247-d8c2fc370fa3       # image_1  MODEL v3, phone-real, same build
R2=cd1e4c6e-d45f-4e65-b667-34a054955c2a       # image_2  LEGGING flat, 4-panel

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> defines ONE adult female model: her exact identity and face, her strong curvy athletic build, her dark hair in a sleek low ponytail, her real skin texture, and her complete outfit and footwear. Its panels show the same person from the front, from behind and in portrait. Preserve her appearance, her build and her skin exactly.
<<<image_2>>> defines the exact black legging, laid flat front and back plus two detail panels, including the matte four-way-stretch knit, the wide flat sandwich waistband, the shallow V-seam at the centre front of that waistband, the side pocket on each thigh, the shaping seams and the flatlock stitching. Use this same garment in every shot.
Reference backgrounds and reference-sheet layouts are not part of the film.

STYLE
Real phone footage, 9:16, shot on a current smartphone main camera. She films the legging herself at home; a friend films her outside, holding the phone by hand and walking with her. Because a person is holding the camera, the framing is human and slightly imperfect — never a perfect tripod composition, never a crane, never a drone.
Phone look throughout: EVERYTHING IN FOCUS front to back with deep phone depth of field, phone contrast, slightly cool-neutral auto white balance that shifts a little between locations, mild highlight clipping on the brightest practical lights, visible sensor noise in the dark areas, slight edge stretch at the frame edges.
NO shallow depth of field. NO background bokeh. NO cinematic colour grade. NO cinema grain. NO lens flare. NO slow motion. NO dolly, crane or drone moves.
Her skin shows real texture in every stage: visible pores, natural shine on her forehead and cheekbones, fine lines when she moves, faint unevenness in tone. No airbrushing, no smoothing, no plastic finish. A few flyaway hairs escape her ponytail throughout. Her clothes crease and settle like real fabric.

LIGHTING
Bedroom (0-3.4s), night still outside: ONE warm bedside lamp at low level camera-left, so the knit and her face catch a warm edge, the rest of the room sits in noisy phone shadow, and cool blue pre-dawn shows in a gap in the curtains.
Doorway and street (3.4-10.4s): deep blue pre-dawn, sodium streetlights still burning and clipping slightly on the phone sensor, warm pools on wet tarmac, a warm spill from a doorway and from a lit café window far down the street, her breath faintly visible in the cold.
Rooftop (10.4-12s): the first low sun just up, warm gold from behind one shoulder, the city still blue below, the bright sky clipping a little the way a phone clips a sunrise.

COLOR
True black legging as the constant. Warm lamp amber against noisy dark indoors; deep blue and sodium orange on the street; gold against blue at the end. Strong natural contrast between warm practical light and cold ambient, as the phone records it, not as a colourist would grade it.

CAMERA
12 seconds, 6 stages, hard cuts at 1.8 / 3.4 / 5.6 / 8.8 / 10.4s. Handheld phone throughout with real hand movement — small drift, tiny corrections, the odd reframe — but never shaky. Framing stated per stage.

PHYSICS
The legging moves as a dense four-way-stretch knit: it stretches at the knee and hip with each step and recovers fully, and the waistband sits flat and never rolls. Grounded heel-to-toe steps with real weight and an easy unhurried rhythm. Her ponytail swings and settles. Breath faintly visible outdoors in the cold.

RULES
1. One adult female model, <<<image_1>>>, in every frame from 1.8s onward; her hand alone in the opening stage. No other person is near her, in focus or identifiable; the only other figure is small, distant and out of focus.
2. Her face, her build, her real skin texture and her complete outfit from <<<image_1>>> identical in every stage, and one legging, <<<image_2>>>, throughout.
3. FRAMING FLOOR: in every stage where she is worn on camera, the camera is AT LEAST 4 METRES from her and she is seen FULL BODY, head to feet, with the location visible around her. NEVER closer than 4 metres. NEVER a shot framed on her hips, seat or thighs. NEVER a shot that cuts her head out of frame. The only close framing in the entire film is the legging itself in stage 1 and her face in the mirror in stage 2.
4. SHE IS AT EASE, NEVER STRAINING. She is not training, not out of breath, not performing. No effort faces at any point.
5. Her face is visible and readable in stages 2, 3, 4 and 6, and she looks genuinely pleased in stages 2 and 5.
6. The waistband is visible and sitting flat wherever her midsection is in frame; one side pocket is readable at least once.
7. Posture: weight on one leg when still, one hip set, shoulders back and down, chin level, an easy open stride when walking. She never poses for the camera and never smiles at the camera.
8. Clean image: no captions, titles, prices, logos, wordmarks or generated text at any time, and no brand marks on the legging, the bra or the trainers. Graphics are added in editing.
9. Everything plain and unbranded; no readable signage anywhere.

CHARACTERS
The model — behaviour only: a woman up before her city is, going out into it because the early hour is hers. Nobody made her do this and she is not on her way to suffer. She feels good, she likes how she looks, and that is the whole of her state.

ACTING TASKS
Bedroom: getting dressed in the dark in a room she knows, no ceremony. Mirror: a private moment — she sets the waistband, meets her own eyes and lets herself enjoy it for one beat, the way you do when something fits exactly right. Street: she walks through her own city at the emptiest hour of it, at ease, looking at what is around her. The reflection: she catches herself in dark glass, slows half a step because she likes it, and walks on without making anything of it. Rooftop: she has got where she was going and stops to take it in, for herself.

ACTION TIMING
0-1.8s — SHOT 1 — THE LEGGING IN LAMPLIGHT, her own phone held in one hand, tilted down about 60 degrees, 0.8 m, dark bedroom:
Frame one: the black legging lies over the end of an unmade bed, one warm lamp raking across it from the left so the matte knit, the wide flat waistband and one thigh pocket catch a warm edge while the rest of the room sits in noisy phone shadow; cool blue pre-dawn shows in a gap in the curtains. Her free hand enters from the right and lifts the legging towards the phone, the knit taking its own weight. The hand holding the phone drifts slightly as she leans in. END STATE: the legging lifted, waistband and pocket readable in warm lamplight. Hard cut.

1.8-3.4s — SHOT 2 — THE MIRROR, phone held at chest height, 1.8 m, same bedroom:
Frame one: the model in a tall mirror in the lamplit room, seen from mid-thigh up and slightly turned, already in the complete <<<image_1>>> outfit, warm lamplight down one side of her face, real skin texture and a few loose hairs readable. She runs both thumbs around the waistband once, setting it flat, turns a few degrees to see her own line, then lifts her eyes to her own in the mirror and a clear, unmistakable small smile spreads — pleased, private, entirely for herself, held for a full beat. END STATE: her face warm-lit and openly content, the flat waistband readable. Hard cut.

3.4-5.6s — SHOT 3 — THE THRESHOLD, friend filming from the street, handheld, 6 m, FULL BODY:
Frame one: a warm-lit doorway in a dark building front, the blue pre-dawn street in the foreground. The model steps out through it full body, head to feet, into the cold air, the warm doorway light edging her shoulders and the line of her leg. She pulls the door to, settles her weight, glances once up the empty street, and sets off toward camera-left with an easy open stride. The camera corrects slightly as she moves, the way a person filming does. END STATE: her full figure out in the street, warm doorway behind, blue city ahead. Hard cut.

5.6-8.8s — SHOT 4 — THE BLUE STREET, friend walking backwards filming her, handheld, 7 m, FULL BODY:
Frame one: the model full body walking along a wide empty street in deep blue pre-dawn, sodium streetlights still on and clipping slightly, long warm pools on wet tarmac holding her reflection, tall buildings receding, a lit café far down the street with one small distant out-of-focus figure setting out chairs. 5.6-7.4s: she walks toward the camera as it retreats ahead of her, her whole silhouette reading, waistband flat, her face lit as she crosses a pool of streetlight, her eyes moving over the street. 7.4-8.8s: she passes camera-right and the camera swings round to follow her on up the street, still full body at 7 metres, the lit café and the blue distance ahead of her. END STATE: her full figure walking up the blue street between warm light pools. Hard cut.

8.8-10.4s — SHOT 5 — THE REFLECTION, friend filming from across the pavement, handheld, 5 m, FULL BODY:
Frame one: the model full body walking past a long dark shop window that mirrors her and the blue street behind, her reflection travelling with her, both figures full length. She catches her own reflection, slows half a step, turns her head to look at her own line as she passes, and lets a clear pleased look cross her face — then walks on, making nothing of it. The camera holds and lets her pass through frame. END STATE: her reflection sliding off the end of the glass as she walks on. Hard cut.

10.4-12s — SHOT 6 — SUNRISE, friend filming from behind and to one side, handheld, 7 m, FULL BODY:
The model full body arriving at a low rooftop railing with the city blue and waking below and the first low sun coming in warm from behind one shoulder, the bright sky clipping a little. She settles her weight onto one leg with that hip set, rests one hand on the railing, and looks out across the city, her face in three-quarter profile catching the warm light, breathing out once faintly visible in the cold. She does not turn to camera. END STATE: her full figure held against the sunrise, the city blue below, the last frame live.

[Sound design] Quiet location ambience only, as a phone records it: room tone and faint fabric 0-3.4s, a door and a cold empty street with far distant traffic 3.4-10.4s, high open air and the faint waking city 10.4-12s. [Dialogue] None. [Music] None — added in editing.

HOLD FOR THE FULL TIMELINE
Real phone footage throughout: everything in focus, deep phone depth of field, phone contrast, human handheld framing. No shallow focus, no bokeh, no grade, no cinema grain.
Her real skin texture — pores, shine, fine lines — and her loose flyaway hairs present in every stage; nothing smoothed or airbrushed.
One identical model from <<<image_1>>>, her face and her strong curvy athletic build unchanged, and one unchanged black legging from <<<image_2>>>.
The camera never closer than 4 metres to her in any worn stage; full body head to feet every time; never framed on hips, seat or thighs.
She is at ease in every stage and never straining; the mirror smile and the reflection look are both clearly readable.
The waistband flat throughout and never rolling.
Clean image with no captions and no brand marks; text is added in editing.
The final frame is live, the model full body against the sunrise, looking out — the footage runs to the end.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
echo "prompt chars : ${#PROMPT}"
echo "duration     : 12"
echo "draft        : $DRAFT   (12s: draft 36 credits, full 192)"
echo "references   : 2  (model v3 phone-real, flat product)"
if [ "$GO" != "1" ]; then
  echo
  echo "DRY RUN - nothing submitted. Re-run with GO=1 to fire."
  exit 0
fi

higgsfield generate create seedance_2_5 \
  --prompt "$PROMPT" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 12 \
  --mode omni_reference --draft="$DRAFT" \
  --image "$R1" --image "$R2" 2>&1 | tail -3
