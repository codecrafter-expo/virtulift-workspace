#!/usr/bin/env bash
# Celeste leggings — THE EARLY HOUR, 20s. The hero cut.
#
# Variant A at 12s had the look and the wrong feeling. It sold DISCIPLINE: a
# woman alone in a cold empty street, climbing stairs, training. That earns
# admiration, and admiration is not wanting - you watch it and think "she is
# more disciplined than me", which is a small guilt, not a desire. The source
# jersey film works because he is not working for anything. He simply exists,
# easily, in places that look good, wearing something that marks him as part of
# a world.
#
# So this cut keeps A's palette - warm lamp into blue dawn into first gold, the
# thing that measured saturation 0.490 against the failed film's 0.187 - and
# changes the register from effort to EASE. Four new beats carry it:
#
#   the mirror smile   she likes what she sees, privately, not for anyone
#   the threshold      she steps out of her door into the city: a life starting
#   the reflection     she catches herself in dark glass and slows half a step
#   a living street    a café opening far behind her, so it is a world not a void
#
# And the stairs stop being exertion. She is arriving, not grinding.
#
# Framing rule is upgraded too: not merely "full body" but full body framed so
# SHE LOOKS HER BEST. The camera has to like her. That is the product.
#
#   model      seedance_2_5
#   duration   20            draft 60 credits, full 320
#   usage      leggings-identity-20s-generate.sh      (GO=1 to fire)
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=650f7b1f-9d69-4316-9cc9-3631968386fc       # image_1  MODEL v2, athletic recast
R2=cd1e4c6e-d45f-4e65-b667-34a054955c2a       # image_2  LEGGING flat, 4-panel

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> defines ONE adult female model: her exact identity and face, her strong curvy athletic build, her dark hair in a sleek low ponytail, and her complete outfit and footwear. Its panels show the same person from the front, from behind and in portrait. Preserve her appearance and her build precisely throughout.
<<<image_2>>> defines the exact black legging, laid flat front and back plus two detail panels, including the matte four-way-stretch knit, the wide flat sandwich waistband, the shallow V-seam at the centre front of that waistband, the side pocket on each thigh, the shaping seams and the flatlock stitching. Use this same garment in every shot.
Reference backgrounds and reference-sheet layouts are not part of the film.

STYLE
Premium activewear brand film, live action, normal speed throughout. Cinematic and unhurried, shot on real streets at a real hour, the camera at a respectful distance and always flattering to her. This is not a product demonstration and not a workout film. Natural exposure with real highlight roll-off, slight handheld life, realistic knit texture and skin texture, shallow natural depth of field, warm practical light against cold ambient. One full-frame shot at a time; direct hard cuts between moments.

LIGHTING
Bedroom (0-4.2s), night still outside: ONE warm bedside lamp at low level camera-left, raking across the room so the knit and her skin catch a soft warm edge and most of the room falls into deep shadow; cool blue pre-dawn seeping through a gap in the curtains behind.
Doorway and street (4.2-13.0s): deep blue pre-dawn, the sky not yet lit, sodium streetlights still burning and throwing warm pools onto wet tarmac, a warm spill from a doorway and from a café window far down the street, her breath faintly visible in the cold, everything else in cool blue shadow.
Steps (13.0-16.0s): the sky warming to pale amber at the horizon while the ground stays blue, the first low sun just clearing the buildings behind her and rimming her shoulders and the line of her leg.
Rooftop (16.0-20s): full sunrise, low warm gold directly behind and to one side of her, long shadows, a strong warm rim down her arm and her leg, the city still blue and waking below.

COLOR
True black legging as the constant. Warm lamp amber against deep shadow indoors; deep blue and sodium orange on the street; blue ground under an amber horizon on the steps; gold rim over a blue city at the end. Rich, saturated, strong contrast between warm key and cold shadow. Neutral grade, no bloom.

CAMERA
20 seconds, 7 stages, hard cuts at 2.2 / 4.2 / 7.0 / 10.5 / 13.0 / 16.0s. Handheld but settled: small physical moves and natural hand drift, never shake; level horizon where a horizon exists. Every camera move is a short physical displacement or tilt of stated size; no orbit, no speed change. Framing stated per stage.

PHYSICS
The legging moves as a dense four-way-stretch knit: it stretches at the knee and hip with each step and recovers fully, and the waistband sits flat against her and never rolls, folds or digs in. Cloth settles after each movement. Grounded heel-to-toe steps with real weight and an easy unhurried rhythm. Her ponytail swings with her head and settles. Breath faintly visible outdoors in the cold.

RULES
1. One adult female model, <<<image_1>>>, in every frame from 2.2s onward; her hand alone in the opening stage. No other person is ever near her, in focus, or identifiable - the only other figures are distant, small, out of focus and incidental to the city waking up.
2. Her face, her build and her complete outfit from <<<image_1>>> identical in every stage, and one legging, <<<image_2>>>, throughout. Her strong curvy athletic build is preserved exactly as the reference shows it, in every stage.
3. EVERY WORN SHOT IS FULL BODY IN ITS ENVIRONMENT, head to feet, with the location clearly visible around her, AND FRAMED SO SHE LOOKS HER BEST - a flattering distance and angle, her whole silhouette reading cleanly. NEVER crop to her hips, seat or thighs alone. NEVER a close shot of a body part. NEVER a camera angle that looks furtive or that isolates her body from her face.
4. SHE IS AT EASE, NEVER STRAINING. She is not training, not suffering, not out of breath, not grimacing, not performing for anyone. She moves through her own morning like a woman who feels good and knows how she looks. No effort faces at any point, including on the steps.
5. Her FACE is visible and readable in at least five of the seven stages, and she looks genuinely content in at least two.
6. The waistband is visible and sitting flat wherever her midsection is in frame. One side pocket is readable at least once.
7. Posture and expression throughout: weight on one leg when still, one hip set, shoulders back and down, chin level, spine long, an easy open stride when walking. Self-possessed and unhurried. She never poses for the camera and never smiles at the camera; the one smile in the film is at her own reflection.
8. Clean image: no captions, titles, prices, logos, wordmarks or generated text at any time, and no brand marks on the legging, the bra or the trainers. Graphics are added in editing.
9. Everything plain and unbranded; no signage or readable lettering anywhere in any location.

CHARACTERS
The model — behaviour only: a woman who is up early because the early hour is hers, walking out into a city that is only just waking. She is not on her way to suffer and nobody made her do this. She feels good, she likes how she looks, and that is the whole of her state. Calm, warm, unhurried, entirely inside her own morning.

ACTING TASKS
Bedroom: getting dressed in the dark in a room she knows, with no ceremony. Mirror: a private moment - she sets the waistband, meets her own eyes, and lets herself enjoy it for one beat, the way you do when something fits exactly right. Street: she walks through her own city at the best and emptiest hour of it, looking at what is around her, at ease. The reflection: she catches herself in dark glass, slows half a step because she likes it, and carries on without making anything of it. Rooftop: she has got where she was going, and she stops to take the view in for herself.

ACTION TIMING
0-2.2s — SHOT 1 — THE LEGGING IN LAMPLIGHT, static, 50 degree FOV, 0.8 m, dark bedroom:
Frame one: the black legging lies over the end of an unmade bed in a dark room, one warm lamp raking across it from the left so the matte knit, the wide flat waistband and one thigh pocket catch a soft warm edge and the rest of the room falls into shadow; cool blue pre-dawn shows in a gap in the curtains behind. Her hand enters from the right and lifts the legging towards camera, the knit taking its own weight and the waistband holding its flat line. Camera holds. END STATE: the legging lifted and held, waistband and pocket readable in warm lamplight, room dark behind. Hard cut.

2.2-4.2s — SHOT 2 — THE MIRROR, static, 45 degree FOV, 1.8 m, same bedroom:
Frame one: the model before a tall mirror in the lamplit room, seen in the mirror from mid-thigh up and slightly turned, already in the complete <<<image_1>>> outfit, warm lamplight down one side of her face and body, her face clearly readable. She runs both thumbs around the waistband once, setting it flat against her, turns a few degrees to see her own line, then lifts her eyes to her own in the mirror and lets a small private smile settle - pleased, unhurried, entirely for herself. Camera holds. END STATE: her face warm-lit and content, the flat waistband readable, her eyes on her own reflection. Hard cut.

4.2-7.0s — SHOT 3 — THE THRESHOLD, FULL BODY, handheld, 50 degree FOV, 7 m, camera out in the street:
Frame one: a warm-lit doorway in a dark building front, the blue pre-dawn street in the foreground. The model steps out through it full body, head to feet, into the cold blue air, the warm doorway light behind her edging her shoulders and the line of her leg as she comes forward. She pulls the door to, settles her weight, glances once up the empty street, and sets off toward camera-left with an easy open stride. Camera drifts back 30 cm as she comes. END STATE: her full figure out in the street, warm doorway behind, blue city ahead, walking. Hard cut.

7.0-10.5s — SHOT 4 — THE BLUE STREET, FULL BODY, handheld, 55 degree FOV, 8 m, camera at chest height:
Frame one: the model full body walking along a wide empty street in deep blue pre-dawn, sodium streetlights still on and throwing long warm pools across wet tarmac that hold her reflection, tall buildings receding, a café far down the street with its window warmly lit and one small distant out-of-focus figure setting out chairs under it. 7.0-8.8s: she walks toward and past camera-right, the whole silhouette reading cleanly, waistband flat, her face lit as she crosses a pool of warm streetlight, her eyes moving over the street around her. 8.8-10.5s: the camera pans to follow her on up the street, still full body, the lit café and the blue distance ahead of her. END STATE: her full figure walking up the blue street between warm light pools, the city quietly alive around her. Hard cut.

10.5-13.0s — SHOT 5 — THE REFLECTION, FULL BODY, handheld, 50 degree FOV, 5 m, camera across the pavement:
Frame one: the model full body walking past a long dark shop window that mirrors her and the blue street behind, her reflection travelling with her. She catches her own reflection, slows half a step, turns her head to look at her own line as she passes, and lets the corner of her mouth go - then simply walks on, making nothing of it. The real figure and the reflection both read full length. Camera holds and lets her pass through frame. END STATE: her reflection sliding off the end of the glass as she walks on up the street. Hard cut.

13.0-16.0s — SHOT 6 — THE STEPS, FULL BODY, handheld, 50 degree FOV, 9 m, camera below at the foot:
Frame one: the model full body climbing a long flight of wide stone riverside steps, seen from well below so that the whole flight, the warming amber horizon above and the blue ground are all in frame and she reads head to feet against the sky. She takes the steps easily and unhurried, one hand loose at her side, no strain and no effort face, the knit stretching and recovering at each knee, her ponytail swinging. Camera tilts up 10 degrees to follow her. END STATE: her full figure near the top against a pale amber sky, the first sun just clearing the buildings behind her. Hard cut.

16.0-20s — SHOT 7 — SUNRISE, FULL BODY, static, 45 degree FOV, 8 m:
The model full body at the top, walking the last few steps to a low railing with the city spread out blue and waking below and the first low sun coming in warm from behind one shoulder, rimming her arm and the whole line of her leg. 16.0-17.6s: she arrives, settles her weight onto one leg with that hip set, and rests one hand on the railing. 17.6-20s: she looks out across the city, her face in three-quarter profile catching the warm light, breathes out once faintly visible in the cold, and her expression settles into quiet contentment - the look of someone exactly where she wants to be. She does not turn to camera. END STATE: her full figure held against the sunrise, gold rim down her silhouette, the city blue below, the last frame live.

[Sound design] Quiet location ambience only: room tone and faint fabric 0-4.2s, a door and a cold empty street with far distant traffic 4.2-13.0s, unhurried footsteps on stone 13.0-16.0s, high open air and the faint waking city 16.0-20s. [Dialogue] None. [Music] None — added in editing.

HOLD FOR THE FULL TIMELINE
One identical model from <<<image_1>>> — her face, her strong curvy athletic build and her complete outfit unchanged — and one unchanged black legging from <<<image_2>>>.
The wide flat waistband, its centre-front V-seam and the shaping seams stable wherever they are in frame; the waistband never rolls.
Every worn stage FULL BODY in its location, head to feet, framed to flatter her; never a crop to hips, seat or thighs; never an angle that separates her body from her face.
She is at ease in every stage and never straining; her face readable in at least five, content in at least two; the only smile is at her own reflection.
Each location keeps its stated hour and colour; warm key against cold ambient is the look of the film.
Clean image with no captions and no brand marks; text is added in editing.
The final frame is live, the model full body against the sunrise, looking out — the footage runs to the end.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
echo "prompt chars : ${#PROMPT}"
echo "duration     : 20"
echo "draft        : $DRAFT   (20s: draft 60 credits, full 320)"
echo "references   : 2"
if [ "$GO" != "1" ]; then
  echo
  echo "DRY RUN - nothing submitted. Re-run with GO=1 to fire."
  exit 0
fi

higgsfield generate create seedance_2_5 \
  --prompt "$PROMPT" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 20 \
  --mode omni_reference --draft="$DRAFT" \
  --image "$R1" --image "$R2" 2>&1 | tail -3
