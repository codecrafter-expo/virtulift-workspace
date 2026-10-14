#!/usr/bin/env bash
# Celeste leggings — HYPER-MOTION durability film, 15s.
# Adapted from the source article's "all-weather bag" film.
#
#   model      seedance_2_5
#   mode       omni_reference
#   flag       --image            NOT --image-references
#   duration   15                 1080p 9:16  ->  240 credits (queried, not estimated)
#                                 --draft=true  ->  ~45 credits  (VERIFY THE FLAG LANDED FIRST)
#
# Flaky validator: on "Unsupported validation rules ... supported limits", RESUBMIT unchanged.
set -u
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=9c2a3d16-4ac2-402f-9586-d5793ad96ca0   # image_1  LEGGING — black hero, the tested pair
R2=bcb3f073-bba1-4c26-851d-fde5f8196f2b   # image_2  COLOURWAYS — the six-pair lineup

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> = LEGGING — defines the black legging only: silhouette, true black matte knit, wide flat sandwich waistband with a shallow front V-seam, the side pocket on each thigh, shaping seams, flatlock stitching, full length to the ankle. 100% match in every shot. Unbranded. Not a keyframe: framing, background and lighting are not inherited. The control area of knit and the pocket interior are defined in text below.
<<<image_2>>> = COLOURWAYS — defines the six-colour family only, used solely in the final stage: black, dark teal-slate, navy blue, chocolate brown, charcoal grey, almond cream. Identical cut, waistband, pockets and seams in all six; only the colour differs.

STYLE
Fully CGI / GenAI product film of one legging surviving a run of destruction tests — a hyper-dynamic, physically credible durability trial staged in near-black space: the garment alone in the light, forces arriving out of the darkness, then a look inside the pocket and a calm commercial hero shot of the whole colour family. Photoreal materials: matte four-way-stretch knit, flatlock stitching, brushed metal, water, foam. Fast, precise, expensive; every cut is a match cut on the product. Tall 9:16 framing, 1080x1920.

LOCATION
A dark enclosed pavilion that reads as black space: graphite concrete walls and dark floor fall off into full darkness a few metres from the garment; nothing in the background is readable. Centre: a low round rotating podium of matte brushed metal carrying a plain dark invisible-mannequin lower-body form, about one and a half garment-lengths across; its surface reflects softly, holding one clean silhouette of the product; a metal drainage channel runs around its base. No equipment is visible anywhere — no clamps, no rigs, no nozzles, no tanks, no stands: the pulling forces, the water and the light enter from the darkness beyond the frame edges. The legging is the only lit subject. No operators, no signage, no other props.

LIGHTING
Low-key throughout: the background stays black, the light is on the garment. 0-1.8s: a soft neutral key showing the knit's surface and the flatlock stitching, plus a rim light along the silhouette. 1.8-4.6s: a hard white backlight blazes directly behind the stretched panel — the brightest thing in the film — so any sheerness would read instantly; the garment stays a dead black shape against it. 4.6-7s: neutral key returns, a hard raking sidelight picking out the pocket mouth. 7-9.6s: water lit from the side and behind so the volume of the spray and the droplets read against the dark. 9.6-12.6s: neutral key restored, even and clean. 12.6-15s: key and rim light across all six garments, a soft top light laying one long highlight down each as they turn, the space above them pure black.

COLOR
Neutral, honest product colour: the knit exactly as <<<image_1>>>, true black and never shiny; deep blacks and graphite around it; brushed metal; cold white during the backlight, neutral from 4.6s; at 12.6-15s the six <<<image_2>>> colours true and distinct against black.

CAMERA
15 seconds, 9 stages. The podium rotates slower than the camera. The camera orbits the garment, changing shot size and speed, horizon always level; short accelerations alternate with moments where the product can be studied. Framing stays tight enough that the darkness fills everything beyond the podium. Every cut is a match cut on the product: the garment's orientation, its place in the frame and the state of its surface carry across the cut without a jump; a cut never resets the rotation. Rotation has stopped before a hand touches the product. At 12.6-15s the camera is static on a wide hero frame: the six garments in the lower two-thirds, clear black space in the upper third. No zooms — all size changes by camera travel; the lens length is fixed.

PHYSICS
THE STRETCH: two unseen forces seize the waistband and the ankle out of the darkness and pull the garment taut along its length, then two more pull the thigh panel wide across its width, stretching the knit to its limit — the surface goes tight and smooth, the flatlock seams hold, the weave visibly opens under load. A hard white backlight sits directly behind the stretched panel. NO LIGHT PASSES THROUGH: the garment stays a solid dead-black silhouette against the blaze, with no glow, no grey patch, no translucency anywhere, least of all across the seat and thigh. Held, then released — and the knit snaps back to its exact original shape with no slack, no bagging and no distortion at the knee.
THE LOAD: a plain dark phone and a small set of plain keys drop out of the darkness into the right side pocket; the pocket takes them and holds its shape. The whole garment is then shaken hard and fast from the waistband, whipping on the form — the contents stay seated in the pocket through every oscillation, nothing slides up, nothing falls out.
THE DELUGE: two wide masses of water fall out of the darkness above from opposite sides, under gravity, along converging diagonals, with visible mass and no visible source. The streams strike the thigh panels and flow around them; the opposing sprays collide in front of the garment, throwing one big splash upward and toward the camera. At the peak, a slow-down of about 0.3 seconds: large drops and torn sheets of water around a readable silhouette. Then real speed returns, water sheets off the knit rather than soaking in, falls to the podium and drains through the channel. Podium and floor stay wet. The colour comes through unchanged — no fading, no bloom, no pilling, no fibres lifted.
RECOVERY: at every release the knit returns to its exact starting shape and the waistband lies flat without curling, rolling or gapping.

RULES
1. The legging is <<<image_1>>> in every frame, 0-12.6s: same cut, waistband, pockets, seams and full length; true black; no branding, no waistband logo, no care-tag text.
2. THE CONTROL AREA (text-defined): a section of the outer thigh panel beside the recognisable side seam — the same knit colour, surface and matte finish as the rest of <<<image_1>>>. Shown clean at 1.2-1.8s as the reference state of the fabric. After the deluge it still matches it exactly, and stays so to 12.6s.
3. THE POCKET INTERIOR (text-defined): a plain smooth lining in one neutral tone with one visible inner seam; shown at 11-12.6s, dry — no wet spots, no drops.
4. THE CONTENTS (text-defined): a plain dark phone in a plain matte case and a small plain keyring. The phone is COMPLETELY UNBRANDED - no fruit emblem, no logo, no wordmark, no engraved mark, no camera array resembling any real handset, no text on the case: a featureless dark slab with softly rounded corners. The keyring carries no fob, no tag and no lettering. Nothing carries a logo, label, print or text. Both visible in one look at 11-12.6s, both dry; nothing is lifted or handled.
5. State carries from stage to stage: pristine to 1.8s; stretched and released by 4.6s with the shape fully recovered; loaded from 4.6s and the contents stay in the pocket; wet from 7s with water sheeting off; from 9.6s the garment hangs clean, dry and unchanged to 12.6s.
6. Water never enters the pocket; the lining and the contents stay dry.
7. Only one adult hand in a neutral dark sleeve enters, from 9.6s, to steady the waistband and open the pocket mouth. No face, no body, ever. Real adult hands, five fingers each; hands never block the pocket opening and never touch the contents. From 12.6s no hands anywhere in frame.
8. Rotation: podium turning from the first frame; it eases to a stop during 7-9.6s and is still before the hand touches the garment; from 12.6s all six turn slowly and evenly to the last frame.
9. No equipment in frame at any time — no clamps, hooks, nozzles, tanks, hoses or stands; the forces and the water arrive from beyond the frame edges out of the dark.
10. No on-screen text, no captions, no logos, no watermarks — all plates are added in the edit; the upper third of the frame at 12.6-15s stays empty black for them.

ACTION TIMING
0-1.2s — SHOT 1 — top angle falling to three-quarter, fast:
The legging (<<<image_1>>>) drops out of the darkness above onto the already slowly rotating podium form → the knit settles on landing, the ankle hems bouncing once. The camera descends quickly from the top angle to a three-quarter position. END STATE: garment upright on the turning podium in three-quarter view, black all around, neutral key and rim light.

1.2-1.8s — SHOT 2 — MACRO on the clean control area, hard cut matched on the garment:
The outer thigh panel beside the side seam: the true black, the matte knit surface, the flatlock stitching and the pocket edge; the camera's movement relative to the surface slows for a moment. END STATE: the clean control area filling the frame, sharp.

1.8-4.6s — SHOT 3 — MEDIUM, hard cut matched on the garment:
The camera pulls back → unseen forces seize the waistband, the ankle and both sides of the thigh panel out of the darkness and snap the garment taut in both directions → a hard white backlight blazes on directly behind the stretched panel → the knit goes tight and smooth under maximum load and stays a dead-black silhouette with no light through it anywhere → held for a beat → released, and the garment snaps back to its exact shape. END STATE: garment at rest, shape fully recovered, waistband flat, backlight gone, darkness closing back in.

4.6-7s — SHOT 4 — MEDIUM, orbit, raking sidelight on the pocket:
A plain dark phone and a small plain keyring drop out of the dark into the right side pocket → the pocket takes them and holds its shape → unseen force seizes the waistband and shakes the whole garment hard and fast, the legs whipping on the form → the contents stay seated through every oscillation → the shaking stops and the garment settles. END STATE: garment still, phone and keys still seated in the pocket, waistband flat.

7-9.6s — SHOT 5 — near-FRONTAL:
Two wide masses of water fall out of the darkness above from opposite sides, wrap the garment and collide in front of it into one big splash up and toward the camera → ~0.3s slow-down at the peak: large drops, torn water sheets, readable silhouette against black → speed returns, water sheets off the knit and drains through the channel → the podium eases to a stop. END STATE: podium still and wet, the garment shedding the last drops, colour unchanged, no fading and no lifted fibres.

9.6-11s — SHOT 6 — CLOSE, slow orbit, neutral light restored:
A hand in a dark sleeve enters from the dark, runs flat along the waistband to show it lying flat and uncurled, then opens the right pocket mouth and holds it open; the knit around it is already dry → the camera rises toward the opening. END STATE: pocket open, camera at the mouth, hands clear of the opening.

11-12.6s — SHOT 7 — one steady angle INTO the pocket:
A single steady look inside: the dry plain lining with its inner seam, and the contents — the plain dark phone in its matte case against the back wall, the plain keyring beside it — softly and evenly lit; the textures read: lining, matte case, metal; no logos, no labels, no damp spots, no drops; nothing is touched. END STATE: the dry pocket interior filling the frame, hands out of the way.

12.6-15s — SHOT 8 — WIDE hero shot, hard cut, camera static:
The hard cut deliberately elides the off-camera arrival of the other colours. The next shot begins with all six already in place; nothing appears by itself within a continuous shot.
The six <<<image_2>>> colourways — black, dark teal-slate, navy blue, chocolate brown, charcoal grey, almond cream — stand in a shallow arc on the podium in the lower two-thirds of the frame, the upper third pure black and empty; the podium turns slowly and evenly, carrying all six through a gentle rotation — every pair clean and dry, matte finish intact, one long soft highlight sliding down each as it turns, waistbands flat and pockets readable; the wet podium holds one clean reflection; the neutral key and rim light hold; no hands, no movement but the rotation → the frame holds to 15s. END STATE: the six colourways mid-rotation on the slowly turning podium, black above them, the last frame.

AUDIO
No music anywhere on the timeline — SFX only, clean, against silence.
[SFX] 0.6s: soft thud of the landing. 1.9s: the hard snap of fabric pulled taut and the low hum of the backlight striking. 4.8s: the phone and keys dropping into the pocket. 5.6s: the fast whip of fabric shaking. 7.3s: the deep, voluminous impact of the water, then draining. 9.8s: a hand running flat along the waistband. 12.6-15s: the faint whir of the turning podium.
No voice-over, no dialogue.

HOLD FOR THE FULL TIMELINE
One legging — <<<image_1>>> — unbranded, true black, same cut, waistband, pockets and seams in every frame to 12.6s; the control area, the pocket lining and the contents as defined in RULES.
Black surroundings, light only on the garment; the pulling forces, the backlight and the water arrive out of the darkness from beyond the frame edges with no visible equipment, and each physically acts on the garment.
Under maximum stretch against the hard backlight the knit stays a dead-black silhouette with NO light through it anywhere; at every release it snaps back to its exact original shape with no bagging and the waistband lies flat.
The phone and keys stay seated in the pocket from 4.8s through the shaking and the water, and the pocket interior and contents are dry at 11-12.6s.
Water sheets off the knit; the colour is unchanged afterwards, no fading and no lifted fibres.
Every cut is a match cut on the product — orientation, frame position and surface state carry across without a jump.
12.6-15s: static wide hero frame, the six colourways slowly rotating in the lower two-thirds, the upper third empty black; no hands.
One adult hand, dark sleeve, no face; podium still before any touch; horizon level; no zooms.
No on-screen text, no captions, no logos, no watermarks.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

DRAFT="${DRAFT:-true}"
GO="${GO:-0}"
echo "prompt chars : ${#PROMPT}"
echo "duration     : 15"
echo "draft        : $DRAFT   (15s: draft 45 credits, full 240)"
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
  --duration 15 \
  --mode omni_reference --draft="$DRAFT" \
  --image "$R1" --image "$R2" 2>&1 | tail -3
