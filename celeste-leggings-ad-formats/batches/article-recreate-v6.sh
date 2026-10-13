#!/usr/bin/env bash
# Recreate the article's UGC bag video. Attempt 1: exact article prompt, real references.
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=ffc5dc2e-ff79-4a4f-9ce9-5e8e006e438e   # image_1 HOME  (navy suit)
R2=57435e96-2def-4f75-b570-0d9ae39d62ec   # image_2 GYM
R3=590a96aa-2b05-46c3-b3d4-c13b2a58d822   # image_3 AIRPORT
R4=67a3a670-d8d4-4a15-8e63-e3549a62e4c8   # image_4 BAG

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> = MAN / HOME LOOK — defines his face and the full outfit only: oversized dark navy double-breasted suit, pale blue shirt open at the collar, grey V-neck knit vest, black leather loafers. 100% match at every distance.
<<<image_2>>> = MAN / GYM LOOK — same face; defines the outfit only: white baseball cap, black over-ear headphones around the neck, fitted black tee, dark olive-green gym shorts, white chunky running shoes.
<<<image_3>>> = MAN / AIRPORT LOOK — same face; defines the outfit only: brown distressed leather jacket over a heather-grey hoodie, light-wash wide jeans, black loafers.
<<<image_4>>> = BAG — defines the cognac-brown smooth leather barrel duffel exactly: rolled handles, two vertical stitched strips, single zipper, brass hardware, shoulder strap clipped. 100% match at every distance.
Zero video references, zero audio references.
Outfit order, one per stage, never mixed, never repeated: <<<image_1>>> HOME -> <<<image_2>>> GYM -> <<<image_3>>> AIRPORT. A completely different outfit in each stage; only the <<<image_4>>> bag carries across all three.

STYLE
Real phone UGC, 9:16, shot on a current iPhone main camera: phone contrast, slight edge stretch, everything in focus, no cinema grain. Three real, well-kept locations that read instantly. HOME: a warm mid-century living room — white painted brick wall, exposed pitched wood-beam ceiling, dark walnut plank floor, a tan leather swivel lounge chair, a long low walnut sideboard carrying two small potted herbs and a row of flat-lying books with warm amber spines, a tall fiddle-leaf fig in a white pot. GYM: a clean locker room — pale sage lockers both sides, grey rubber floor, a wooden bench with two folded white towels, round downlights. AIRPORT: a bright departures hall — speckled terrazzo, rows of check-in desks with blue screens too far to read, a column, a few blurred travellers far behind him.

LIGHTING
HOME: low warm late-afternoon window light from camera-right, dim and moody with the far side of the room in shadow, long shadows raking the walnut floor, no window in frame. GYM: even cool white overhead downlights. AIRPORT: bright flat daylight and ceiling light on terrazzo.

COLOR
Phone-neutral. Navy and warm wood at home; black tee, white cap and DARK OLIVE-GREEN shorts (never orange, never bright) on grey at the gym; brown leather and denim on speckled white at the airport. The bag is DEEP COGNAC BROWN leather (never orange, never light tan) and is the one constant colour across all three.

CAMERA
13 seconds, three stages separated by two hard cuts, one location each. Handheld at chest height, natural sway. HOME begins in EXTREME MACRO on the bag's brass strap clip and leather filling the whole frame, then PULLS STRAIGHT BACK in one continuous unbroken move across the first three seconds: macro, bag and torso, chest-up, full length. The camera retreats straight away along his line of travel and never drifts sideways, never orbits, never pushes back in. GYM stays full-length. AIRPORT starts full-length and the camera holds still while he walks into it, ending on the bag close.

PHYSICS
The strap is OVER his RIGHT shoulder in every look, bag riding at hip height below his elbow, his right hand resting on the strap; never carried by the top handles, never hanging by his knees. The bag swings with real weight at his hip as he walks; leather catches the light; the oversized suit moves loose around him; heels contact the floor audibly.

RULES
1. Same face in every stage but a DIFFERENT COMPLETE OUTFIT per stage: navy suit only at HOME, cap/tee/olive shorts only at the GYM, leather jacket/hoodie/jeans only at the AIRPORT. No mixing, no repeats.
2. The bag is VISIBLE IN ALL THREE STAGES, including the gym. Strap over the right shoulder only, bag at hip height; never by the top handles, never set down, never switched sides.
3. Follow the prescribed action sequence exactly; no extra gestures, no phone in hand, no extra props.
4. Every prop and surface plain and unbranded: lockers, towels, bench, sideboard, screens, jacket, cap, shoes.
5. Background travellers are far and blurred.

CHARACTER
MAN — 22, model-tier, relaxed confident walk, chin level, small closed-mouth smile, one glance to the lens per stage, no posing.

ACTING TASKS
0-7.125s HOME: he walks toward camera past the lounge chair, stops, turns one slow full 360° on the spot so the back of the suit and the bag are seen from behind, finishes facing the lens with a small smile, right hand on the strap.
7.125-9.041667s GYM: in cap and headphones with the bag on his shoulder, he walks straight toward camera between the lockers, stops one step short, small nod to the lens.
9.041667-12s AIRPORT: he walks toward camera across the hall while the camera holds its ground, until the bag fills the frame; his hand adjusts the strap once.

ACTION TIMING
0-7.125s — SHOT 1 — HOME, handheld: frame one is an EXTREME MACRO of the brass strap clip and cognac leather at his hip, filling the frame edge to edge, very shallow depth of field, his hand soft and out of focus in the lower foreground; across 0-3s the camera pulls straight back in one smooth continuous move revealing the bag, his torso, then his full length as he walks toward it; he stops, turns one slow full 360, small smile. END STATE: full-length frontal, strap over the right shoulder, sideboard and fig behind him.
7.125-9.041667s — SHOT 2 — GYM, handheld: hard cut; full-length, he walks toward camera down the locker-room aisle wearing the white baseball cap, black over-ear headphones around his neck, fitted black tee, dark olive-green shorts and white running shoes, the bag strap over his right shoulder and the bag at his hip, bench with towels behind him, stops, nods. END STATE: full-length frontal one step from camera, bag on the right shoulder.
9.041667-12s — SHOT 3 — AIRPORT, handheld: hard cut; full-length, he walks toward camera across the terrazzo in the airport look, check-in desks behind; he grows in frame until the last second is the BAG and jacket filling it, his hand on the strap. END STATE: bag close, leather jacket and hoodie visible, hand on the strap.

AUDIO
[Sound design] Room tone per location: footsteps on wood, then rubber, then airport hall murmur. No dialogue, no music, no subtitles.

HOLD FOR THE FULL TIMELINE
@Image 1-3 same face, <<<image_4>>> same bag, at every distance.
Three different complete outfits, one per stage, in order; the GYM look keeps its white cap and neck headphones. The bag appears in ALL THREE stages, strap over the RIGHT shoulder, bag at hip.
One location per stage, the specified action sequence only; hard cuts between locations.
No text, no logos, no watermarks.

Export at 1080x1920, 24 fps, H.264, progressive, Rec.709, AAC audio at 48 kHz.
EOF

higgsfield generate create seedance_2_5 \
  --prompt "$PROMPT" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 13 \
  --mode omni_reference \
  --image "$R1" --image "$R2" --image "$R3" --image "$R4" 2>&1 | tail -3
