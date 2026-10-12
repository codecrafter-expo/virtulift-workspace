# Prompt architecture

The block structure the article's video prompts use, and the layout method its static prompts use.
Fill the blocks; don't restructure them.

---

## Video — the blocks, in order

### ACTIVE REFERENCES
Name every reference image, state **what it defines**, and state what it does not.

```
@Image 1 = GARMENT — defines the high-waisted UltraSculpt™ training legging only: colourway,
waistband, side pocket, flatlock seams, streamlined shaping seam. 100% match at every distance. Unbranded.
Not a keyframe: framing, background and lighting are not inherited.
@Image 2 = WOMAN — defines her face, hair and build only.
Zero video references, zero audio references.
```

Also used: `@audio_1 = the voice reference — timbre, pitch, pace and manner only; its words are
not spoken.` And where a reference sheet is involved: *reference-sheet panels are not the scene;
the sheet's background and poses are not inherited.*

### STYLE
The medium and register. `Real phone UGC, 9:16, shot on a current iPhone main camera: phone
contrast, slight edge stretch, everything in focus, no cinema grain.`

### LOCATION
Specific and plain, with what is *not* in frame stated (`no window anywhere in frame`).

### LIGHTING
Per stage, with direction and quality.

### COLOR
What stays constant and what shifts. `Phone-neutral. The garment colourway is the one constant
colour across all three.`

### CAMERA
Duration, stage count, where the cuts fall, the rig, framing per stage, and the prohibitions —
`no zooms`, `horizon always level`, `the lens length is fixed`.

### GEOMETRY / TRANSITION MECHANISM
*(when a layout or a transition needs explaining)* Layer order from camera to background, a
tabletop map with x-percentages, or the physical mechanism of a change:

```
Each floor slab is tall enough to cover her from shoes to head; while it fully covers her, for at
least 6 frames, the hidden cut to the next look sits inside those frames; the new complete look
and its new stance are already in place as the slab's trailing edge clears her. Nothing on her
body changes on screen; the change is a masked edit.
```

### PHYSICS
What has weight and how it behaves. For a held garment: it hangs from the point it is held — the
held waistband is the only high point, the legs fall in a loose diagonal with soft vertical folds,
the hem gathers and swings; it is never flat like a laid-out sheet.

### RULES
Numbered and each checkable against a frame: identity and 100% match at every distance, what may
change and how, continuity across cuts, props plain and unbranded, and `no on-screen text, no
captions, no logos, no watermarks — all plates are added in the edit`.

The no-brands rule is written out object by object:

```
NO BRANDS — HARD RULE FOR EVERY OBJECT IN FRAME: every item is a plain, generic, unbranded
version of itself, in one solid matte colour — no logos, no wordmarks, no letters, no monogram or
repeating-initial patterns, no metal logo plates, no embossed emblems, no designer hardware, no
printed graphics, no tags. If an object could be read as a known brand, make it plainer.
```

### CHARACTER(S)
Behaviour only; appearance belongs to the reference. `late twenties, relaxed confident walk, chin
level, small closed-mouth smile, one glance to the lens per stage, no posing.`

### ACTING TASKS
What the person is doing, moment to moment. Where needed:
`(Safety: gaze always engaged in the task — never a frozen, glassy, unfocused stare; natural blink
cadence.)`

### ACTION TIMING
Per shot: **timecode — SHOT n — what it is — framing**, then the action in sequence with arrows,
then an **END STATE**.

```
0-7.125s — SHOT 1 — HOME, handheld: opens on the GARMENT filling the frame at her hip; the camera
steps back and rises to full length as she walks toward it, stops, full turn back-to-front, small
smile. END STATE: full-length frontal, lounge chair and plants behind her.
```

Every cut is a match cut on the product: orientation, frame position and surface state carry
across the cut without a jump; a cut never resets the rotation.

### AUDIO
`[Sound design]` for ambience, `[SFX]` with timecodes, `[Voiceover]` with exact lines, and
`[Music] None` / `[Dialogue] None` stated explicitly.

### HOLD FOR THE FULL TIMELINE
A short restatement of the constraints that must survive every frame — six to eight lines, each a
single checkable fact.

### Export line
Always last:

```
Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709,
square pixels, with AAC audio at 48 kHz and no clipping.
```

---

## Static — the layout method

1. **Format and canvas** — `Vertical 9:16` or `Create a finished 1080 × 1920 vertical 9:16
   advertising image`.
2. **Medium and quality** — `premium, photorealistic studio product photography with crisp knit
   fabric, realistic seams and natural folds`.
3. **Palette** — named colours.
4. **Negative space as a fraction** — `Leave approximately the top quarter of the canvas entirely
   white.`
5. **Composition by percentage** — `beginning around 25% down the canvas`, `occupying the lower
   two-thirds`, `at around 81% down`.
6. **Product detail** — what is in frame, from which angle, which features visible.
7. **Typography** — exact strings, positions as percentages, weights, colours and alignment to a
   stated left margin (`aligned to a consistent margin of about 6% of the canvas width`).
8. **The render instruction** — `Render every specified word, number and punctuation mark clearly
   and exactly, with no additional copy or logos.`
9. **The exclusion list** — `No people, hangers, props, extra logos, extra slogans, badges,
   borders, watermarks, buttons, or user-interface elements.`

---

## Model-specific syntax

This file gives the shape, not the argument names — those differ per model. Read the
**`fal-video-prompting`** skill before firing a generation; it carries the live-verified schemas,
the model-selection logic and the per-model negative-prompt strategy.

---

## Source

Block structure, the END-STATE convention, the per-object no-brands rule and the percentage-based
static layout method are from @adilinthewildtempo, "High-Performing Ads: 6 Formats for E-commerce
and Services" (higgsfield.ai, 2026-10-03). The prompts in this skill are that structure filled in
for the UltraSculpt™ High-Rise Pocket Legging.
