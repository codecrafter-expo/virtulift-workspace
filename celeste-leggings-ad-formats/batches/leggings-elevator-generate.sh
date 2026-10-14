#!/usr/bin/env bash
# Celeste leggings — ELEVATOR colourway film, 15s, six looks, hidden changes.
# Adapted from the source article's "1 JERSEY. 100 OUTFITS." elevator film.
#
#   model      seedance_2_5
#   mode       omni_reference
#   flag       --image            NOT --image-references
#   duration   15                 1080p 9:16  ->  ~180 credits
#                                 --draft=true  ->  ~45 credits
#
# Flaky validator: on "Unsupported validation rules ... supported limits", RESUBMIT unchanged.
# Build the draft flag in one call and VERIFY it before firing in the next.
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

# Six look sheets, generated from the six brand archetypes. Fill these in.
R1=17006b03-a8fa-4d3e-ba5f-9833daab06e9   # image_1  GYM SET         Black + black bra
R2=1997bc1d-e483-4ee6-9769-66899ca617bc   # image_2  CITY STREET     Almond Milk + tonal rib
R3=c643b0e3-c0d3-4ea3-8a63-fa013e3fba55   # image_3  WEIGHTS ROOM    Hot Fudge + matching bra
R4=776bf4a0-da32-405a-8ae9-0ba0ace03308   # image_4  ROOFTOP         Tibetan Red + black hoodie
R5=b563e6e8-fa4b-4893-8cff-756d86010b66   # image_5  ELEVATED CASUAL Carbon + cream open shirt
R6=320bb2a3-c6a0-4558-9737-b9c9f3e3a54a   # image_6  STUDIO          Mood Indigo + long-sleeve
R7=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a   # image_7  LEGGING cut, live PDP hero

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> = GYM SET: black legging, matching black sports bra, white chunky trainers, hair in a high ponytail.
<<<image_2>>> = CITY STREET: almond-cream legging, tonal ribbed fitted top, slim black heeled sandals, small shoulder bag.
<<<image_3>>> = WEIGHTS ROOM: mocha-brown legging, matching mocha sports bra, white trainers, long low ponytail.
<<<image_4>>> = ROOFTOP: brick-red legging, oversized black hoodie worn loose, black chunky trainers.
<<<image_5>>> = ELEVATED CASUAL: charcoal legging, cream open shirt over a plain white top, white low-top trainers.
<<<image_6>>> = STUDIO: deep indigo legging, matching indigo long-sleeve top, cream grip socks, no shoes. This reference also defines the heroine's face.
<<<image_7>>> = LEGGING: defines the cut only — wide flat sandwich waistband with a shallow front V-seam, a side pocket on each thigh, shaping seams, flatlock stitching, full length to the ankle. The cut is identical in all six looks; only the colour changes.
All six images show ONE woman: the same face, the same copper-red hair colour, the same fair complexion and light freckles, the same slim build. Her FACE is identical in every frame; her hairstyle follows whichever look is on screen. Preserve each complete outfit exactly. Reference-sheet panels are not the scene.
Outfit order: <<<image_1>>> (0-2s) → <<<image_2>>> (2.6-4.2s) → <<<image_3>>> (4.8-6.4s) → <<<image_4>>> (7-8.6s) → <<<image_5>>> (9.2-10.8s) → <<<image_6>>> (11.4-15s).

STYLE
Photoreal fashion commercial, live action, normal speed throughout. Brushed-steel elevator cabin, doors open, seen frontally through the passing architecture of a shaft. Natural skin with fine texture, tangible matte four-way-stretch knit, exact legging colours from the references, controlled highlights. The energy comes from continuous architectural travel past a calm, anchored heroine.

LIGHTING
Warm practicals along the cabin ceiling edge and a soft frontal daylight-balanced key fixed to the camera side, so the light on the heroine is identical in every frame regardless of what passes in the foreground. Passing landings carry their own ambient light — cool on gym rubber, daylight on the street, cool on locker metal, warm dusk on the rooftop, warm on pale stone, soft and even in the studio — touching the doorway edges only, never her face or clothes. Shaft gaps between landings are near-black with faint vertical rail highlights.

COLOR
Brushed steel and warm cabin light as the constant bed. The six legging colours are the saturated sequence: black, almond cream, mocha brown, brick red, charcoal, deep indigo - six different colours, none repeated. Landing surroundings shift gym grey → daylight street → cool locker metal → dusk rooftop → warm stone → pale studio. Neutral grade, no bloom.

CAMERA
15 seconds, 11 stages; five hidden cuts inside full occlusions at 2-2.6s, 4.2-4.8s, 6.4-7s, 8.6-9.2s and 10.8-11.4s, no visible cuts. 180 degree shutter. One camera, rigidly mounted to the cabin frame just outside the doorway on the landing side, level, 54 degree FOV, lens height 1.1 m, 4.5 m from the heroine; it travels with the cabin, so the heroine and cabin interior stay anchored at the same size, head position and centre through the entire timeline. Locked: no push, zoom, tilt or angle change.

GEOMETRY AND TRANSITION MECHANISM
Layers from camera to background: foreground — passing landings (door surrounds, side walls with visible depth, floor edges) and thick structural floor slabs between them, with dark shaft gaps above and below each landing; midground — the open cabin doorway, both leaves fully open, its frame fixed in the image; background — the lit cabin interior with the heroine centred at x 50%, torso to camera, feet 0.5 m behind the threshold. All foreground architecture travels UPWARD at one constant speed, as though the cabin descends past floors. Each floor slab is tall enough to cover her from shoes to head; while it fully covers her, for at least 6 frames, the hidden cut to the next look sits inside those frames; the new complete look and its new stance are already in place as the slab's trailing edge clears her. Nothing on her body changes on screen; the change is an architectural masked edit. The final landing decelerates and stops with its floor level with the cabin floor.

PHYSICS
Constant upward speed of the passing structures with sharp edges and correct parallax: foreground landings move faster in frame than the deeper shaft rails. She stands on the cabin floor with small natural shifts only. The legging's waistband sits flat and never rolls; the knit stretches at the knee with each weight shift and recovers. Bags hang by gravity; cloth settles after each adjustment. At 12.6-15s her steps have heel-to-toe contact on the cabin floor and on the studio landing, the long-sleeve and legging moving with stable legs.

RULES
1. Exactly one person, the <<<image_6>>> heroine, in every frame, 0-15s. She is inside the cabin until 12.6s.
2. Look windows as in Outfit order. Each look is complete from its first uncovered frame — legging, top, footwear and accessories together — and nothing from a previous look remains: the black bra and high ponytail exist only 0-2s; the heeled sandals and shoulder bag only 2.6-4.2s; the mocha set only 4.8-6.4s; the brick-red legging and oversized hoodie only 7-8.6s; the cream open shirt only 9.2-10.8s; the grip socks only from 11.4s.
3. THE LEGGING CUT IS THE CONSTANT: <<<image_7>>> in all six looks — same wide flat waistband, same side pocket on each thigh, same shaping seams, same full length. ONLY THE COLOUR CHANGES, and every look is a different colour. Never a different cut, never a crop, never a flare.
4. Six distinct stances, one per look, each fully established before its slab clears: 0-2s weight on one leg, hands relaxed; 2.6-4.2s upright and square, one hand on the bag strap; 4.8-6.4s one hip set, arms loose; 7-8.6s hands in the hoodie pocket; 9.2-10.8s one hand holding the open shirt edge; 11.4-12.6s squared and ready to step out. Screen position, scale and head position identical across all six.
5. The waistband and at least one side pocket are visible and readable in every uncovered frame; bags on the shoulder or in the hand, never across the torso.
6. Landing sequence, one per look: grey gym rubber and racked plates (0-2s), daylight street with pale paving (2.6-4.2s), cool locker metal (4.8-6.4s), dusk rooftop with a low city skyline (7-8.6s), warm pale stone lobby (9.2-10.8s), soft pale studio with a rolled mat (final, 11.4-15s). Doors fully open throughout. Everything plain and unbranded: no logos, no wordmarks, no signage, no printed graphics, and no waistband logo or care-tag text on the legging.
7. Final expression lock, 11.4-15s: calm and composed with a small unforced smile, lips resting gently together, breathing below the threshold of visibility, shoulders still; she registers the stop and leaves.
8. Text appears only at 12.6-15s: a compact two-line caption, PICK YOUR COLOUR. above SHOP NOW, in clear space on the right side of frame, away from her face and the legging. No other captions or watermarks.

CHARACTERS
The heroine — behaviour only: calmly riding the elevator, waiting for her floor; confident, relaxed presence; a different resting stance in each look.

ACTING TASKS
Task: wait for her floor without filling the time. Small spontaneous responses to the passing landings — eyes following an edge, a shift of weight, a hand brushing the waistband, a glance at a side pocket — each different, none repeated across looks; nothing performed; blinks alive. 11.4-12.6s: she registers the arrival quietly. 12.6-15s: she simply leaves; no look to camera, no pose.

ACTION TIMING
0-2s — SHOT 1 — GYM SET, fixed frontal full body, 4.5 m:
Frame one: she stands centred in the cabin in the complete <<<image_1>>> look, weight on one leg, hands relaxed; the first landing — grey gym rubber with racked plates — is already moving upward in the foreground, its doorway edges and floor level visibly passing the cabin. Her eyes follow the landing up → she holds the stance. END STATE: full gym look visible, black legging waistband and side pocket readable; the next thick floor slab has entered from the bottom edge; continuous travel established.

2-2.6s — SHOT 2 — FIRST FLOOR PASS:
The solid slab rises across her shoes → legs → torso → head and covers her completely; hidden cut to the complete <<<image_2>>> look in its upright stance inside the covered frames; the slab's trailing edge clears her from head down as the daylight street landing enters from below. END STATE: complete street look revealed — almond-cream legging, tonal rib top, heeled sandals, shoulder bag — already in the upright stance, same position and proportions; black bra and trainers gone.

2.6-4.2s — SHOT 3 — CITY STREET: the street landing continues upward past the doorway without pausing. Upright, shoulders square, one hand on the bag strap. One small spontaneous response — a glance at the paving sliding past → back to centre. END STATE: stance held; the next slab rises from below at the same speed.

4.2-4.8s — SHOT 4 — SECOND FLOOR PASS: slab covers her completely; hidden cut to <<<image_3>>>; the trailing edge clears her as the cool locker-metal landing enters. END STATE: mocha set fully revealed, one hip set, arms loose.

4.8-6.4s — SHOT 5 — WEIGHTS ROOM: the locker landing travels upward. One small response — a hand brushes the flat waistband → settles. END STATE: stance held; next slab entering.

6.4-7s — SHOT 6 — THIRD FLOOR PASS: slab covers her; hidden cut to <<<image_4>>>; trailing edge clears her as the dusk rooftop landing enters. END STATE: oversized black hoodie over the black legging, hands in the hoodie pocket.

7-8.6s — SHOT 7 — ROOFTOP: the dusk rooftop and low skyline travel upward. One small response — eyes follow the skyline edge up. END STATE: stance held; next slab entering.

8.6-9.2s — SHOT 8 — FOURTH FLOOR PASS: slab covers her; hidden cut to <<<image_5>>>; trailing edge clears her as the warm stone lobby enters. END STATE: cream open shirt over the white top, charcoal legging, one hand holding the shirt edge.

9.2-10.8s — SHOT 9 — ELEVATED CASUAL: the stone lobby travels upward. One small response — a glance down at the side pocket. END STATE: stance held; final slab entering.

10.8-11.4s — SHOT 10 — FIFTH FLOOR PASS: slab covers her; hidden cut to <<<image_6>>>; trailing edge clears her as the pale studio landing enters from below. END STATE: indigo legging and matching long-sleeve, cream grip socks, squared and ready.

11.4-15s — SHOT 11 — ARRIVAL AND EXIT, same fixed composition:
The pale studio landing continues upward → decelerates smoothly → stops with its floor level with the cabin floor at about 12.4s; all architectural motion settles. She registers the stop with a quiet composed face, small unforced smile, shoulders still. From 12.6s she walks out across the threshold onto the studio floor → turns her path toward screen-left → leaves the frame at the left edge; comfortable foot spacing, grounded steps, the legging moving with stable legs. 12.6s: PICK YOUR COLOUR. above SHOP NOW appears compact in clear space on the right and holds to the end. END STATE: she has exited screen-left; the stationary open elevator and the caption remain visible through the final frame.

[Sound design] Subtle continuous elevator motion: low hum and cable tone through 0-12.4s, fading as the landing settles. [Timed accents] Mechanical passes synchronised with each slab crossing at 2, 4.2, 6.4, 8.6 and 10.8s; a soft arrival chime at 12.4s. [SFX] Natural footsteps synchronised with each visible step at 12.6-15s, light fabric movement; her breathing is inaudible. [Dialogue] None.

HOLD FOR THE FULL TIMELINE
One heroine with <<<image_6>>> identity throughout; exactly one person in the film.
Six looks in order, each unchanged while visible, accessories and footwear exclusive to their look.
The <<<image_7>>> legging CUT is identical in all six — same waistband, same side pockets, same seams, same full length — and ONLY THE COLOUR CHANGES: black, almond cream, mocha, brick red, charcoal, indigo - six different colours.
Six distinct stances, each in place before its slab clears.
Foreground floors move upward; heroine, cabin and camera stay anchored and centred until the exit.
Outfit changes only while a slab fully covers her; on screen nothing on her body ever transforms.
Camera locked and level; the only walk is the final exit toward screen-left; final face calm, lips together.
Everything plain and unbranded; no waistband logo, no care-tag text; caption only at 12.6-15s.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
echo "prompt chars : ${#PROMPT}"
echo "duration     : 15"
echo "draft        : $DRAFT"
echo "references   : 7"
if [ "$GO" != "1" ]; then
  echo
  echo "DRY RUN - nothing submitted. Re-run with GO=1 to fire."
  exit 0
fi

higgsfield generate create seedance_2_5 \
  --prompt "$PROMPT" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 15 \
  --mode omni_reference --draft="$DRAFT" \
  --image "$R1" --image "$R2" --image "$R3" \
  --image "$R4" --image "$R5" --image "$R6" --image "$R7" 2>&1 | tail -3
