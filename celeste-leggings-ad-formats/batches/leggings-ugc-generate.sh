#!/usr/bin/env bash
# Recreate the article's UGC bag video. Attempt 1: exact article prompt, real references.
export PATH="$PATH:/c/Users/keita/AppData/Roaming/npm"

R1=349eb176-5494-4f0f-a69b-30a725c4b4b3   # image_1 HOME/WORK
R2=81745f54-75c7-4666-973f-b7581ed7c8b2   # image_2 GYM
R3=0a2d1cad-0ee6-4ea2-8e26-08db1b6c94f3   # image_3 TRAVEL
R4=370d9304-4b04-4e0a-ac37-4a59bdaa0d7a   # image_4 LEGGING

read -r -d '' PROMPT <<'EOF'
ACTIVE REFERENCES
<<<image_1>>> = WOMAN / HOME LOOK — defines her face and the full outfit only: oversized cream wool blazer worn open, plain white crew-neck tee, black high-waisted full-length training leggings, black leather loafers. 100% match at every distance.
<<<image_2>>> = WOMAN / GYM LOOK — same face; defines the outfit only: fitted black cropped tank top, the same black leggings, a white towel over one shoulder, white chunky training shoes.
<<<image_3>>> = WOMAN / AIRPORT LOOK — same face; defines the outfit only: oversized heather-grey hoodie worn loose, the same black leggings, white low-top trainers.
<<<image_4>>> = LEGGING — defines the black high-waisted training legging exactly: wide flat sandwich waistband, side pocket on the thigh, shaping seams, flatlock stitching, matte four-way-stretch knit, full length. 100% match at every distance.
Zero video references, zero audio references.
Outfit order, one per stage, never mixed, never repeated: <<<image_1>>> HOME -> <<<image_2>>> GYM -> <<<image_3>>> AIRPORT. A different top layer in each stage; the <<<image_4>>> black legging is worn in all three.

STYLE
Real phone UGC, 9:16, shot on a current iPhone main camera: phone contrast, slight edge stretch, everything in focus, no cinema grain. Three real, well-kept locations that read instantly. HOME: a warm mid-century living room — white painted brick wall, exposed pitched wood-beam ceiling, dark walnut plank floor, a tan leather swivel lounge chair, a walnut sideboard, a tall fiddle-leaf fig in a white pot, small potted plants on a low shelf. GYM: a clean locker room — pale sage metal lockers on both sides, light grey rubber floor, a wooden bench with two folded white towels, round ceiling downlights. AIRPORT: a bright departures hall — speckled terrazzo floor, rows of check-in desks with blue information screens too far to read, a column, a steel bin, a few blurred travellers far behind her.

LIGHTING
HOME: warm afternoon window daylight from camera-right, soft shadows on the walnut floor, no window in frame. GYM: even cool white overhead downlights. AIRPORT: bright flat daylight and ceiling light on terrazzo.

COLOR
Phone-neutral. Cream and warm wood at home; black and white on grey at the gym; heather grey on speckled white at the airport. The legging is TRUE BLACK matte knit (never charcoal, never navy, never shiny) and is the one constant across all three.

CAMERA
12 seconds of source footage, three stages separated by two hard cuts, one location each. Handheld by a friend at chest height, walking backwards and stepping in, natural sway, no zooms. HOME opens on the LEGGING close and travels to a full-length frame; GYM stays full-length throughout; AIRPORT starts full-length and ends on the approaching legging.

PHYSICS
She WEARS the <<<image_4>>> legging in every frame of every stage; the waistband sits flat and high and never rolls; the knit stretches at the knee with each stride and recovers; the oversized blazer and hoodie move loose around her; heels contact the floor audibly.

RULES
1. Same face in every stage but a DIFFERENT TOP LAYER per stage: cream blazer and white tee only at HOME, black crop tank and towel only at the GYM, grey hoodie only at the AIRPORT. The black legging is worn in all three. No mixing, no repeats.
2. The LEGGING is WORN and VISIBLE IN ALL THREE STAGES, unchanged: same waistband, side pocket, seams and full length; never swapped, never hidden under a long coat, never cropped out of frame.
3. Follow exactly the prescribed continuous action sequence in each stage; no extra gestures. HOME includes the specified walk, stop and one full turn. No phone in hand, no extra props.
4. Every prop and surface is plain and unbranded: lockers, towels, bench, sideboard, screens, blazer, hoodie, shoes. The legging carries no waistband logo and no care-tag text.
5. Background travellers are far and blurred.

CHARACTER
WOMAN — late twenties, model-tier, relaxed confident walk, chin level, small closed-mouth smile, one glance to the lens per stage, no posing.

ACTING TASKS
0-7.125s HOME: she walks toward camera along the brick wall past the lounge chair, stops, turns one slow full 360 degrees on the spot so the back of the legging is seen from behind, finishes facing the lens with a small smile.
7.125-9.041667s GYM: she walks straight toward camera between the lockers, stops one step short, small nod to the lens.
9.041667-12s AIRPORT: she walks toward camera across the hall while the camera holds its ground, until the legging fills the frame.

ACTION TIMING
0-7.125s — SHOT 1 — HOME, handheld: opens on the LEGGING filling the frame at her hip under the open cream blazer, shallow depth of field; the camera steps back and rises to full length as she walks toward it, stops, full turn back-to-front, small smile. END STATE: full-length frontal, legging and loafers visible, lounge chair and fig behind her.
7.125-9.041667s — SHOT 2 — GYM, handheld: hard cut; full-length, she walks toward camera down the locker-room aisle in the black crop tank with a white towel over one shoulder and the black legging, bench with towels behind her, stops, nods. END STATE: full-length frontal one step from camera, waistband flat.
9.041667-12s — SHOT 3 — AIRPORT, handheld: hard cut; full-length, she walks toward camera across the terrazzo in the grey hoodie and black legging, check-in desks behind; she grows in frame until the last second is the LEGGING and hoodie hem filling it. END STATE: legging close, hoodie hem and waistband visible.

AUDIO
[Sound design] Room tone per location: footsteps on wood; echoing footsteps on rubber; hall murmur at the airport. No dialogue, no music, no subtitles.

HOLD FOR THE FULL TIMELINE
@Image 1-3 same face, <<<image_4>>> same legging, at every distance.
Three different top layers, one per stage, in order. The black legging is WORN in ALL THREE stages, unchanged, waistband flat.
One location per stage, the specified action sequence only; hard cuts between locations.
No text, no logos, no watermarks.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square pixels, with AAC audio at 48 kHz and no clipping.
EOF

higgsfield generate create seedance_2_5 \
  --prompt "$PROMPT" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 12 \
  --mode omni_reference \
  --image "$R1" --image "$R2" --image "$R3" --image "$R4" 2>&1 | tail -3
