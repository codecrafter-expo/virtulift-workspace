#!/usr/bin/env bash
# Celeste leggings — IDENTITY films, 12s, five shots, four hard cuts.
# Two variants of the same structure, both rebuilt after the hard-cut draft
# failed by selling a spec sheet instead of a feeling.
#
#   A  THE EARLY HOUR    warm lamp -> deep blue dawn -> first gold
#      sells: discipline, solitude, the work nobody sees
#   B  GOLDEN TO BLUE    low gold -> violet dusk -> blue hour city
#      sells: arrival, being seen, entirely at home in herself
#
# What changed from the draft that missed, and why:
#   - every location now has an HOUR and a colour. The flat "bright overcast
#     midday" I asked for last time is the single biggest reason it had no mood.
#   - she has a FACE and a reason to be there. The previous film had no face in
#     any frame, from over-applying our own note that face-first OPENINGS sell
#     nothing - which is not the same as never showing a person.
#   - every worn shot is full-body and environmental. The previous one cropped
#     to the seat four times and read as an anatomy study rather than an ad.
#   - product proof is ONE beat, the way the source gives the 54 one close-up
#     rather than nine seconds of demonstration.
#
#   usage: leggings-identity-generate.sh A|B      (GO=1 to fire)
#   cost:  12s draft 36 credits, full 192
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=650f7b1f-9d69-4316-9cc9-3631968386fc       # image_1  MODEL v2, athletic recast
R2=cd1e4c6e-d45f-4e65-b667-34a054955c2a       # image_2  LEGGING flat, 4-panel

VARIANT="${1:-A}"

# ---------------------------------------------------------------- shared head
read -r -d '' HEAD <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> defines ONE adult female model: exact identity and face, her build, her dark hair worn in a sleek low ponytail, and her complete outfit and footwear. Its panels show the same person from the front, from behind and in portrait. Preserve her appearance and her build precisely throughout.
<<<image_2>>> defines the exact black legging, laid flat front and back plus two detail panels, including the matte four-way-stretch knit, the wide flat sandwich waistband, the shallow V-seam at the centre front of that waistband, the side pocket on each thigh, the shaping seams and the flatlock stitching. Use this same garment in every shot.
Reference backgrounds and reference-sheet layouts are not part of the film.

STYLE
Short premium activewear campaign, live action, normal speed throughout. Shot like a brand film rather than a product demonstration: real locations with real atmosphere, the camera at a respectful distance, the garment read as part of a whole silhouette in a real place. Natural exposure with real highlight roll-off, slight handheld life, realistic knit texture and skin texture, shallow natural depth of field. One full-frame shot at a time; direct hard cuts between separately filmed moments.

CAMERA
12 seconds, 5 stages, hard cuts at 2.0 / 3.6 / 7.4 / 10.0s. Handheld but settled: small physical moves and natural hand drift, never shake; level horizon where a horizon exists. Every camera move is a short physical displacement or tilt of stated size; no orbit, no speed change. Framing stated per stage.

PHYSICS
The legging moves as a dense four-way-stretch knit: it stretches at the knee and hip with each step and recovers fully, and the waistband sits flat against her and never rolls, folds or digs in. Cloth settles after each movement. Grounded heel-to-toe steps with real weight; her hair moves with her head and settles. Breath is visible only where the stage says so.

RULES
1. One adult female model, <<<image_1>>>, in every frame from 1.2s onward; her hand alone in the opening stage. Nobody else in frame at any time.
2. Her face, her build and her complete outfit from <<<image_1>>> are identical in every stage, and one legging, <<<image_2>>>, throughout. Her build in particular is preserved exactly as the reference shows it.
3. EVERY WORN SHOT IS FULL BODY IN ITS ENVIRONMENT — head to feet, with the location clearly visible around her. NEVER crop to her hips, seat or thighs alone. NEVER a close shot of a body part. The legging is read as part of a whole silhouette in a real place.
4. Her FACE is visible and readable in at least three of the five stages. She is a person with somewhere to be, not a mannequin and not an anatomy study.
5. The waistband is visible and sitting flat wherever her midsection is in frame. One side pocket is readable at least once.
6. Posture and expression throughout: weight on one leg when still, one hip set, shoulders back and down, chin level, spine long. Self-possessed, unhurried, entirely at ease. She is never posing for the camera, never smiling at the camera, and never looking lost.
7. Clean image: no captions, titles, prices, logos, wordmarks or generated text at any time, and no brand marks on the legging, the bra or the trainers. Graphics are added in editing.
8. Everything plain and unbranded; no signage or readable lettering anywhere in any location.
EOF

# ---------------------------------------------------------------- variant A
read -r -d '' VAR_A <<'EOF'
LIGHTING
Bedroom (0-3.6s), night still outside: ONE warm bedside lamp at low level, camera-left, raking across the room so the knit catches a soft warm edge and most of the room falls into deep shadow; cool blue pre-dawn seeping through a gap in the curtains behind.
Street (3.6-7.4s): deep blue pre-dawn, the sky not yet lit, sodium streetlights still burning and throwing warm pools onto wet tarmac, her breath visible in the cold air, everything else in cool blue shadow.
Steps and river (7.4-10.0s): the sky warming to pale amber at the horizon while the ground stays blue; the first low sun just clearing the buildings behind her and rimming her shoulders.
Rooftop (10.0-12s): full sunrise, low warm gold directly behind and to one side of her, long shadows, a warm rim along her arm and the line of her leg, the city still blue below.

COLOR
True black legging as the constant. Warm lamp amber against deep shadow indoors; deep blue and sodium orange on the street; blue ground under an amber horizon on the steps; gold rim over a blue city at the end. Rich, saturated, high contrast between warm key and cold shadow. Neutral grade, no bloom.

CHARACTERS
The model — behaviour only: she is up before the city is, going to train. Nobody is watching and nobody made her do it. Calm, awake, unhurried, entirely inside her own morning. Everyday purpose, relaxed mouth, natural blinks.

ACTING TASKS
Bedroom: this is a routine she has done a thousand times - no ceremony, no performance, just a woman getting dressed in the dark because she has decided to. Street: she is walking to the gym, cold, awake, in no hurry and in no doubt. Rooftop: she has arrived somewhere and she stops to look at it; the stop is for her, not for the camera.

ACTION TIMING
0-2.0s — SHOT 1 — THE LEGGING IN LAMPLIGHT, static, 50 degree FOV, 0.8 m, dark bedroom:
Frame one: the black legging lies over the end of an unmade bed in a dark room, one warm lamp raking across it from the left so the matte knit, the wide flat waistband and one thigh pocket catch a soft warm edge and the rest of the room falls away into shadow; cool blue pre-dawn light shows in a gap in the curtains behind. Her hand enters from the right and lifts the legging towards camera, the knit taking its own weight and the waistband keeping its flat line. Camera holds. END STATE: the legging lifted and held, waistband and pocket readable in warm lamplight, room dark behind. Hard cut.

2.0-3.6s — SHOT 2 — THE MIRROR, static, 45 degree FOV, 1.6 m, same bedroom:
Frame one: the model standing before a tall mirror in the lamplit room, seen in the mirror from the waist up and slightly turned, already in the complete <<<image_1>>> outfit, her face lit warm from one side and clearly readable. She runs both thumbs around the waistband once, setting it flat against her, then lifts her eyes to her own in the mirror and holds them for a beat. Camera holds. END STATE: her face and the flat waistband both readable in warm lamplight, her eyes on her own reflection. Hard cut.

3.6-7.4s — SHOT 3 — BLUE DAWN STREET, FULL BODY, handheld, 55 degree FOV, 6 m, camera at chest height:
Frame one: the model full body, head to feet, walking along an empty city street in deep blue pre-dawn, sodium streetlights still on and throwing warm pools across wet tarmac, her breath visible in the cold, closed shopfronts and parked cars receding behind her. 3.6-5.2s: she walks toward and past camera-left, the whole silhouette reading, waistband flat, her face lit by a passing streetlight pool. 5.2-7.4s: camera pans to follow her away up the street, still full body, the empty road and the blue sky ahead of her. END STATE: her full figure walking away up the blue street between warm light pools. Hard cut.

7.4-10.0s — SHOT 4 — THE STEPS, FULL BODY, handheld, 50 degree FOV, 8 m, camera low at the foot of the steps:
Frame one: the model full body climbing a long flight of stone riverside steps, seen from below so the warming amber horizon is behind and above her and the ground is still blue; she takes the steps steadily, two at a time, the knit stretching and recovering at each knee. Camera tilts up 10 degrees to follow her. END STATE: her full figure near the top of the steps against a pale amber sky, the first sun just clearing the buildings behind her. Hard cut.

10.0-12s — SHOT 5 — SUNRISE, FULL BODY, static, 45 degree FOV, 7 m:
The model full body at the top, stopping at a low railing with the city spread out blue below and the first low sun coming in warm from behind one shoulder, rimming her arm and the line of her leg. She settles her weight onto one leg, one hip set, hands loose at the railing, and looks out across the city, her face in three-quarter profile catching the warm light. She breathes out once, visible in the cold. No turn to camera. END STATE: her full figure held against the sunrise, the city blue below, the last frame live.

[Sound design] Quiet location ambience only: room tone and faint fabric 0-3.6s, cold empty street with distant traffic 3.6-7.4s, footsteps on stone 7.4-10.0s, high open air and faint city 10.0-12s. [Dialogue] None. [Music] None — added in editing.
EOF

# ---------------------------------------------------------------- variant B
read -r -d '' VAR_B <<'EOF'
LIGHTING
Apartment (0-3.6s), late afternoon: low golden sun coming through a tall window camera-left in hard warm bars, dust in the air, deep warm shadow everywhere the sun does not reach, a warm bounce off a pale wall.
Street (3.6-7.4s): the sun low and directly down the length of the street behind her, long shadows stretching toward camera, a strong warm rim along her shoulders and legs, shopfront glass throwing gold back, the shaded side of the street cool by contrast.
Stairwell (7.4-10.0s): dusk, the sky gone violet-pink above an open rooftop stair, warm stairwell light spilling from below, the two colours meeting on her.
Rooftop (10.0-12s): blue hour proper, a deep blue sky holding the last warm band at the horizon, the city's windows and street lights coming on in points below her, a faint warm spill from the doorway behind.

COLOR
True black legging as the constant. Hard gold and deep warm shadow indoors; gold rim over a cool shaded street; violet and warm amber meeting in the stairwell; deep blue with warm window points at the end. Rich, saturated, strong warm-to-cool contrast. Neutral grade, no bloom.

CHARACTERS
The model — behaviour only: she is going somewhere she wants to be, at the best hour of the day, and she knows exactly how she looks. Not hurrying, not performing, not seeking anyone's attention. Everyday purpose, relaxed mouth, natural blinks.

ACTING TASKS
Apartment: getting ready, late afternoon, in no rush. Street: she is walking through her own city and it belongs to her; she looks at what is around her, not at the camera. Rooftop: she has got where she was going and she stops to take in the view, for herself.

ACTION TIMING
0-2.0s — SHOT 1 — THE LEGGING IN GOLDEN BARS, static, 50 degree FOV, 0.8 m, warm apartment:
Frame one: the black legging lies folded over the arm of a chair in hard low golden sunlight, bars of warm light falling across the matte knit so the wide flat waistband, the V-seam and one thigh pocket catch the gold while the room behind falls into deep warm shadow, dust turning in the light. Her hand enters from the right and lifts it, the knit taking its own weight. Camera holds. END STATE: the legging lifted into the gold, waistband and pocket readable, the room dark warm behind. Hard cut.

2.0-3.6s — SHOT 2 — THE MIRROR, static, 45 degree FOV, 1.6 m, same apartment:
Frame one: the model standing before a tall mirror in a bar of low golden light, seen in the mirror from the waist up and slightly turned, already in the complete <<<image_1>>> outfit, half her face in warm sun and half in shadow and clearly readable. She runs both thumbs around the waistband once, setting it flat, then lifts her eyes to her own in the mirror and holds them for a beat, the corner of her mouth settling. Camera holds. END STATE: her face and the flat waistband both readable in hard gold, her eyes on her own reflection. Hard cut.

3.6-7.4s — SHOT 3 — GOLDEN STREET, FULL BODY, handheld, 55 degree FOV, 6 m, camera at chest height:
Frame one: the model full body, head to feet, walking down a city street with the low sun directly behind her at the end of the road, a strong gold rim along her shoulders and the length of her legs, her long shadow stretching toward camera, the shaded buildings cool on either side. 3.6-5.2s: she walks toward camera, the whole silhouette reading, waistband flat, her face lit by bounce from the shopfronts, eyes level and ahead. 5.2-7.4s: she passes camera-right and the camera pans to follow her away down the gold corridor of the street. END STATE: her full figure walking away into the low sun, rim-lit, shadow long behind her. Hard cut.

7.4-10.0s — SHOT 4 — THE STAIR, FULL BODY, handheld, 50 degree FOV, 7 m, camera below her on the stair:
Frame one: the model full body climbing an open rooftop stair at dusk, seen from below against a violet-pink sky, warm light spilling up from the stairwell behind her and meeting the cool sky on her shoulders; she climbs steadily, the knit stretching and recovering at each knee, one hand light on the rail. Camera tilts up 10 degrees to follow her. END STATE: her full figure near the top against the violet sky, warm from below and cool from above. Hard cut.

10.0-12s — SHOT 5 — BLUE HOUR ROOFTOP, FULL BODY, static, 45 degree FOV, 7 m:
The model full body at a rooftop railing at blue hour, the city below her with its windows and street lights coming on in warm points, a deep blue sky holding one last warm band at the horizon, a faint warm spill from the doorway behind her. She settles her weight onto one leg, one hip set, hands resting on the railing, and looks out over the city, her face in three-quarter profile against the blue. No turn to camera. END STATE: her full figure held against the blue-hour city, the lights coming on below, the last frame live.

[Sound design] Quiet location ambience only: room tone and faint fabric 0-3.6s, warm street with distant traffic and far voices 3.6-7.4s, footsteps on metal stair 7.4-10.0s, high open air and faint city below 10.0-12s. [Dialogue] None. [Music] None — added in editing.
EOF

# ---------------------------------------------------------------- shared tail
read -r -d '' TAIL <<'EOF'
HOLD FOR THE FULL TIMELINE
One identical model from <<<image_1>>> — her face, her build and her complete outfit unchanged — and one unchanged black legging from <<<image_2>>>.
The wide flat waistband, its centre-front V-seam and the shaping seams stable wherever they are in frame; the waistband never rolls.
Every worn stage FULL BODY in its location, head to feet; never a crop to hips, seat or thighs.
Her face visible and readable in at least three stages; posture asymmetric and self-possessed throughout; she never poses for or smiles at the camera.
Each location keeps its own stated hour and colour; the warm-to-cool contrast is the look of the film.
Clean image with no captions and no brand marks; text is added in editing.
The final frame is live, the model full body, looking out — the footage runs to the end.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

case "$VARIANT" in
  A) BODY="$VAR_A" ;;
  B) BODY="$VAR_B" ;;
  *) echo "variant must be A or B"; exit 1 ;;
esac

PROMPT="$HEAD

$BODY

$TAIL"

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
echo "variant      : $VARIANT"
echo "prompt chars : ${#PROMPT}"
echo "duration     : 12"
echo "draft        : $DRAFT"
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
  --duration 12 \
  --mode omni_reference --draft="$DRAFT" \
  --image "$R1" --image "$R2" 2>&1 | tail -3
