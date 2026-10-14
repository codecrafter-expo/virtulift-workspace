#!/usr/bin/env bash
# Celeste leggings — DESK UNBOXING, 15s, four stages, three hard cuts.
# Adapted from the source article's HIGGS desk-unboxing film.
#
# STRUCTURAL TRANSLATION
#   three jerseys          -> three real colourways: Black, Tibetan Red, Almond Milk
#                             (the source's dark / rich / light trio)
#   the crest lock         -> the waistband V-seam and the side pocket. A legging
#                             carries no printed mark, so the thing that must never
#                             drift is its CONSTRUCTION.
#   "look at the crest"    -> "look at the pockets", and a phone goes in. Pockets are
#                             the most mentioned feature in this product's reviews
#                             at 1,263, and it is the one claim a static cannot fake.
#
# THE DRAPE IS DIFFERENT AND MATTERS. A shirt held at one shoulder hangs in a
# diagonal with the far shoulder dropped. Leggings held by one side of the
# waistband hang as a long narrow column: the waistband is the only high point,
# the two legs fall together and swing apart on a shake, the ankle cuffs are the
# low points. Describing it as a shirt's drape would render it wrong.
#
# VOICE: no audio reference supplied, so generate_audio invents one from the
# VOICE block. Pass --audio <id> to pin a real voice if one is ever recorded.
#
#   duration   15      draft 45 credits, full 240
#   usage      leggings-unboxing-desk-generate.sh        (GO=1 to fire)
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=9c136b75-cd5c-4c81-b16d-6c3f59ee1ea3   # image_1  PACKAGING   branded, closed + open
R2=34d196b7-3af4-41c9-898e-67b1bdc4d622   # image_2  BLACK       folded, front + back
R3=dc13b5f3-8393-41d7-b7da-95fc24ccc368   # image_3  TIBETAN RED folded, front + back
R4=3451570e-54c9-4702-ad06-673c8e3b868d   # image_4  ALMOND MILK folded, front + back
R5=cd1e4c6e-d45f-4e65-b667-34a054955c2a   # image_5  waistband + pocket detail

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> = the packaging only: warm ivory rigid apparel box, closed in one panel and open and empty with its lid hinged upright in the other, ivory interior, pale ivory tissue. It carries the brand mark exactly as the reference draws it - a flowing calligraphic C with an L rising through it and a small heart where the strokes cross, in warm greige-taupe, with CELESTE L'AMOUR letterspaced beneath it - on the lid and again inside the upright lid. Reproduce that mark and that wording exactly, never redrawn, never re-lettered, never misspelled. Both panels show the SAME box. Packaging identity only; the film's box holds the three garments below.
<<<image_2>>> = one pair of TRUE BLACK high-waisted full-length leggings, folded into a flat rectangle; its sheet shows the front and the back of the SAME folded garment side by side.
<<<image_3>>> = one pair of DEEP WARM BRICK-RED leggings, folded the same way; front and back of the SAME garment.
<<<image_4>>> = one pair of PALE WARM ALMOND-CREAM leggings, folded the same way; front and back of the SAME garment.
<<<image_5>>> = the construction detail only: the wide flat sandwich waistband with its shallow centre-front V-seam, and the side pocket with its opening and flatlock stitching. This is the exact construction on every pair — reproduced as drawn, in each pair's own colour, never redrawn.
Reference backgrounds and sheet layouts are not the scene. Exactly these three garments appear, unaltered. All three are the same size, the same cut and the same full ankle length; only the colour differs.

STYLE
A young woman's home unboxing recorded on a phone in her left hand: first-person desk view, casual, the camera breathing with her body. A warm, tidy desk in daylight. REAL SKIN ON THE HAND: visible pores and fine creases across the knuckles, natural nail shape with no gloss, faint veins on the back of the hand, slight unevenness in tone, the small natural asymmetry of a real hand. No smoothing, no airbrushing, no waxy or plastic finish; exactly five fingers, correctly jointed, in every frame. REAL FABRIC: the knit shows its fibre and a matte surface that catches the light unevenly across folds and creases, never a flat painted-on colour, with soft fold shadows and slight surface fuzz. Real board grain and tissue crinkle, true garment colours. Phone look: everything in focus front to back, phone contrast, mild highlight clipping, no cinematic blur and no grade. Normal speed, hard cuts with short editorial jumps.

VOICE
A young woman, warm bright mid-range around 200 Hz with a lively 170-260 Hz range, fast and articulate, about 4.5 syllables per second, phrases running together with breath-pauses only. Anticipation, small delight, then explaining. Close phone microphone in this room: present, a short desk-and-wall reflection, light phone level control. One voice, same energy in every line. No accent affectation, no announcer delivery, no sing-song.

LIGHTING
Warm afternoon daylight from a window off frame-right, slightly above desk level, as the only key; soft shadows fall left; a white wall bounces gentle fill. Same light in every stage.

COLOR
Pale oak desktop, white wall, warm wood floor, kraft paper and pale ceramics as the bed; the ivory box and the black, brick-red and almond-cream leggings are the product colours and stay true — the almond stays a warm cream and never goes white, the red stays a deep brick and never goes pink. Natural grade, phone contrast, no bloom.

CAMERA
15 seconds, 4 stages, hard cuts at 2 / 5 / 8s; 8-15s is one continuous take. Phone in her left hand above the near desk edge, 0.6 m up, looking down 50-60 degrees, 70 degree FOV; the plain white wall enters the top of frame, the near desk edge sits along the bottom. Each stage has small physical moves — a lean in, a drift back, a tilt following the hand — with living handheld micro-motion, never shake. The camera never comes closer than 0.5 m to a garment.

GEOMETRY
A pale oak desk with slim tapered legs on a warm wood floor with nothing on it; behind the desk a plain white wall with nothing on it. Dressing, fixed in every stage, only along the far edge, all unbranded: far-left a small cream ceramic vase holding one dried stem and a stack of two closed plain notebooks; far centre a closed kraft-cover sketchbook with a single wooden pencil on it and a small pale ceramic dish; far-right a plain matte off-white mug with no print and a white ceramic cup of pencils. The near two-thirds of the desktop is clear oak — the working area. She sits at the near edge, below frame; her head, face and torso stay out of frame. Her RIGHT forearm and hand enter from the lower-right corner and do all the handling; the left hand holds the phone and never appears. Inside the closed box, top to bottom: black, brick-red, almond-cream, folded waistband-up; pale ivory tissue as two overlapping flaps. Tabletop map for 5-15s: black at x 25%, brick-red at x 50%, almond-cream at x 75%, folded waistband-up in a row across the centre depth, each folded rectangle about 30 cm wide; the open box at x 80-100% at the far-right of the working area. The lid hinges at the BACK edge.

PHYSICS
The box has weight: board drag and a soft thump on set-down. The lid pivots on its rear hinge, stays attached and stands upright. Tissue folds hold their creases.
THE LEGGINGS DRAPE AS LEGGINGS, NOT AS A SHIRT. Folded, they hold their rectangle and move only under the hand. Lifted by one side of the waistband, a pair hangs as a LONG NARROW COLUMN: the held waistband is the only high point and stays roughly level across its width, the two legs fall straight down close together in soft vertical folds, the ankle cuffs are the lowest points and swing slightly, and the knit's weight pulls the whole garment long rather than wide. On a shake the two legs separate and swing apart, then fall back together. Never spread flat like a sheet, never hung like a shirt with a dropped shoulder, never twisted into a knot.
Set down, a pair lands in a soft heap and flattens only where the hand smooths it. One right hand, five fingers, believable grips. Everything stays where it is unless the hand moves it.

RULES
1. One right hand, one box, three pairs of leggings, the fixed dressing — nothing else on the desk; nothing on the wall; bare wood floor.
2. Each colourway is its own garment and keeps its colour, its full ankle length and its cut in every frame. All three are the same cut; only the colour differs.
3. CONSTRUCTION LOCK: every pair carries <<<image_5>>> exactly — the wide flat sandwich waistband, its shallow centre-front V-seam, and a side pocket on each thigh with its flatlock stitching — in that pair's own colour. It bends with the fabric but never changes shape or position, in any frame, at any distance. No pair ever appears without its waistband V-seam or its pockets.
4. Layout continuity follows the tabletop map; the dressing never moves.
5. Fingers stay clear of the waistband seam and the pocket openings; grips land on the waistband edge, the hem and the folded corners.
6. Word-to-touch sync at 5-8s: the fingertip is on the BLACK pair when "black" is spoken, on the BRICK-RED when "red" is spoken, on the ALMOND-CREAM when "almond" is spoken — the touch and the word land on the same beat.
7. The ONLY branding anywhere in the image is the <<<image_1>>> mark and the words CELESTE L'AMOUR on the box lid and inside the lid, spelled exactly that way. No readable text, logos, printed labels, care tags or brand marks anywhere else - not on the garments, not on the dressing, not on the walls. Lower-left desktop clear from 0-15s for the caption added in editing.
8. The brand in the voiceover is pronounced /suh-LEST/ — two syllables, stress on the second, like "celeste".

ACTING TASKS
Show a friend what arrived — quick, bright, half a step ahead of the hand. The hand lands on the thing being named; nothing sold to camera. 8-15s: she is holding a pair of leggings the way anyone holds something they just pulled out — one-handed by the waistband, letting them fall long, giving them a shake to see the length — then slides her phone into the thigh pocket to show it fits, puts them back and tidies them with her hand while she finishes talking.

ACTION TIMING
0-2s — SHOT 1 — BOX ARRIVES, desk wide:
First frame: the closed ivory box already sliding in from the near edge under her right hand, deboss upright. She pushes it to centre → soft thump → camera dips 5 cm with her lean → thumb settles under the front lid edge. END STATE: closed box at centre, thumb under the lid edge. Hard cut.

2-5s — SHOT 2 — OPEN AND REVEAL, camera leaning in:
2-3.2s: the hand lifts the lid on its rear hinge → lid upright; camera tilts up 5 degrees. 3.2-4.2s: left tissue flap folded out → right flap folded out. 4.2-5s: the hand withdraws to the box edge; camera leans in 10 cm; the BLACK pair on top, its waistband and one pocket readable, the brick-red and almond-cream edges beneath. END STATE: open box, lid upright, three folded pairs inside, black on top. Hard cut.

5-8s — SHOT 3 — THREE COLOURS, desk wide, camera settling back 10 cm:
First frame, editorial jump: the box sits empty at far-right with its lid upright; the black, brick-red and almond-cream pairs lie folded waistband-up at x 25 / 50 / 75%, each about 30 cm wide, filling the working area, each one's waistband and V-seam readable. 5.0s: a fingertip taps the folded corner of the BLACK on "black". 5.9s: the fingertip moves right and taps the BRICK-RED on "red". 6.8s: it taps the ALMOND-CREAM on "almond". 7.2-8s: the hand slides back left and hovers over the black. END STATE: three colourways separate and readable, hand over the black. Hard cut.

8-15s — SHOT 4 — LIFT, LOOK, POCKET, PUT BACK, one continuous take, camera holding 0.6 m from the fabric:
8-9.2s: the hand takes the BLACK pair by one side of its waistband → lifts it → the leggings fall open under their own weight into a long narrow column, waistband level at the top as the only high point, both legs hanging straight down close together in soft vertical folds, ankle cuffs lowest and swinging once; the plain white wall soft behind; the camera tilts up and holds at a medium distance with the whole garment from waistband to ankles in frame.
9.2-10.2s: she gives them one small shake → the two legs separate and swing apart, then fall back together → the fabric resettles long, never flat, never spread out.
10.2-12s: she brings the waistband and one thigh back toward the lens on "pockets" and slides her phone into the side pocket in one movement, the pocket opening and the flatlock stitching steady and in focus, the phone sitting flat inside against the leg.
12-13s: she lowers the pair onto its spot at x 25% → it lands in a soft heap → the camera tilts down with it, no cut, and drifts back 15 cm as she sits back.
13-14.2s: the hand flattens the heap — the palm smooths the body flat once, fingers straighten the folded corner and square the waistband → the black lies roughly rectangular again beside the brick-red and the almond-cream.
14.2-15s: the hand slides to the lower-right corner and rests with small natural movement to the end. END STATE: three pairs in their row, box far-right, dressing along the far edge, hand at the corner, lower-left desktop clear to the last frame.

[Voiceover] The VOICE above, off camera, fast and bright. Exact lines only:
0-2s: "Okay, look what just came."
2-5s: "Celeste leggings. Three pairs. Let me get this open."
5-8s: "Black, red, almond. And this one, wait."
8-11s: "Look how those fall. And the pockets."
11-15s: "An actual phone fits. Pick your colour, link's right below."
[SFX] Board drag and soft thump, lid pivot, tissue rustle at 3.2-4.2s, three soft fabric taps at 5.0 / 5.9 / 6.8s, fabric lift and one shake at 8-10.2s, a soft phone-into-pocket slide at 10.6s, soft fabric landing at 12.3s and smoothing at 13-14.2s, quiet room tone throughout; voice clear above the effects. [Music] None.

HOLD FOR THE FULL TIMELINE
One right hand; the face and body never enter the frame.
One <<<image_1>>> box carrying its mark and CELESTE L'AMOUR correctly spelled; exactly three pairs of leggings — black, brick-red, almond-cream — as in their references; the almond stays cream and the red stays brick.
Every pair carries the <<<image_5>>> waistband V-seam and side pockets in every frame; the camera never closer than 0.5 m to a garment.
Held leggings hang as a long narrow column from the waistband — both legs falling straight and close, ankle cuffs swinging — never spread flat and never draped like a shirt; they are set down and tidied by hand in the same take, no cut.
The tabletop map and the dressing hold across the three cuts; plain white wall, bare wood floor, unbranded dressing, no pictures, no text.
Colour words land on the matching pair at 5.0 / 5.9 / 6.8s.
One voice throughout; the brand as /suh-LEST/; lower-left desktop clear for the whole film for the caption added in editing.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
echo "prompt chars : ${#PROMPT}"
echo "duration     : 15"
echo "draft        : $DRAFT   (15s: draft 45 credits, full 240)"
echo "references   : 5 images, 0 audio (voice generated from the VOICE block)"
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
  --image "$R1" --image "$R2" --image "$R3" --image "$R4" --image "$R5" 2>&1 | tail -3
