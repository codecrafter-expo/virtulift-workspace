# UGC Multi-Look — 13s video prompt

The article's three-look UGC prompt, rebuilt for the UltraSculpt™ High-Rise Pocket Legging. Same
framework, same block order, same stage timings, same rules structure. What changed is what the
blocks describe.

**The one structural translation:** in the source the *bag* is the constant carried across three
outfits. Here the *legging* is the constant **worn** across three outfits, and the layers on top
change. So the bag's PHYSICS and RULES (strap on the right shoulder, never set down) become the
legging's (knit under tension, waistband flat, phone in the pocket, never changed between looks).

## Reference images

| Token | What it is | File |
|---|---|---|
| `<<<image_1>>>` | WOMAN / HOME LOOK | `2026-10-12-refs/ref1_home.png` |
| `<<<image_2>>>` | WOMAN / GYM LOOK | `2026-10-12-refs/ref2_gym.png` |
| `<<<image_3>>>` | WOMAN / TRAVEL LOOK | `2026-10-12-refs/ref3_travel.png` |
| `<<<image_4>>>` | LEGGING | the live PDP Black hero (`01_Black`) |

Looks 2 and 3 were generated with look 1 as the identity anchor, so the face carries. Image 4 is
the real product photo, not a render.

---

## The prompt

```
ACTIVE REFERENCES
<<<image_1>>> = WOMAN / HOME LOOK — defines her face and the full outfit only: relaxed oversized
cream wool blazer worn open, plain white crew-neck tee tucked in, black high-waisted full-length
training leggings, black leather loafers. 100% match at every distance.
<<<image_2>>> = WOMAN / GYM LOOK — same face; defines the outfit only: fitted black cropped tank
top, the same black high-waisted full-length training leggings, plain white chunky training shoes,
a plain white towel over one shoulder.
<<<image_3>>> = WOMAN / TRAVEL LOOK — same face; defines the outfit only: oversized heather-grey
hoodie worn loose, the same black high-waisted full-length training leggings, plain white low-top
trainers, a plain dark phone in the side pocket.
<<<image_4>>> = LEGGING — defines the black high-waisted training legging exactly: wide flat
sandwich waistband, side pocket on the thigh, streamlined shaping seams, flatlock stitching, matte
four-way-stretch knit, full length. 100% match at every distance.
Zero video references, zero audio references.

STYLE
Real phone UGC, 9:16, shot on a current iPhone main camera: phone contrast, slight edge stretch,
everything in focus, no cinema grain. Three real, well-kept locations that read instantly. HOME: a
warm mid-century living room — white painted brick wall, exposed pitched wood-beam ceiling, dark
walnut plank floor, a tan leather swivel lounge chair, a walnut sideboard, a tall fiddle-leaf fig
in a white pot, small potted plants on a low shelf. GYM: a clean locker room — pale sage metal
lockers on both sides, light grey rubber floor, a wooden bench with two folded white towels, round
ceiling downlights. AIRPORT: a bright departures hall — speckled terrazzo floor, rows of check-in
desks with blue information screens too far to read, a column, a steel bin, a few blurred
travellers far behind her.

LIGHTING
HOME: warm afternoon window daylight from camera-right, soft shadows on the walnut floor, no window
in frame. GYM: even white overhead downlights, slightly cool, small pools on the floor. AIRPORT:
bright flat mix of daylight and ceiling light, small specular hits on the terrazzo.

COLOR
Phone-neutral. Cream and warm wood at home; black and white on grey at the gym; heather grey and
speckled white at the airport. The black legging is the one constant colour across all three.

CAMERA
13 seconds of source footage, three stages separated by two hard cuts, one location each. Handheld
by a friend at chest height, walking backwards and stepping in, natural sway, no zooms. HOME opens
on the LEGGING close and travels to a full-length frame; GYM stays full-length throughout; AIRPORT
starts full-length and ends on the approaching legging.

PHYSICS
The LEGGING is the same garment in every look; the waistband sits flat and high and never rolls as
she walks; the knit stretches visibly at the knee with each stride and recovers; the side pocket
holds a plain dark phone that stays seated and moves with the thigh; the oversized blazer and
hoodie move loose around her; heels contact the floor audibly.

RULES
1. Same face from <<<image_1>>>-<<<image_3>>> in every stage; outfits change exactly as the
   references define; nothing mixes between looks.
2. The LEGGING is <<<image_4>>> in all three looks — same waistband, side pocket, seams and length;
   she is wearing it in every frame and it is never changed, covered or swapped.
3. Follow exactly the prescribed continuous action sequence in each stage; no extra gestures. HOME
   includes the specified walk, stop and one full turn. No phone in hand, no extra props.
4. Every prop and surface is plain and unbranded: lockers, towels, bench, sideboard, screens,
   blazer, hoodie, shoes. The legging carries no waistband logo and no care-tag text.
5. Background travellers are far and blurred.

CHARACTER
WOMAN — late twenties, model-tier, relaxed confident walk, chin level, small closed-mouth smile,
one glance to the lens per stage, no posing.

ACTING TASKS
0-7.125s HOME: she walks toward camera along the brick wall past the lounge chair, stops, turns one
slow full 360° on the spot so the back of the legging is seen from behind, finishes facing the lens
with a small smile, one hand brushing the waistband.
7.125-9.041667s GYM: she walks straight toward camera between the lockers, stops one step short,
small nod to the lens.
9.041667-13s AIRPORT: she walks toward camera across the hall while the camera holds its ground,
until the legging fills the frame; her hand checks the side pocket once.

ACTION TIMING
0-7.125s — SHOT 1 — HOME, handheld: opens on the LEGGING filling the frame at her hip under the
open blazer; the camera steps back and rises to full length as she walks toward it, stops, full
turn back-to-front, small smile. END STATE: full-length frontal, legging and loafers visible,
lounge chair and fig behind her.
7.125-9.041667s — SHOT 2 — GYM, handheld: hard cut; full-length, she walks toward camera down the
locker-room aisle in the gym look, bench with towels behind her, stops, nods. END STATE:
full-length frontal one step from camera, waistband flat, legging unchanged.
9.041667-13s — SHOT 3 — AIRPORT, handheld: hard cut; full-length, she walks toward camera across
the terrazzo in the travel look, check-in desks behind; she grows in frame until the last second is
the LEGGING and hoodie hem filling it, her hand at the side pocket. END STATE: legging close, hoodie
hem and waistband visible, phone seated in the pocket.

AUDIO
[Sound design] Natural room tone per location: soft footsteps on wood; echoing footsteps on rubber;
hall murmur and a distant announcement tone at the airport. No dialogue, no music, no subtitles.

HOLD FOR THE FULL TIMELINE
<<<image_1>>>-<<<image_3>>> same face, <<<image_4>>> same legging, at every distance.
The legging worn in all three looks; never changed, covered or swapped.
Waistband flat and unrolled throughout; the phone stays in the side pocket.
One location per stage, the specified action sequence only; hard cuts between locations.
No text, no logos, no watermarks.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square
pixels, with AAC audio at 48 kHz and no clipping.
```

---

## Notes on the translation

Kept exactly as the source has it: the block order and names; 13s split 0–7.125 / 7.125–9.041667 /
9.041667–13; three locations with two hard cuts; handheld-by-a-friend at chest height with no
zooms; HOME opens close on the product and travels out, AIRPORT ends close on it; the numbered
RULES with the per-object unbranded rule at #4; CHARACTER as behaviour only; END STATE on every
shot; the AUDIO bracket tags; HOLD FOR THE FULL TIMELINE; the export line verbatim.

Changed only where the product demands it:
- COLOR's constant is the black legging rather than the cognac bag.
- PHYSICS describes worn-garment behaviour — waistband not rolling, knit stretching at the knee and
  recovering, phone seated in the pocket — in place of a bag swinging on a strap.
- RULE 2 pins the legging as worn and unchanging, where the source pinned the bag to one shoulder.
- The HOME turn shows the back of the legging rather than the back of a suit.
- The AIRPORT close ends on the waistband and pocket rather than on a bag and jacket.

CTA and any offer plate are added in the edit, per the source — the generation stays clean.

---

## Render — 2026-10-12

**Model:** `kling_o3_image_reference` (Kling 3.0 Omni), pro, 10s, 9:16, all four references.
**Output:** 1080x1920, 24 fps, H.264, 10.04s, AAC. **20 credits.**

Seedance 1.5 was costed first at 4.8 credits and is **not usable for this prompt** — it takes only
`start_image`/`end_image`, not an `image_references` array. The models that accept a reference set
are `seedance_2_0` (54 credits at 720p/12s), `seedance_2_5` and `kling_o3_image_reference`. Kling
Omni at pro/10s was the cheapest that takes all four. Note `std` mode errors on cost; only `pro`
returned a price.

Max duration on this route is 10s, so the stage timings were rescaled from the 13s original at the
same proportions (55 / 15 / 30): 0-5.5 / 5.5-6.95 / 6.95-10.

### What held

- Same face across all three stages; no drift between looks.
- The legging is constant and correct in every stage — waistband, side pocket, seams, length.
- All three locations read as specified: mid-century living room, pale-sage locker room, departures
  hall with blue screens and blurred travellers.
- Three outfits change exactly as the references define; nothing mixes.
- Props stayed plain and unbranded. No text, no logos, no watermarks.

### What the model did not follow

1. **Stage proportions were ignored.** Cuts landed at **3.00s and 6.38s** — near-even thirds —
   against the specified 5.5 / 6.95. The 55/15/30 weighting did not survive; GYM got ~3.4s instead
   of ~1.5s, at HOME's expense.
2. **Frame 0 is not the product.** The brief opens on "the LEGGING filling the frame at her hip";
   the render opens on a full-length frontal. The close-on-product opening was dropped at both
   ends — the AIRPORT stage also never tightens to the waistband and pocket.
3. **The phone is in her hand, not the pocket.** PHYSICS and the HOLD block both pin it seated in
   the side pocket; the render has her carrying it in the gym and airport stages.
4. The HOME 360 degree turn is not clearly present in the sampled frames.

### If re-rendering

The timing and opening-frame failures are the ones worth paying to fix, and both are structural
rather than wording problems. Two routes:

- Use Kling Omni's **`multi_shots: true` with a `multi_prompt` array** — one entry per stage. That
  is the native way to pin three shots with their own durations, instead of asking one prompt to
  partition its own timeline.
- Or render the opening product close-up as its own short clip and cut it on in the edit, which is
  cheaper than re-rolling the whole thing.

Pinning the phone into the pocket is likely a reference problem, not a prompt one: image_3 shows it
in the pocket, but the other two looks do not show a phone at all, so there is nothing holding it
there for two-thirds of the film.

---

## The article's actual models — read this before generating anything

The article never states its models in prose, but every prompt block carries a **"Recreate"**
button whose href pins the model. Extracted from the live page:

| Asset | Model in the Recreate link |
|---|---|
| Statics — bag | `nano_banana_2` |
| Statics — clothing | `imagegen_2_0` |
| **Every video, all six** | **`seedance_2_5`** |
| The workflow prompts themselves | `openai/gpt-6-astra` via `/supercomputer` |

The surrounding workflow is **ChatGPT + the Higgsfield plugin + Astra**, with the **Ad Creation
Skill** attached to the Astra chat — that is what makes it repeatable. The "Recreate" buttons point
at `/start/agent?recreate=…&model=…`, so the agent runs the generation with the pinned model.

The article's own UGC bag video: **2160x3840, 24 fps, 12.78s**, with its motion graphics
("1 BAG, 3 OUTFITS", "Swipe to shop", "-20% OFF TODAY") added in the editing pass afterwards.

### Why the first attempt looked like AI slop

It was rendered on **Kling 3.0 Omni**, chosen on cost. Kling ignored the structure: cuts at
3.00s / 6.38s instead of the specified boundaries, no product-close opening, phone in hand instead
of the pocket. The prompt was fine; the model was wrong.

### The corrected run

`seedance_2_5`, `mode: omni_reference`, 9:16, duration 12, four image references, `draft: true`
(36 credits) as a validation pass before committing to full resolution.

Result — the draft follows the brief where Kling did not:

- **Frame 0 is the legging close** at her hip under the open blazer, then the camera travels out to
  full length. This is the article's own opening move.
- **Cuts at 6.62s and 9.17s** against the specified 7.125 / 9.0417 — close, and in the right
  proportions.
- The HOME 360 degree turn is present.
- Warm raking daylight on the walnut floor; the grade reads filmic rather than flat studio.
- All three locations match the brief: white brick and pitched beams, pale-sage lockers with folded
  towels, terrazzo departures hall with blue screens.
- Ends on the legging and hoodie hem filling frame.

### Cost shape for Seedance 2.5 (omni_reference, 9:16)

| Config | Credits |
|---|---|
| **draft (any resolution)** | **36** |
| 480p / 12s | 36 |
| 720p / 12s | 84 |
| 1080p / 10s | 120 |
| 1080p / 12s | 144 |

Draft first, always. `draft_job_id` promotes a validated draft to a full render; note that the cost
probe for that combination errors, so the price is only knowable by running it.
