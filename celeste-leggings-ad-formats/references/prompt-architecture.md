# Prompt architecture

The block skeleton behind formats 4–6, and why each block exists. This is the transferable part of
the source article: the formats are ideas, but the *prompt shape* is what makes a generation
reproducible instead of a lottery.

Use it for video. The short static version is at the bottom.

---

## Why blocks at all

A long paragraph prompt gets partially read. One block per concern means a model that drops a
sentence drops one constraint, not the whole scene — and means you can diff two prompts to see
what actually changed between a take that worked and one that did not.

---

## The thirteen blocks, in order

### 1. ACTIVE REFERENCES
Name every reference image, say **what it defines**, and say **what it does not**.

```
@Image 1 = GARMENT — defines the [colourway] leggings only: colourway, waistband height, seam
lines, pocket placement, hem length. 100% match at every distance. Unbranded.
Not a keyframe: framing, background and lighting are not inherited.
@Image 2 = MODEL — defines her face, hair and build only.
Zero video references, zero audio references.
```

Three things earn their keep here:
- **"only"** — stops a reference bleeding its background or pose into the scene.
- **"100% match at every distance"** — the garment drifts at close range without it.
- **"Not a keyframe"** — otherwise the model reproduces the reference's framing as shot 1.
- **"Zero video references"** — declaring the absence suppresses invented motion references.

Identity and garment ride the **reference frame**, not the prose. Do not over-describe the garment
in text; that fights the image. To change colourway, hold the prompt and swap the frame.

### 2. STYLE
The register, the medium, the grade. `Real phone UGC, 9:16, shot on a current phone main camera:
phone contrast, everything in focus, no cinema grain.` Name what you do **not** want in the grade
— cinema grain, bloom, beauty filter, slow motion — because the default drifts cinematic.

### 3. LOCATION
Specific and plain. A location that reads instantly beats an evocative one. Say what is *not* in
frame (`no window in frame`) — that is usually what ruins exposure.

### 4. LIGHTING
Per stage, with direction and quality. For a demonstration video, state that the lighting is
**identical across tests** — otherwise a pass can be attributed to a lighting change, and the
demonstration proves nothing.

### 5. COLOR
What is saturated and what is muted. For Celeste: the colourway is the only saturated element;
everything around it is muted. Add `neutral grade, no bloom`.

### 6. CAMERA
Duration, stage count, where the cuts fall, the rig, the framing per stage, and the prohibitions.

```
13 seconds, three stages separated by two hard cuts, one location each. Handheld at hip height,
small natural sway, no zooms. Each stage opens on the garment and widens.
```

`No zooms` matters: "the camera gets closer" should mean the camera *travels*, which parallaxes
correctly. A zoom does not and reads as stock footage.

### 7. GEOMETRY / TRANSITION MECHANISM *(only when a transition needs explaining)*
Layer order from camera to background, and the physical mechanism of any change. This is the block
that makes a colourway swap work: an occluding element passes, the cut sits inside the covered
frames, the new look is already complete as the occluder clears.

```
Each occluding element is tall enough to cover her from shoes to head; while it fully covers her,
for at least 6 frames, the hidden cut sits inside those frames; the new complete look is already
in place as the trailing edge clears her. Nothing on her body changes on screen; the change is a
masked edit.
```

Without this, the model morphs the garment on camera, which reads as fake.

### 8. PHYSICS
What has weight and how it behaves. For leggings specifically:

```
The knit stretches visibly under load and recovers when released; the stretch is visible in the
fabric's surface, not implied. The waistband stays flat under a full forward fold. A plain dark
phone has weight and stays in the pocket through every movement. Nothing is sped up.
```

Fabric drape is the single most-failed physical behaviour. A lifted garment **hangs from the point
it is held**: the held waistband high, the legs in a loose diagonal with soft vertical folds, the
hem gathering and swinging once. Say so, or it hangs flat like a sheet.

### 9. RULES
Numbered, each one testable by looking at a frame. The ones that always belong:

1. Garment identity and 100% match at every distance.
2. Continuity of state across cuts.
3. What may change and *how* it may change.
4. The opening-order rule — frame 0 is the garment.
5. **The no-brands rule, object by object:**

```
NO BRANDS — HARD RULE FOR EVERY OBJECT IN FRAME: every item is a plain, generic, unbranded
version of itself in one solid matte colour. No logos, no wordmarks, no letters, no monograms, no
metal logo plates, no embossed emblems, no printed graphics, no tags. The leggings carry no
waistband logo and no care-tag text. If an object could be read as a known brand, make it plainer.
```

A bare "unbranded" is ignored. The enumerated version is what actually suppresses an invented
waistband logo — and a third-party logo on a Celeste garment is a rights problem, not a cosmetic
one.

6. No on-screen text, no captions, no watermarks; plates are added in the edit.

### 10. CHARACTER(S)
**Behaviour only.** Appearance belongs to the reference. `late twenties, relaxed and unperformed;
one glance to the lens per stage at most; no posing.`

### 11. ACTING TASKS
What the person is *doing*, not what they are feeling. A task produces a readable performance; an
emotion produces mugging.

> She is checking the fit the way anyone checks a new pair — a deep squat held at its lowest
> point, one knee lift, then one slow turn. Nothing sold to camera.

If a safety note is needed: `gaze always engaged in the task — never a frozen, glassy stare;
natural blink cadence.`

### 12. ACTION TIMING
The core block. Per shot: **timecode — shot number — what it is — framing**, then the action as a
sequence, then an **END STATE**.

```
0-4s — SHOT 1 — [LOCATION], handheld:
Frame one is the leggings alone, waistband to ankle, already under tension in a held squat. She
rises → one knee lift → one slow full turn → the camera widens to a three-quarter figure.
END STATE: three-quarter figure, colourway complete, waistband flat, phone in the pocket.
```

- **Frame one** stated explicitly. This is where the opening-order rule is enforced.
- **Arrows** for sequence within a shot.
- **END STATE** on every shot. The next shot's match cut is validated against it; without it,
  continuity resets at each cut.
- **Every cut is a match cut on the product** — orientation, frame position and surface state
  carry across without a jump.

### 13. AUDIO
`[Sound design]` for ambience, `[SFX]` with timecodes for specific hits, `[Dialogue]` and
`[Music]` explicitly set to None when they are added in the edit. Silence has to be asked for.

### 14. HOLD FOR THE FULL TIMELINE
A short restatement of the constraints that must survive every frame. Redundant on purpose: it is
the block that survives when a long prompt is partially attended to. Six to eight lines, each one
a single checkable fact.

### Export line
Always last, always literal:

```
Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709,
square pixels, with AAC audio at 48 kHz and no clipping.
```

---

## Model-specific syntax

This file gives the **shape**. It does not give the argument names, and those differ per model —
one uses `start_image_url` where another uses `image_url`, enhancer flags are named differently,
and negative-prompt support is uneven.

**Read the `fal-video-prompting` skill before firing a generation.** It carries the live-verified
schemas, the model-selection logic, the per-model negative-prompt strategy and the safety-filter
gotchas (several models false-flag body-centric wording on lower-body shots — another reason to
frame on the garment).

---

## The static version

Image prompts need far less, but the same discipline applies. Order:

1. **Format and canvas** — `Vertical 9:16, 1080×1920` or `Create a finished 1080 × 1920 vertical
   9:16 advertising image`.
2. **Medium and quality** — `premium photorealistic studio product photography, crisp knit, real
   seams, natural folds`.
3. **Palette** — named colours, the brand's own: white, `#333`, `#DDD`, `#244317`.
4. **Negative space, declared as a fraction** — `leave approximately the top third of the canvas
   as clear, evenly lit background`. This is what reserves room for the post plate. Fractions work;
   "leave room for text" does not.
5. **Composition by percentage** — `the stack starts around 34% down the image and extends to
   about 93%`. Percentages place things; adjectives do not.
6. **Product detail** — what is in frame, from which angle, with which features visible.
7. **Typography, if any is baked in** — exact strings, exact positions as percentages, exact
   weights and colours, then `Render every specified word, number and punctuation mark clearly
   and exactly, with no additional copy or logos.`
8. **The exclusion list** — `No people, hangers, props, extra logos, extra slogans, badges,
   borders, watermarks, buttons or user-interface elements.`

**Celeste preference: bake no copy at all.** Reserve the space, letter in post. A baked price goes
stale the day the offer changes and cannot be fixed without a re-render — and the offer here has
changed under creative before.

---

## Source

Block structure, the END-STATE convention, the per-object no-brands rule and the percentage-based
static layout method are adapted from @adilinthewildtempo, "High-Performing Ads: 6 Formats for
E-commerce and Services" (higgsfield.ai, 2026-10-03), a teardown of ~10,000 e-commerce ads. The
prompts in this skill are Celeste's own; the opening-order rule in G1 deliberately contradicts the
source's selfie-hook pattern on the strength of this account's own purchase data.
