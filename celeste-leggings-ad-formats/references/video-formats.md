# Video formats 4–6

Three video formats: the **fit-check multi-look**, the **squat-proof test**, the
**pocket-pack unboxing**. All 9:16, all generated clean and lettered in post.

**The opening rule governs all three (G1).** Leggings in frame 0. Fit turn complete by 3s. No
face-first opener. On this account a garment-first video drove 61 of 98 lifetime purchases, and
face-first creative sold nothing. This is a deliberate departure from the source article, whose
UGC format opens on a selfie hook — that opener loses money here.

Read `prompt-architecture.md` for the block skeleton these templates follow, and the
`fal-video-prompting` skill for which model to use and its exact reference-token argument names.

**Export, every format:** 1080×1920, 24 fps, H.264, progressive, Rec.709, square pixels, AAC
audio at 48 kHz, no clipping.

---

## Format 4 — Fit-Check Multi-Look

**What it does.** One model, one garment, three colourways across three real settings. The
garment is the constant; everything around it changes. It answers "what would this look like in
my life" three times in thirteen seconds.

**The transition mechanism.** Colourway changes happen **behind a full occlusion** — a passing
foreground element, a doorway, a hard cut on a matched frame. Nothing on the body ever transforms
on screen. A garment that morphs reads as fake and kills the ad.

### Prompt template

```
ACTIVE REFERENCES

@Image 1 = GARMENT A — defines the [COLOURWAY 1] [PRODUCT TITLE] leggings only: colourway,
waistband height, seam lines, pocket placement, hem length. 100% match at every distance.
@Image 2 = GARMENT B — the same leggings in [COLOURWAY 2]. Same cut, same seams; colour only.
@Image 3 = GARMENT C — the same leggings in [COLOURWAY 3]. Same cut, same seams; colour only.
@Image 4 = MODEL — defines her face, hair and build only.

The reference sheets' backgrounds, lighting and poses are not the scene. Zero video references.

Colourway order: @Image 1 (0-4s) → @Image 2 (4.5-8.5s) → @Image 3 (9-13s).

STYLE
Real phone UGC, 9:16, shot on a current phone main camera: phone contrast, everything in focus,
no cinema grain. Three well-kept everyday locations that read instantly: [LOCATION 1 — a sunlit
apartment floor with a rolled mat], [LOCATION 2 — a plain studio corner with a light wood floor],
[LOCATION 3 — a quiet residential pavement in morning light]. Every surface and object plain and
unbranded.

LIGHTING
[LOCATION 1]: soft window daylight from camera-left, gentle shadows on the floor, no window in
frame. [LOCATION 2]: even overhead daylight, slightly cool. [LOCATION 3]: low warm morning sun
from camera-right, long soft shadows.

COLOR
Phone-neutral, true fabric colour. The three colourways are the only saturated elements; every
setting is muted around them.

CAMERA
13 seconds, three stages separated by two hard cuts, one location each. Handheld at hip height,
small natural sway, no zooms. Each stage opens on the garment and widens: the frame begins on the
leggings from waistband to ankle and travels out to a three-quarter figure. Her face enters frame
no earlier than 3s in any stage and is never the opening subject.

PHYSICS
The knit stretches visibly under each movement and recovers; the waistband stays flat and never
rolls; a plain dark phone sits in the side pocket and stays in it through every movement; heels
contact the floor audibly.

RULES
1. The garment is @Image 1 / 2 / 3 in its own stage, 100% match at every distance. The cut, the
   seams, the waistband and the pocket are identical across all three; only the colour changes.
2. Each colourway is complete from its first uncovered frame. Nothing from the previous
   colourway remains.
3. Colour changes happen only behind a full occlusion or on a hard cut. Nothing on her body ever
   transforms on screen.
4. Frame 0 of the film is the garment, not her face. The fit turn is complete by 3s.
5. NO BRANDS — HARD RULE FOR EVERY OBJECT IN FRAME: every item is a plain, generic, unbranded
   version of itself in one solid matte colour. No logos, no wordmarks, no letters, no monograms,
   no metal logo plates, no embossed emblems, no printed graphics, no tags. The leggings carry no
   waistband logo and no care-tag text. The room, the shoes, the mat, the bottle and the phone all
   obey this rule. If an object could be read as a known brand, make it plainer.
6. No on-screen text, no captions, no subtitles, no watermarks. All plates are added in the edit.

CHARACTER
MODEL — @Image 4, late twenties, relaxed and unperformed; one glance to the lens per stage at
most; no posing.

ACTING TASKS
Per stage, in order: she is checking the fit the way anyone checks a new pair — a deep squat held
at its lowest point, one knee lift, then one slow full turn so the seat and the back of the leg
are seen. Nothing sold to camera.

ACTION TIMING

0-4s — SHOT 1 — [LOCATION 1], handheld:
Frame one is the leggings alone, waistband to ankle, filling the frame in [COLOURWAY 1]; the
fabric is already under tension in a held squat. She rises → one knee lift → one slow full turn →
the camera widens to a three-quarter figure as she finishes facing the lens.
END STATE: three-quarter figure, [COLOURWAY 1] complete, waistband flat, phone in the pocket.

4.5-8.5s — SHOT 2 — [LOCATION 2], handheld:
Hard cut. Frame one is again the leggings from waistband to ankle, now [COLOURWAY 2], mid-stride
toward camera. She stops → one deep squat → rises → the camera widens.
END STATE: three-quarter figure, [COLOURWAY 2] complete.

9-13s — SHOT 3 — [LOCATION 3], handheld:
Hard cut. Frame one is the leggings in [COLOURWAY 3] from behind at hip height as she walks away
→ she stops, turns to a three-quarter → the camera holds as she walks toward it until the
waistband and pocket fill the lower frame; one hand checks the pocket once.
END STATE: garment close, waistband and pocket filling frame, her hand leaving the pocket.

AUDIO
[Sound design] Natural room tone per location: soft footsteps on wood, fabric movement, light
outdoor ambience in the third. No dialogue, no music, no subtitles.

HOLD FOR THE FULL TIMELINE
One garment cut across three colourways, 100% match at every distance; only the colour changes.
Frame 0 is the garment; the fit turn is complete by 3s; her face is never the opening subject.
Colour changes only behind an occlusion or a hard cut — nothing transforms on screen.
Waistband flat throughout; the phone stays in the pocket.
No brands on any object at any frame. No text, no logos, no watermarks.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709,
square pixels, with AAC audio at 48 kHz and no clipping.
```

---

## Format 5 — Squat-Proof Test

**What it does.** A physical, credible test of the thing the buyer actually worries about. The
source article's version is a spectacle — fire, snow, water against a product in a black
pavilion. Celeste's version is the quieter, more useful one: the four tests a legging buyer
genuinely runs in a fitting room.

**Every test shown must be one the garment genuinely passes.** A staged pass is a fabricated
demonstration. If the garment is sheer in a deep squat, that test does not go in the ad.

**The four tests**, in the order that answers hesitation fastest:

1. **Squat opacity** — deep squat held, fabric at maximum tension, no light through
2. **Waistband roll** — a full forward fold, the waistband staying flat
3. **Recovery** — knee lift and release, the knit returning to shape with no bagging at the knee
4. **Loaded pocket** — a phone in the side pocket through a jump or a run cycle, staying in

### Prompt template

```
ACTIVE REFERENCES

@Image 1 = GARMENT — defines the [COLOURWAY] [PRODUCT TITLE] leggings only: colourway, waistband
height, seam lines, pocket placement, hem length, knit texture. 100% match in every frame.
Unbranded. The reference sheet's background, lighting and framing are not the scene.
@Image 2 = MODEL — defines her build only; her face never enters frame.

Zero video references, zero audio references.

STYLE
Photoreal product demonstration, live action, normal speed throughout, 9:16. A clean, calm
studio: a seamless mid-grey backdrop and a light wood floor, nothing else in frame. Photoreal
knit: visible four-way-stretch structure, flatlock seam stitching, true matte fabric colour.
Natural skin texture. Fast, precise, honest — every cut is a match cut on the garment.

LOCATION
A seamless mid-grey studio backdrop meeting a light wood floor. Nothing in the background is
readable. No equipment, no stands, no signage, no props other than one plain dark phone.

LIGHTING
One large soft key from camera-left plus a soft fill from the right, so the fabric's surface and
the seam stitching read at every angle. Consistent across all four tests — the light never changes
between tests, so no pass can be attributed to a lighting change. A soft backlight behind her in
the squat-opacity test so light would show through a sheer fabric if it were there.

COLOR
Neutral, honest product colour: the fabric exactly as @Image 1, mid-grey and light wood around it.
Neutral grade, no bloom.

CAMERA
15 seconds, four stages, hard cuts at 4 / 7.5 / 11s. Framed from the ribcage down throughout —
her face is never in frame. The camera is level and close enough that the garment fills the
central two-thirds. Short repositions between tests; no zooms, no speed changes, no slow motion.

PHYSICS
The knit stretches under load and recovers when released; the stretch is visible in the fabric's
surface, not implied. The waistband stays flat under a full forward fold. The phone has weight and
stays in the pocket through every movement. Nothing is sped up and nothing is cut mid-test.

RULES
1. The garment is @Image 1 in every frame, 0-15s: same colourway, waistband, seams, pocket, hem.
   No branding of any kind — no waistband logo, no care tag, no printed text anywhere on it.
2. Each test runs continuously at real speed, start to finish, with no cut through its middle.
   A cut between tests never interrupts a test.
3. Her face is out of frame for the entire film. Framing is ribcage-down throughout.
4. The phone is a plain dark slab with no logo and no visible screen.
5. No equipment in frame at any time. No other props. No other person.
6. No on-screen text, no captions, no logos, no watermarks — all plates are added in the edit.
   The upper fifth of the frame stays clear mid-grey backdrop for them.

ACTING TASKS
She runs each test the way someone tests a new pair in a fitting room — deliberate, unhurried,
checking rather than performing. No glance to a lens that is not there.

ACTION TIMING

0-4s — SHOT 1 — SQUAT OPACITY, medium, ribcage-down, soft backlight behind her:
Frame one is the leggings already at the bottom of a deep squat, the knit at maximum tension
across the thigh and seat, the backlight raking the fabric. She holds the position → the camera
moves slowly around to a three-quarter rear view while she holds, so the seat and the back seam
are seen under the same tension → she rises smoothly.
END STATE: standing, fabric relaxed and recovered to its original shape.

4-7.5s — SHOT 2 — WAISTBAND ROLL, close on the waistband, hard cut matched on the garment:
Frame one is the waistband filling the frame, flat and smooth. She folds fully forward from the
hips → the camera stays on the waistband through the fold → it stays flat against her, not
rolling or gapping → she rises.
END STATE: waistband flat and unrolled, in the same position as frame one.

7.5-11s — SHOT 3 — RECOVERY, medium on one leg, hard cut matched on the garment:
Frame one is the thigh and knee. One knee lifts to hip height, the knit stretching visibly across
the knee → releases → the leg straightens → the fabric returns flat with no bagging at the knee.
Repeated once.
END STATE: the knee area flat and smooth, no residual stretch mark in the fabric.

11-15s — SHOT 4 — LOADED POCKET, medium, ribcage-down, hard cut matched on the garment:
Frame one is the side pocket with a plain dark phone already in it. She runs in place for two
seconds, then performs two jumps → the phone stays seated in the pocket throughout, moving with
the leg and not sliding up or out → she comes to rest and the camera settles on the pocket.
END STATE: static frame of the pocket with the phone still in it, fabric at rest.

AUDIO
No music. [SFX] only, clean against quiet room tone: fabric tension at 0.5s, the fold at 4.5s,
footfalls and the two landings at 11-14s. No voice-over, no dialogue.

HOLD FOR THE FULL TIMELINE
One garment — @Image 1 — unbranded, identical in every frame.
Her face out of frame for the entire film.
Each test continuous and at real speed, never cut through its middle, never sped up.
Lighting identical across all four tests.
The phone stays in the pocket from 11s to the last frame.
Every cut is a match cut on the garment — orientation and fabric state carry across without a jump.
No on-screen text, no captions, no logos, no watermarks; the upper fifth stays clear.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709,
square pixels, with AAC audio at 48 kHz and no clipping.
```

---

## Format 6 — Pocket-Pack Unboxing

**What it does.** Hands-only overhead: three colourways out of the box, the pocket demonstrated,
the offer lettered in post. It carries the multi-pack offer better than any other format because
it shows three physical pairs rather than asserting a bundle.

**No face, no voice claim about results.** If a voiceover is used, it names colours and
construction — nothing about bodies, nothing about results. The colour word lands on the matching
garment on the beat.

### Prompt template

```
ACTIVE REFERENCES

@Image 1 = GARMENT A — [COLOURWAY 1] [PRODUCT TITLE] leggings. Defines colourway, waistband,
seams, pocket placement only.
@Image 2 = GARMENT B — the same leggings in [COLOURWAY 2]. Same cut; colour only.
@Image 3 = GARMENT C — the same leggings in [COLOURWAY 3]. Same cut; colour only.

All three are the same size and the same cut. The reference sheets' backgrounds and layouts are
not the scene. Zero video references.

STYLE
A first-person overhead unboxing recorded on a phone held in the left hand, over a warm,
tidy table in daylight. Casual, the camera breathing with the body. Real cardboard grain, tissue
crinkle, true fabric colour, visible knit texture. Normal speed, hard cuts.

GEOMETRY
A plain light wood table on a plain floor; a plain pale wall behind. Dressing, fixed in every
stage and all unbranded, along the far edge only: a plain ceramic mug, a closed plain notebook
with a wooden pencil, a small plain bowl. The near two-thirds of the table is clear wood — the
working area. The person sits at the near edge, below frame; head, face and torso never enter the
frame. Their RIGHT forearm and hand enter from the lower-right corner and do all the handling;
the left hand holds the phone and never appears.
Tabletop map for 5-15s: [COLOURWAY 1] at x 25%, [COLOURWAY 2] at x 50%, [COLOURWAY 3] at x 75%,
each folded into a neat rectangle in a row across the centre depth; the opened box at x 80-100%
at the far right of the working area.

LIGHTING
Warm afternoon daylight from a window off frame-right, slightly above table level, as the only
key; soft shadows fall left; a pale wall bounces gentle fill. Identical in every stage.

COLOR
Light wood, pale wall and plain ceramics as the bed; the three colourways are the only saturated
elements and stay true to their references. Natural grade, phone contrast, no bloom.

CAMERA
15 seconds, four stages, hard cuts at 2 / 5 / 8s; 8-15s is one continuous take. Phone in the left
hand above the near table edge, 0.6 m up, looking down 50-60°. Small physical moves only — a lean
in, a drift back, a tilt following the hand — with living handheld micro-motion, never shake.

PHYSICS
The box has weight: cardboard drag and a soft thump on set-down. The lid pivots on its rear hinge
and stays attached. Tissue folds hold. The fabric is soft four-way-stretch knit with real weight:
it moves only under the hand, folds keep their shape on the table, and when lifted at one point
it hangs from that point — the held waistband high, the legs falling in a loose diagonal with soft
vertical folds, the hem swinging once before it settles. Set down, it lands in a soft heap and
flattens only where the hand smooths it. One right hand, five fingers, believable grips.

RULES
1. One right hand, one box, three pairs of leggings, the fixed dressing — nothing else on the
   table, nothing on the wall. The face and body never enter frame.
2. Each colourway is its own garment and keeps its colour, cut, waistband and pocket in every
   frame. All three are the same cut; only the colour differs.
3. NO BRANDS — every object in frame is a plain, generic, unbranded version of itself: the box is
   plain kraft or plain matte with no printing, the tissue is plain, the mug and notebook are plain.
   The leggings carry NO waistband logo, NO care-tag text and no printed mark of any kind, at any
   frame and any distance. If an object could be read as a known brand, make it plainer.
4. Fingers stay clear of the waistband face and the pocket opening when the garment is held up;
   grips land on the waistband edge and the hem.
5. Layout continuity follows the tabletop map; the dressing never moves.
6. No readable text anywhere in the image. No captions, no subtitles, no watermarks. The
   lower-centre table stays clear from 11-15s for the CTA added in editing.

ACTING TASKS
Showing a friend what arrived — quick and offhand, the hand landing on the thing being named.
Nothing sold to camera. From 8s the hand holds one pair up the way anyone holds a new garment:
one-handed, a little crumpled, a small shake to see it hang, then puts it back and tidies it.

ACTION TIMING

0-2s — SHOT 1 — BOX ARRIVES, table wide:
First frame: the closed plain box already sliding in from the near edge under the right hand. It
is pushed to centre → soft thump → the camera dips 5 cm with the lean → the thumb settles under
the front lid edge.
END STATE: closed box at centre, thumb under the lid edge. Hard cut.

2-5s — SHOT 2 — OPEN AND REVEAL, camera leaning in:
2-3.2s: the hand lifts the lid on its rear hinge → lid upright. 3.2-4.2s: the left tissue flap
folds out → then the right. 4.2-5s: the hand withdraws to the box edge; the camera leans in 10 cm;
[COLOURWAY 1] lies folded on top, its waistband and pocket readable, the edges of the other two
visible beneath.
END STATE: open box, lid upright, three pairs inside, [COLOURWAY 1] on top. Hard cut.

5-8s — SHOT 3 — THREE COLOURS, table wide, camera settling back 10 cm:
First frame, editorial jump: the box is empty at the far right, lid upright; the three pairs lie
folded at x 25 / 50 / 75%, filling the working area. 5.0s: a fingertip taps the hem corner of
[COLOURWAY 1]. 5.9s: the fingertip moves right and taps [COLOURWAY 2]. 6.8s: taps [COLOURWAY 3].
7.2-8s: the hand slides back left and hovers over [COLOURWAY 1].
END STATE: three colourways separate and readable, the hand over the first. Hard cut.

8-15s — SHOT 4 — LIFT, LOOK, PUT BACK, one continuous take:
8-9s: the hand grips [COLOURWAY 1] by the waistband and lifts → the garment unfolds under its own
weight and hangs from that one point, legs in a loose diagonal, hem swinging once; the knit texture
and the flatlock seam read across the folds, the pale wall soft behind. 9-10s: one small shake →
the folds loosen and resettle, still hanging naturally, never flat → a quarter turn of the wrist
brings the side pocket into the window light. 10-11s: the other hand enters, slides a plain dark
phone into the side pocket and releases it; the phone stays seated and the pocket holds its shape.
11-12.5s: the garment lowers onto its spot at x 25% → it lands in a soft heap → the camera tilts
down with it, no cut, and drifts back 15 cm. 12.5-14s: the hand flattens the heap — the palm
smooths it once, the fingers straighten the hem corner → it lies roughly square again beside the
other two. 14-15s: the hand slides to the lower-right corner and rests.
END STATE: three pairs in their row, box at the far right, the hand at the corner, the
lower-centre table clear to the last frame.

AUDIO
[SFX] Cardboard drag and thump, the lid pivot, tissue rustle at 3.2-4.2s, three soft fabric taps
at 5.0 / 5.9 / 6.8s, the fabric lift and one shake at 8-10s, the phone settling into the pocket at
10.5s, a soft landing at 11.5s and smoothing at 12.5-14s, quiet room tone throughout. [Music] None.
[Dialogue] None — any voiceover is added in the edit.

HOLD FOR THE FULL TIMELINE
One right hand; the face and body never enter the frame.
Exactly three pairs, same cut, in their reference colourways; colours stay true.
NO waistband logo, NO care-tag text, no brand mark on any object at any frame or distance.
The phone stays seated in the pocket from 10.5s onward.
The tabletop map and the dressing hold across all three cuts.
No on-screen text; the lower-centre table stays clear at 11-15s for the CTA.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709,
square pixels, with AAC audio at 48 kHz and no clipping.
```

**If you add a voiceover**, the lines name colours and construction only:

```
0-2s   "Okay — this just came in."
2-5s   "Three pairs. Let me get this open."
5-8s   "[Colourway 1] — [colourway 2] — [colourway 3]."
8-11s  "Side pocket, deep enough for a phone. Watch."
11-15s "Pick your colour, link's below."
```

Nothing about bodies, nothing about results, no price spoken (G2). Vary the prosody per beat — a
flat read is the single most common defect in these.

---

## The post pass — motion graphics

Generate clean; letter afterwards. This keeps claims editable and means a changed offer costs an
edit, not a re-render.

```
Work as my motion designer and video editor. Add finished motion graphics to the attached video
and render the result. Execute the edit, not just a written plan.

Start by inspecting the entire video: cuts, speech, faces, hands, garment movement and the space
available for text. Follow the attached brand references for typography and composition.

Preserve the original footage, duration, cuts, playback speed and audio unless I explicitly ask
otherwise. Do not generate replacement scenes and do not add an extra ending. Do not duplicate
text already baked into the video.

Use the exact screen copy from my brief. Do not invent discounts, prices, review counts, ratings,
results or product claims. Add subtitles only when requested. If an essential CTA or message is
missing, ask one focused question.

Visual approach: restrained, native-looking typography. The garment stays the focus. Keep every
graphic clear of hands and of the garment for its entire appearance; use subtle local darkening
for contrast where needed, never a bar across the product.

Give each graphic a deliberate entrance, a readable hold and a coordinated exit. Animate text and
background as one composition. Avoid repetitive bouncing and the same entrance on every scene.
Synchronise graphics with the relevant action.

Place the offer plate only in the cleared area the generation reserved for it.

First create and inspect representative frames from the opening, the busiest scene and the ending,
plus one complete animated transition, as an internal quality check, then continue without waiting
for approval on routine choices.

Keep new text and graphics editable and save a separate working copy.

Review the finished video at normal speed, including transition frames, text readability at phone
size, audio sync and the final frame. Fix visible problems before delivery.

Deliver the finished MP4 at 1080x1920, 24 fps, plus the editable project. State what you changed
and what you actually checked. If rendering or playback verification is unavailable, say so.
```

### The only plates allowed

| Plate | Copy | Source |
|---|---|---|
| Hook line | the benefit or the question | the brief |
| Offer | the live offer string | the Shopify Function (G3) |
| Price proof | e.g. "3 pairs $99.90 — $33.30 each" | recomputed from the live variant price |
| CTA | "Shop now" / "Pick your colour" | — |
| Terms | "Free shipping over $75" | verified live, or omitted |

Everything in `claims-ledger.md`'s banned list stays off the plate, including in subtitles.

---

## Pre-ship checklist, per video

- [ ] Frame 0 is the garment. Fit turn complete by 3s. No face-first opener. **(G1)**
- [ ] No waistband logo, no care-tag text, no third-party mark at any frame or distance. **(G4)**
- [ ] Every test or demonstration shown is one the garment genuinely passes.
- [ ] No review count, no star row, no body/weight language, in vision or in audio. **(G2)**
- [ ] The offer plate matches the live Function, not a listing query. **(G3)**
- [ ] Creator rights on file for every clip used. **(G4)**
- [ ] Inventory real for the colourways shown. **(G5)**
- [ ] Export 1080×1920, 24 fps, H.264, Rec.709, AAC 48 kHz.
- [ ] Delivered staged / Paused, preview sent, awaiting approval. **(G6)**
