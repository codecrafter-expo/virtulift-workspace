#!/usr/bin/env bash
# Celeste leggings — UGC HARD-CUT film, 12s, five shots, four hard cuts.
# Adapted from the source article's "BUY 2 GET 1 FREE" jersey film.
#
#   model      seedance_2_5
#   mode       omni_reference
#   flag       --image            NOT --image-references
#   duration   12
#
# TIMING DEPARTS FROM THE SOURCE ON PURPOSE. The jersey waits until 4.5s to show
# the garment worn. This product's own data says that is too late: 61 of 98
# lifetime purchases came from one video, and the rule off it is leggings in
# frame 0 with the fit visible by 3s - face-first sold zero. So the product
# block is two shots, not three, and SHOT 3 OPENS already rear three-quarter at
# 2.8s, putting the fit on screen inside the rule.
#
# The phone goes into the pocket at 1.4-2.8s and STAYS there for the rest of the
# film, so the single most-reviewed feature (pockets, 1,263 mentions) is proved
# once up close and then again, passively, for nine seconds of wear.
#
# NO TEXT IS RENDERED. Like the source, the frame stays clean and the offer
# block is composited afterwards at 0 credits - and it goes TOP-left here, not
# bottom-left, because the source's placement sits over the lower third and on a
# legging ad that is the product.
#
# Flaky validator: on "Unsupported validation rules ... supported limits",
# RESUBMIT UNCHANGED.
# Cost-changing flags are verified in one call and fired in the next: this
# script prints its flags and exits unless GO=1.
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=b6a00364-6151-4e4e-90f0-b8869f7b7316   # image_1  MODEL   3-panel: front / back / face, full outfit
R2=cd1e4c6e-d45f-4e65-b667-34a054955c2a   # image_2  LEGGING 4-panel: front flat / back flat / waistband / pocket

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> defines ONE adult female model: exact identity, face, copper-red hair, complete outfit, footwear and accessories. Its panels show the same person from the front, from behind and in portrait. Preserve her appearance and styling throughout.
<<<image_2>>> defines the exact black legging, laid flat front and back plus two detail panels, including the matte four-way-stretch knit, the wide flat sandwich waistband, the shallow V-seam at the centre front of that waistband, the side pocket on each thigh, the shaping seams and the flatlock stitching. Use this same garment in every product and model shot.
Reference backgrounds and reference-sheet layouts are not part of the film.

STYLE
Short independent activewear campaign filmed on a handheld phone, live action, normal speed throughout. She films the product herself at home; a friend films her outside. Natural exposure with real highlight roll-off, slight handheld movement, realistic knit texture and skin texture, phone-natural depth of field. One full-frame shot at a time; fast direct hard cuts between separately filmed moments.

LIGHTING
Home (0-2.8s), one bedroom, one window: soft morning daylight from a window camera-left, warm wall bounce, gentle shadows to the right, identical across both home shots.
Street (2.8-6.8s): bright overcast midday, soft even daylight from above, no hard sun, faint cool bounce off the pavement.
Gym (6.8-12s): evening indoors, warm overhead panels as the key, a cooler window glow far behind her, soft falloff onto dark rubber floor.

COLOR
The true black of the legging is the constant and never shifts toward grey, blue or brown. Home neutral-warm over a white duvet; street cool daylight neutral; gym warm overhead over dark rubber. Neutral grade, no bloom.

CAMERA
12 seconds, 5 stages, hard cuts at 1.4 / 2.8 / 6.8 / 9.6s. Handheld phone: small physical moves and natural hand drift, never shake; level horizon where a horizon exists. Every camera move is a short physical displacement or tilt of stated size; no orbit, no speed change. Framing stated per stage.

PHYSICS
The legging lies with its own weight - laid flat on the duvet the knit settles into the soft surface and the waistband keeps its flat shape rather than curling. Stretched, the knit opens evenly and recovers fully with no slack left behind. A phone in the thigh pocket sits as a flat weight against the leg, visible as a shallow rectangular shape, and it does not swing or slide. Grounded heel-to-toe steps. At home she is in plain white socks on the bedroom floor and on the duvet edge; the sock fabric compresses where it presses.

RULES
1. One adult female model, <<<image_1>>>: her sock feet and one hand appear in the home stages (0-2.8s), her full figure in the worn stages (2.8-12s); one legging, <<<image_2>>>, in every stage. Nobody else in frame.
2. Complete outfit and footwear from <<<image_1>>> identical in every worn stage; plain white socks at home. The cropped tank ALWAYS ends above the waistband and never covers it.
3. THE WAISTBAND AND AT LEAST ONE SIDE POCKET ARE READABLE IN EVERY WORN FRAME, from the front and from behind. The waistband sits flat and never rolls, folds or digs in.
4. The phone placed into the right thigh pocket at 1.4-2.8s STAYS in that pocket for the rest of the film, reading as a shallow flat rectangle against her thigh in every worn stage.
5. Body orientation changes only through the camera move at 2.8-6.8s and across cuts; her feet stay on the ground and her torso turns only with her walking direction; her hands stay at her sides except the single pocket check at 2.8-6.8s.
6. Posture throughout the worn stages: weight on one leg, one hip set, shoulders back and down, chin level, spine long - never symmetrical, never both arms straight at her sides while standing still. Expression self-possessed and unhurried; she is not posing and not performing.
7. Clean image: no captions, titles, price tags, logos, wordmarks or generated text at any time, and no brand marks on the legging, the tank or the trainers. Graphics are added in editing.
8. The film ends on the gym footage: the last frame is the model from behind.

CHARACTERS
The model - behaviour only: at home she films her own new leggings with the phone in one hand, standing in socks beside the bed; on the street she is walking somewhere with purpose, checking the pocket once the way you check a pocket you are still getting used to; at the gym she is setting up to train. Everyday purpose, relaxed mouth, natural blinks.

ACTING TASKS
Home: she is looking at the leggings, not at the phone - the hand actions are the small fussing of someone who likes the thing and is testing whether it does what it claimed. Street: get where she is going; the pocket check is functional - a quick pat to confirm the phone is still there - then she keeps walking. Gym: unaware of the camera behind her.

ACTION TIMING
0-1.4s — SHOT 1 — LEGGING FLAT ON THE BED, first-person handheld from her chest height, tilted down about 70 degrees, 70 degree FOV:
Frame one: the black legging lies flat and smooth front-up across a white duvet at frame centre, waistband along the top of frame, both legs straight, the wide flat sandwich waistband and the side pocket on each thigh clearly readable; the toes of her own feet in plain white socks enter at the bottom edge, standing at the edge of the bed. Her free hand enters from the right, hooks two fingers into the waistband and draws it wide across frame, the knit opening evenly, then releases it and the waistband snaps back flat. Camera moves physically closer by 15 cm during the stretch. END STATE: waistband lying perfectly flat again with no slack, both pockets still in frame, white sock toes still at the bottom edge. Hard cut.

1.4-2.8s — SHOT 2 — POCKET TEST, close oblique from above, 55 degree FOV, 0.5 m, same bed:
Frame one: a close crop of one thigh of the same flat legging, the side pocket opening and the flatlock stitching around it filling the frame, knit texture readable. Her hand enters from the right holding a plain black phone, slides it fully into the side pocket in one movement, pats it flat against the fabric once, and withdraws; short lateral handheld move 10 cm. END STATE: the phone fully inside the pocket, only a shallow flat rectangle showing through the knit, hand gone. Hard cut.

2.8-6.8s — SHOT 3 — STREET, WALKING, handheld medium-full, 65 degree FOV, 2.5 m, camera slightly below chest height:
Frame one: the model already walking away from camera in a rear three-quarter view, mid-stride on a daylight pavement in her full <<<image_1>>> outfit and trainers - the black legging, the waistband sitting flat above the cropped tank line, the seat and shaping seams readable, and the phone showing as a flat rectangle in the right thigh pocket. Camera holds position and pans with her as she passes. 2.8-4.0s: three steps away, the fit reading cleanly from behind. 4.0-5.0s: one hand drops to the thigh pocket, pats the phone once, and returns to her side. 5.0-6.8s: two more steps, the framing settling to a fuller rear view, arms swinging naturally, waistband unmoved. END STATE: model walking away down the pavement, waistband flat and pocket readable. Hard cut.

6.8-9.6s — SHOT 4 — GYM, rear full body, 60 degree FOV, 3 m, camera behind her:
Frame one: the same model from behind on a dark rubber gym floor at evening, a rack and clean wall beyond her, outfit, trainers and the phone in the pocket intact. One small step forward, weight settling onto one leg with the opposite hip set, then she stands. Slight handheld drift only. END STATE: rear full body, weight on one leg, waistband flat across her back, seat and shaping seams readable. Hard cut.

9.6-12s — SHOT 5 — GYM CLOSER, rear medium, 45 degree FOV, 1.8 m, same position behind her:
Closer on the back: the waistband and the upper legs fill the frame, the centre back rise seam and the curved seat seams readable, the phone pocket in frame at the right edge, gym beyond. She shifts her weight once from one hip to the other, the knit moving with her and recovering. No turn to camera, no look backward. Slight handheld drift only. END STATE: live gym scene on the last frame, waistband sitting flat, back seams clearly readable.

[Sound design] Quiet location ambience only: room tone and faint fabric handling 0-2.8s, street ambience and footsteps 2.8-6.8s, faint gym room tone and distant plates 6.8-12s. [Dialogue] None. [Music] None — added in editing.

HOLD FOR THE FULL TIMELINE
One identical model from <<<image_1>>> — white-sock feet and one hand at home, full figure in reference trainers outside — and one unchanged black legging from <<<image_2>>>.
The wide flat waistband, its centre-front V-seam, both thigh pockets and the shaping seams stable and readable in every stage; the waistband never rolls.
The phone stays in the right thigh pocket from 1.4s to the end.
The cropped tank never covers the waistband.
Physical walking and hand contact at normal speed; hands at her sides except the one pocket check; locations change only through hard cuts.
Posture asymmetric and self-possessed in every worn stage.
Clean image with no captions and no brand marks; text is added in editing.
The final frame is the gym with the model's back to camera — the footage runs to the end.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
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
