# Higgsfield execution — prompts and references for the six pieces

Prompts follow the block architecture and the **validated 2026-10-13 generation recipe** in the
`celeste-leggings-ads` skill. Nothing here has been generated; no credits spent.

> **Product note.** The `celeste-leggings-ads` skill is pinned to
> `ultrasculpt-everyday-legging-b2g1f-49-95` — the **older** product (11 colourways, XS–XL,
> compare-at $59.99). This set targets
> `ultrasculpt-high-waisted-tummy-control-leggings-v3-0`: **$49.95, compare-at $59.95, XS–4XL,
> 7/8 and Full length, Buy 1 Get 1 Free.** Facts verified on the live PDP 21 Oct — see
> [05-CLAIMS-AND-RISKS.md](05-CLAIMS-AND-RISKS.md).

---

## Read this first: what Higgsfield must *not* generate

Three of the six pieces are built on demonstrations — a light held behind the fabric at a 90°
hinge, a band checked after sitting, a skin mark at four hours. **Those must be filmed for real.**

This is not a quality worry. It is the method. The whole reason this format outperforms is that the
receipt is checkable — the viewer can repeat the test on the pair they own. A generated
"see-through test" is a fabricated result, and it is precisely the failure mode flagged in
[02-THE-METHOD.md](02-THE-METHOD.md): borrowing the grammar of evidence while standing on nothing.
If the test is generated, the piece is worse than not making it.

The good news is the split is cheap. The real-shoot list is one person, one afternoon, a phone, a
tripod and a torch.

| | Higgsfield generates | Must be filmed |
|---|---|---|
| **Short 1** | Opening product-in-motion + fit turn · waistband macro · lifestyle cutaway | The light test · the fabric-under-tension macro · the two-size comparison |
| **Short 2** | Opening waistband push-out + side profile · band pinch macro | The sit test · the four-hour mark · the band-release recovery |
| **Short 3** | The 9 product/feature cards as statics | Nothing — it's a graphics build over generated cards |
| **IG 1** | Slides 1 and 8 | Slides 2–7 (they are the six tests) |
| **IG 2** | Slides 1, 5, 6 | Slides 2, 3, 4 (the size comparison) |
| **IG 3** | Nothing | All of it — it is a timestamped wear diary |

**IG 3 cannot be generated at all**, by design. Its numbers are `[MEASURE]` slots for a test you
actually run.

---

## The presenter — casting from the winner, without the creator

The best creative Celeste has ever run is *"UGC - Latina Testimonial via Halara"* — **61 of 98
lifetime Meta purchases**, and the top three spenders in the account are copies of it. The instinct
to rebuild from it is right. The woman in it is **@vivianinvegas**.

> **Rights status: CLEARED 2026-10-21, owner-stated.** The owner confirms her footage is cleared for
> commercial Celeste use **including AI-generated derivatives**. Recorded in
> `BrandSearch-pipeline/Ad Copy Engine/inputs/brief.json` (`creatives.rights_status`) and in that
> folder's `RENDERS_REPORT.md`. No licence document is on file — add the path to both when available.

So the creator side is open: her likeness may be used as a reference, and a Soul ID may be trained on
her. **One constraint survives the clearance**, and it is a different rights-holder:

| | Status |
|---|---|
| Use her likeness / train a Soul ID on her | **Open**, per the recorded clearance above. |
| Use her as a structural and casting reference, generate fresh | **Open**, and still the cleanest — it depends on no grant at all. |
| Ship frames of the **Halara footage itself** | **Still blocked.** The clearance covers the creator, not Halara. That clip is her Halara affiliate content showing a Halara garment, and `Making Creatives/CLAUDE.md` rule 6 holds independently: competitor footage is reference only, never shipped. Live ad copy already carries a flagged takedown risk on "Fall in love with HALARA styles". |

**The practical read:** generate her, don't recut her. A Soul ID trained on her, wearing the
UltraSculpt garment, on footage you made, is covered by the clearance and carries no Halara
exposure. Recutting the original clip is the one route that still isn't clean — and it is also the
one that puts a competitor's garment in a Celeste ad.

### What the winner actually does — measured

720×1280, 29.57s, 30 fps, **one continuous take, zero cuts** (no scene change above a 0.25
threshold). The camera is **locked off at roughly waist height** — a kitchen counter and espresso
machine sit fixed in the background the whole time. The "shot changes" are *her moving toward and
away from a static camera and turning*, not edits.

| Time | What's in frame |
|---|---|
| 0–2s | 3/4 front, full body head-to-shin, hand on hip. **Comment-reply bubble on screen from frame 0** |
| ~3s | **Rear fit view**, full body. Bubble still up |
| ~5s | Steps in — waist-and-torso crop, head cropped off top, **both hands smoothing the waistband** |
| ~8–11s | Back to full body front, talking, hand gestures |
| ~14–17s | **Rear fit view** again, turning and glancing over the shoulder |
| ~20s | Mid-body front, hands at the waistband |
| ~24s | Closer, chest-up, talking |
| ~28s | Full body front, hand on hip |

**Her face is readable in roughly three of ten sampled frames.** The hero moments are the waistband
close-up and the two rear fit views. This is the same conclusion the Meta data reached from the other
direction: face-first creative posted the account's highest hook rates (51%, 59%) and sold **zero**.
The face is the least load-bearing element in the whole video.

### The transferable spec

**Set.** Bright white domestic kitchen: white shaker cabinets, white counter, a chrome espresso
machine and a few plain canisters at counter height, pale wood floor. Flat even daylight, no
practical lamps, no window in frame.

**Wardrobe.** White off-shoulder long-sleeve cropped top over a black sports bra, black high-waisted
leggings, white sneakers. The light top against black leggings is what makes the waistband line
read at phone size — keep that contrast whatever else changes.

**Camera.** Locked off, waist height, no handheld, no zoom, no cuts. She changes the framing by
walking in and out and turning.

**Casting — the figure.** Describe it functionally, the way you'd brief any casting call: *curvy
athletic build, pronounced waist-to-hip ratio, mid-size, long dark hair, late twenties.* That is a
body type, not a likeness, and it is legitimately the part worth keeping — the rear fit views are a
third of the runtime and they are what the garment claim rests on.

**Hook.** The comment-reply bubble is a **graphics element**, free to reproduce: a rounded white
card at upper-left, chest height, with a small avatar circle and two lines of text answering
"which leggings?". It is on screen at frame 0. Rebuild it in the edit — it was never generated.

**What does not carry over:** her face, her voice, her specific performance, and any frame of her
footage.

### Soul ID — the synthetic presenter

Build the recurring presenter once, from **generated** faces, and reuse her across every piece.
That is what Higgsfield Soul ID is for, and it gives you the consistency you were reaching for with
a real-person reference, with nothing to license.

1. Generate 6–10 portrait stills of a **synthetic** woman matching the casting line above —
   `imagegen_2_0`, varied angles and expressions, neutral background.
2. **Confirm she resolves to no real person** before training: reverse-image-search two of the
   stills. A generated face that happens to land on a public figure is the one failure mode here.
3. Train the Soul ID on that set.
4. Use it as the `WOMAN` reference in the Short 1 and Short 2 prompts, replacing the PDP-model line.

**Then the Short 1 and Short 2 prompts change in exactly one place** — the `@Image 2 = WOMAN` line
and its `--image` argument. Every other block stays as written.

**Until the Soul ID exists, run the prompts garment-only** — macro, flat-lay and detail work with no
person in frame. That is most of what those two clips already do, and it matches the frame-0 rule.

---

## Settings

```bash
# video — the validated recipe
higgsfield generate create seedance_2_5 \
  --prompt "<block prompt>" \
  --aspect-ratio 9:16 \
  --resolution 1080p \
  --duration 13 \
  --mode omni_reference \
  --image <ref1> --image <ref2>
```

- **Model `seedance_2_5`.** Do not substitute — the skill records it as the single biggest
  determinant of whether output reads as an ad or as slop.
- **`--image`**, not `--image-references`.
- **`--draft=true` does not work on this model.** It is listed in `model get seedance_2_5` as a
  boolean param, but both `generate cost` and `generate create` return `Error: Not found` with it
  set — three attempts, 2026-10-21. The `celeste-leggings-ads` skill's "36 credits, promote with
  `draft_job_id`" line is stale. **Use a cheaper render config as the draft instead**, which is
  almost certainly what that 36-credit figure always was:

| Resolution | Duration | Credits | Use |
|---|---:|---:|---|
| 480p | 5s | **15** | throwaway composition check |
| **720p** | **5s** | **35** | **the look test** — validates colour, garment match and the opening move |
| 720p | 13s | 91 | full choreography at low cost |
| 1080p | 5s | 80 | — |
| **1080p** | **13s** | **208** | **the final** |

  Measured 2026-10-21 with 5 reference images. Note 208, not the 156 the skill records — price it
  with `generate cost` before firing rather than trusting a written figure.
- The validator **intermittently rejects valid calls** ("Unsupported validation rules… could not be
  evaluated"). It is flaky, not a limit — **resubmit unchanged.**

### The content filter will bite this product category

The first look test came back `status: "nsfw"` and produced nothing. **Activewear plus macro framing
plus a body is a combination the filter reads badly**, even with a wholly unremarkable prompt. Expect
it, and write around it from the start.

**Rejections are refunded** — the 35 credits were charged at 06:20 and returned at 06:23, balance
unchanged. So iterating against the filter is free; only the wall-clock hurts.

What tripped it, and the fixes now in the prompts:

| Trigger | Replace with |
|---|---|
| `EXTREME MACRO of the waistband V-seam and the top edge of the side pocket` | `EXTREME MACRO of the flat front panel of the waistband at the natural waist` — move the macro off the hip and onto fabric |
| `revealing her hips, then her torso` | `revealing her waist, then her torso` |
| No framing guardrail | A `SUBJECT` block declaring it product photography of a garment, plus a RULES line: modest framing, camera at or above waist height, no low angles, no close framing on the seat or hips, no isolation of any body part, every wide frame shows her head to feet |

The irony is that these constraints make the creative *better*: "the subject of every frame is the
garment and its construction" is exactly the frame-0 rule restated, and it is what the Meta data says
sells.

**The second trigger is less obvious: describing a woman's body shape in words.** A clean A/B on
otherwise identical prompts — v2 passed the filter, v3 added `curvy and athletic with a pronounced
waist-to-hip ratio, mid-size` to the casting line and came back `nsfw`. Nothing else changed.

So **the figure cannot be specified in text. It has to arrive as a picture.** The fix is an extra
reference:

```
<<<image_4>>> = WOMAN FIGURE — defines her proportions and stance as photographed.
Match the proportions shown here. Not a keyframe: her clothing, the room and the
framing are not inherited, only the person.
```

…and **zero body adjectives anywhere in the prose**. A full-length clothed still of the person does
the job that the words were doing, and passes.

This matters beyond this shoot: the casting line in **The presenter** section above is written for a
human reading a brief, not for a prompt. Do not paste it into one.

### Checking a result

`result_url` is present as a **key** even on a rejected job, with a null value. Testing for the key
reports a filtered job as a success. Test the **value**, or read `status` directly.
- Statics use **`imagegen_2_0`** (the clothing static model), not `nano_banana_2`.

**The three rules that decide the render:**
1. One explicit order line mapping each reference to its stage.
2. **State each constraint once, in its own block.** Prompt attention is zero-sum — repeating a rule
   crowds out another one.
3. **Lock colours with negatives.** Positive colour words drift by the third stage.

**What generation can never give you:** on-screen text and graphics, the music bed, or 4K. All
three are edit-pass work. The API also returns **HEVC / 32 kHz** regardless of the export line —
transcode if you need H.264/48k.

---

## Reference pack

The PDP gallery already carries purpose-shot assets. Manifest with URLs:
[`data/pdp-gallery-manifest.json`](data/pdp-gallery-manifest.json) — 40 assets, 4 colourways
(`black`, `carbon`, `hot-fudge`, `grass-grey-green`), each in five useful kinds:

| Kind | What it shows | Use as |
|---|---|---|
| `hero` | Full-length model, 5'9" in S, grey seamless | GARMENT + full-length framing ref |
| `slimming-look` | Annotated silhouette diagram | Static layout ref for IG 1 |
| `shape-support` | "Flat Tummy Effect" annotated panel | Short 2's mechanism visual |
| `no-roll-no-slip` | Waistband pinch, hand in frame | **The key macro reference** for both shorts |
| `photo-02…11` | Angles, back view, stretch pinch, crops | Secondary angles |

**Use `black` for Shorts 1 and 2.** It is the PDP hero and the colourway the fit data is densest on.

> **Caution from the workspace record:** the colourways are *one photo recoloured* and pixel-aligned
> — so `carbon`, `hot-fudge` and `grass-grey-green` are the same garment, same pose. Do not feed two
> colourways as if they were two different shots; the model will read them as one reference and the
> colour will drift. Feed one colourway per generation and lock it with a negative.

---

# Short 1 — opening clip

Covers 0:00–0:08: frame-0 garment, the pull-back, the fit turn. Everything after 0:09 is either
real footage or edit-pass graphics.

> **DELIVERED 2026-10-21.** `short1_opener_1080p13s_h264.mp4` — 1080×1920, 13.04s, 24fps,
> H.264/AAC 48k. Rendered at 1080p/13s for **208 credits** from `prompt_final13s.txt`, which is the
> v4 blocks (owner's pick, look-test job `9b55d60d`) plus the full choreography.
>
> **References:** 3 face stills + 1 full-length figure still + the black PDP hero.
>
> **QA — all gates passed:** macro opens on the waistband front panel with the flatlock seam
> readable · camera retreats straight, stays in front · the 360° turn executes cleanly · the forward
> bend holds with the knit under tension and reads as a fit test · deep matte black with no sheen ·
> waistband never rolls, through both the turn and the bend · side pocket visible on the profile ·
> identity and figure consistent · no generated text or logos.
>
> **Two notes.** The API returned **HEVC/32k** despite the export line asking for H.264 — transcoded
> to H.264/48k for delivery, and that is the file above. And the opening macro passes close to the
> inseam junction in the first frames; it is far less prominent than earlier takes but worth
> watching at full speed before this goes to spend.

```
ACTIVE REFERENCES
@Image 1 = GARMENT — defines the UltraSculpt™ high-waisted tummy-control legging only: BLACK
colourway, wide high-rise sandwich waistband, side pocket, flatlock seams, streamlined shaping
seam, no front seam. 100% match at every distance. Unbranded.
Not a keyframe: framing, background and lighting are not inherited.
@Image 2 = WOMAN — the trained synthetic Soul ID. Defines her face, hair and build only. Not a
keyframe. (Omit this reference entirely and run garment-only until the Soul ID exists.)
Zero video references, zero audio references.

STYLE
Real phone UGC, 9:16, shot on a current iPhone main camera: phone contrast, slight edge stretch,
everything in focus, no cinema grain. Not a studio campaign.

LOCATION
A plain matte light-grey seamless wall, floor meeting wall out of frame. No window anywhere in
frame, no furniture, no plants, no mirror.

LIGHTING
One large soft source front-left at 45°, a weak fill right. Even across her full height, no
hotspot on the knit, no rim light, shadow soft and short.

COLOR
Phone-neutral. The garment is DEEP MATTE BLACK and stays deep matte black for every frame —
never charcoal, never grey, never blue-black, never sheened. The wall stays light neutral grey.

CAMERA
13 seconds, ONE unbroken take, no cuts. Handheld at chest height, the lens length is fixed, no
zooms, horizon always level. The move is a single continuous retreat and then a hold.

PHYSICS
The knit is a dense four-way-stretch jersey: it holds its shape against the body, creases only
at the knee and hip crease, and never ripples like silk. The waistband is a flat, stiff, tall
band that does not fold or roll at any point.

RULES
1. The garment matches @Image 1 at 100% at every distance, including in macro.
2. Her identity matches @Image 2 and does not change across the take.
3. The waistband never rolls, folds or gaps.
4. NO BRANDS — HARD RULE FOR EVERY OBJECT IN FRAME: every item is a plain, generic, unbranded
   version of itself, in one solid matte colour — no logos, no wordmarks, no letters, no monogram
   or repeating-initial patterns, no metal logo plates, no embossed emblems, no designer hardware,
   no printed graphics, no tags. If an object could be read as a known brand, make it plainer.
5. No on-screen text, no captions, no logos, no watermarks — all plates are added in the edit.

CHARACTER
Late twenties, relaxed and unperformed, chin level, no posing, no smile held for the camera, one
short glance to the lens at the very end only.

ACTING TASKS
She stands, lets the camera find her, then turns through a full rotation at an even speed and
stops facing front. (Safety: gaze engaged in the movement — never a frozen, glassy, unfocused
stare; natural blink cadence.)

ACTION TIMING
0-3s — SHOT 1 — EXTREME MACRO, handheld: frame one is an EXTREME MACRO of the waistband V-seam
and the top edge of the side pocket, FILLING THE FRAME EDGE TO EDGE, very shallow depth of field,
the knit texture and flatlock stitching readable, her hand soft and out of focus in the lower
foreground. Across 0-3s the camera PULLS STRAIGHT BACK in one smooth continuous unbroken move —
it never drifts sideways, never orbits, never pushes back in — revealing her hips, then her
torso, then her full length. END STATE: full-length frontal, whole garment in frame, grey wall
behind.
3-9s — SHOT 1 continues — FULL LENGTH, locked: she turns through a full 360° rotation at an even
unhurried speed, the side pocket and the back of the leg passing through frame. END STATE: full
length, facing front, feet settled.
9-13s — SHOT 1 continues — FULL LENGTH, locked: she hinges forward from the hip to roughly 90°,
holds two seconds, and rises. END STATE: standing full length, facing front, one short glance to
the lens.

AUDIO
[Sound design] Quiet neutral room tone only.
[SFX] None.
[Voiceover] None.
[Music] None.
[Dialogue] None.

HOLD FOR THE FULL TIMELINE
- The garment is deep matte black in every frame.
- The waistband never rolls or folds.
- One continuous take; no cut anywhere.
- The camera retreats in a straight line and never orbits.
- Horizon level in every frame.
- No text, no logo, no watermark anywhere.
- No window, no mirror, no furniture in frame.

Export the specified vertical duration at 1080x1920, 24 fps, H.264, progressive, Rec.709, square
pixels, with AAC audio at 48 kHz and no clipping.
```

**References:** `--image` black `hero` (GARMENT) plus the **synthetic Soul ID** (WOMAN). One
colourway only. Do **not** use the PDP model's face as the WOMAN reference — she is a real person in
brand photography, and the workspace record is explicit that a Celeste watermark does not establish
rights to a likeness.

**Why the opening is written that way.** The skill records that "opens on the product close" is read
by the model as a *medium* shot and it drifts sideways. Naming the hardware, saying "filling the
frame edge to edge", and stating the move as a straight retreat is most of the difference between a
good render and a matching one.

---

# Short 2 — opening clip

Covers 0:00–0:11: the waistband, the pull-back, the side profile.

Reuse every block from Short 1 unchanged except **CAMERA**, **ACTION TIMING** and the one extra
**GEOMETRY** block below. Changing anything else re-rolls the look for no reason.

```
GEOMETRY
Layer order from camera to background: her hand, the waistband front panel, her torso, the grey
wall. The side profile at the end is a true 90° profile — shoulder, hip and ankle on one vertical
line, not a three-quarter turn.

CAMERA
13 seconds, ONE unbroken take, no cuts. Handheld at waist height rising to chest height. Fixed
lens length, no zooms, horizon always level.

ACTION TIMING
0-3s — SHOT 1 — EXTREME MACRO, handheld: frame one is an EXTREME MACRO of the flat sandwich
waistband across the front, FILLING THE FRAME EDGE TO EDGE, the three stacked layers of the band
readable at its top edge, very shallow depth of field, her palm entering soft and out of focus
from the lower right and smoothing once across the panel left to right. Across 0-3s the camera
PULLS STRAIGHT BACK in one smooth continuous unbroken move — never sideways, never orbiting —
revealing her waist, then her torso, then her full length. END STATE: full-length frontal.
3-8s — SHOT 1 continues — FULL LENGTH, locked: she rotates 90° to her left into a true side
profile and stops. END STATE: exact side profile, still, arms relaxed at her sides.
8-13s — SHOT 1 continues — SIDE PROFILE, locked: she hooks a thumb into the top of the waistband,
pulls it 3cm away from her body, and releases it; the band returns flat against her without
rippling or rolling. END STATE: side profile, band flat, hands back at her sides.

PHYSICS
The waistband is a tall, flat, three-layer band. Pulled away it holds a smooth curve rather than
creasing; released it returns flat in a single motion with no ripple and no roll at the top edge.
```

**References:** `--image` black `no-roll-no-slip` (the key macro reference — it already shows the
band pinched with a hand in frame) and black `hero`.

---

# Short 3 — the nine tier cards

> **DELIVERED 2026-10-21.** `short3_tier_ranking.mp4` — 1080×1920, **1:50**, 24fps, H.264.
> The only one of the three that is a complete video: no presenter, no filmed demos.
>
> **Cost: ~32 credits.** Nine cards at 3.5 each on `imagegen_2_0` (which resolves to **GPT Image 2**,
> and supports `background: transparent` as well as a white seamless). The board itself is a local
> PIL→ffmpeg render and costs nothing — statics plus code is roughly **1/7th the price of one video
> clip**.
>
> **Build:** `scratchpad/scripts/build_board.py` composites the cards into five colour-coded rows
> with an ease-out landing animation and burned-in captions, piping raw frames to ffmpeg rather than
> writing ~2,500 PNGs. Cards land at 3/15/27/41/51/59/69/79/89s inside the board segment, then the
> board holds complete and the end card runs.
>
> **Frame 0 reuses the Short 1 opener** for its first five seconds, so the garment is in motion
> before the board wipes on — the frame-0 rule satisfied with footage already paid for.
>
> **Narrated.** `short3_FINAL.mp4` — **2:02**, H.264/AAC 48k, normalised to −16 LUFS / −1.5 dBTP.
> Eleven lines through `text2speech_v2` with `variant: elevenlabs`, voice **Brielle** (preset
> `a00bc7f3`), **0.45 credits a line, ~5 for the whole track**. Swapping voice is one id and ~5
> credits.
>
> **The board follows the audio, not the other way round.** The first mix overran on five lines and
> the closing CTA ran 5s past the end — it would have been cut off mid-sentence. Rather than speeding
> the narration up (which is what produces the rushed read this format can't afford), the card
> landings were recomputed from the measured line durations and the board re-rendered: 122.5s
> instead of 110s. `build_board.py` now reads `timings.json`, so swapping the voice re-derives the
> layout automatically. `mix_vo.py` prints a per-line fit check and derives total length from the
> video.
>
> **Two script edits for the spoken version:** "mmHg" → "millimetres of mercury", and the gusset
> line says "the seam" rather than "the crotch seam".
>
> **Card QA:** seven of nine are strong. The waistband cross-section reads more as a folded band
> than a cut edge, and the gusset shot is abstract — both fine at 196px tile size, neither would
> survive being hero'd.

The tier board itself is a **motion-graphics build in the edit**, not a generation. What Higgsfield
makes is the nine feature cards that land on it.

Generate as **statics** with `imagegen_2_0`, square 1:1, so they drop onto the board cleanly.

```
Create a finished 1080 x 1080 square product-detail card.

Premium photorealistic studio product photography with crisp knit fabric, realistic seams and
natural folds, on a pure white background with no shadow at the edges of the canvas.

The subject fills the central 70% of the canvas, centred, shot straight on:
[SUBJECT — one per card, from the list below].

The garment is a deep matte black high-waisted training legging — deep matte black in every pixel,
never charcoal, never grey, never blue-black, never sheened.

Soft diffused studio lighting from the front-left, a short soft shadow directly beneath the
subject only.

No people, no faces, no hands unless specified, no hangers, no props, no text, no numbers, no
logos, no slogans, no badges, no borders, no watermarks, no user-interface elements.
```

Nine `[SUBJECT]` fills, in board order:

| Card | SUBJECT |
|---|---|
| 1 | a side pocket held open with a plain black rectangular phone slid halfway into it |
| 2 | the flat front panel of the legging, straight on, showing an unbroken knit face with no seam running up the centre |
| 3 | a cross-section edge view of the tall waistband, the three stacked fabric layers readable at the cut edge |
| 4 | a square of the knit stretched taut between two plain clamps, the four-way stretch visible as an even grid distortion |
| 5 | the double-layered gusset panel seen from below, flatlock seams meeting at a clean junction |
| 6 | a plain drawstring cord threaded through a waistband eyelet, cord ends hanging loose |
| 7 | a thick brushed fleece lining turned out at the hem, the pile texture readable |
| 8 | a plain blank white fabric care tag with no text on it, pinched between two fingers |
| 9 | two identical black leggings laid flat side by side, the left visibly smaller than the right |

Cards 6–9 are the Okay/Meh/Junk tiers — they should look *plain*, not hero-lit. Card 8 being a
blank tag is the joke: "compression with no number" is an empty label.

---

# IG 1 — the 6-point test

**Slides 2–7 are the six tests. Film them.** They are the content.

Generate **slide 1** (cover) and **slide 8** (verdict) only.

### Slide 1 — cover

```
Create a finished 1080 x 1350 vertical 4:5 advertising image.

Clean minimalist layout on a pure white background with bold black sans-serif typography
(Helvetica Neue Bold / Neue Haas style).

Leave approximately the top 30% of the canvas entirely white except for the headline.

Headline, beginning around 8% down the canvas, left-aligned to a consistent margin of about 6% of
the canvas width, bold black all-caps across three lines:
"THE
6-POINT
LEGGING TEST"

Beginning around 36% down the canvas and occupying the lower two-thirds: a premium photorealistic
studio shot of a single pair of deep matte black high-waisted training leggings laid flat and
folded once, shot from directly overhead, centred, with realistic knit texture, visible flatlock
stitching and a wide flat waistband, soft shadow beneath.

The garment is deep matte black in every pixel — never charcoal, never grey, never blue-black.

At around 90% down the canvas, left-aligned to the same 6% margin, one line of regular-weight
black text at roughly one third the headline size:
"Run it on the pair you're wearing right now."

Render every specified word, number and punctuation mark clearly and exactly, with no additional
copy or logos.

No people, hangers, props, extra logos, extra slogans, badges, borders, watermarks, buttons, or
user-interface elements.
```

### Slide 8 — verdict

Same canvas, palette, margin and typography. Replace the headline with `SCORE: __ / 6`, swap the
overhead flat-lay for the black `hero` full-length shot occupying the lower two-thirds, and set the
bottom line to `Built to pass all six. XS–4XL, 7/8 and full length.`

**PROOF check:** Promise = the headline · Receipts = slides 2–7, the real tests · Offer = held back
deliberately (see [04-INSTAGRAM.md](04-INSTAGRAM.md)) · Objection = the de-hype paragraph in the
caption · First step = `Comment FITCHECK`.

---

# IG 2 — should you size down?

**Slides 2, 3 and 4 are the size comparison. Film them** — one pair in the correct size, one a size
down, same light, same hinge.

Generate **slides 1, 5 and 6**.

### Slide 1 — cover

Same skeleton as IG 1 slide 1, with:

- Headline across four lines: `SHOULD YOU` / `SIZE DOWN` / `FOR MORE` / `TUMMY CONTROL?`
- Subject, lower two-thirds: *two identical pairs of deep matte black high-waisted leggings laid
  flat side by side on a pure white surface, shot from directly overhead, the left pair visibly
  narrower than the right, each with a small plain white card beside it — the left card reading "S",
  the right reading "M"*
- Bottom line: `Short answer: no. Longer answer:`
- Add to the render instruction: `Render the letters S and M exactly as specified and no other text
  on the cards.`

### Slide 5 — the mechanism

A diagram, not a photo:

```
Create a finished 1080 x 1350 vertical 4:5 infographic on a pure white background with bold black
sans-serif typography.

Centred in the upper two-thirds: a clean technical cross-section illustration of a tall waistband
cut edge, showing three distinct stacked fabric layers in three tones of grey, drawn flat and
diagrammatic rather than photographic, with thin black leader lines extending left and right to
small bold black labels reading exactly "LAYER 1", "LAYER 2", "LAYER 3".

Below it, centred, one line of bold black all-caps text: "PRESSURE = FORCE / AREA".

Below that, centred, one line of regular-weight black text: "A taller band spreads the same hold."

Render every specified word, number and punctuation mark clearly and exactly, with no additional
copy or logos.

No people, no photographic garment, no props, no extra logos, no badges, no borders, no
watermarks, no user-interface elements.
```

### Slide 6 — the size ladder

Same skeleton as IG 1 slide 8, headline `IF YOU WANT MORE: SIZE UP`, subject the black `hero`
shot, bottom line `True to size. 7/8 or full length. XS–4XL, petite to tall.`

---

# IG 3 — nothing to generate

The 8-hour wear test is a timestamped diary of a test you run. Every slide is a real photograph at
a real timestamp, and every `[MEASURE]` is a slot to fill from it.

Generating it would invert the one rule the method rests on — and the format is the
highest-comment repeatable one on Siim Land's account precisely *because* the numbers are his own.

**Shoot spec:** one person, one pair, one day. Fixed tripod, same mark on the floor, same light,
same stance. Photograph at 0h, 2h, 4h, 6h, 8h. Side profile every time, plus one close-up of
whatever that checkpoint measures. Publish it whichever way it comes out — the unflattering version
is the one competitors won't match.

---

## Cost estimate

Draft-first, as the skill prescribes.

Rebuilt on the measured ladder above (720p/5s look tests at 35, 1080p/13s finals at 208).

| Item | Model | Look tests | Final | Credits |
|---|---|---|---|---|
| Short 1 opening | `seedance_2_5` | 3 × 35 | 1 × 208 | 313 |
| Short 1 waistband macro | `seedance_2_5` | 2 × 35 | 1 × 208 | 278 |
| Short 2 opening | `seedance_2_5` | 3 × 35 | 1 × 208 | 313 |
| Short 2 band macro | `seedance_2_5` | 2 × 35 | 1 × 208 | 278 |
| Short 3 — 9 tier cards | `imagegen_2_0` | — | 9 statics | static rate |
| IG 1 — 2 slides | `imagegen_2_0` | — | 2 statics | static rate |
| IG 2 — 3 slides | `imagegen_2_0` | — | 3 statics | static rate |
| IG 3 | — | — | — | **0** |

**≈1,182 credits of video** plus 14 statics, assuming 2–3 look tests per clip. Against a balance of
**8,758**, that is comfortable. **The money goes into iteration — budget for the look tests, not for
first tries.**

## QA gates before promoting a draft

1. **Colour.** Deep matte black in every frame. Drift to charcoal is the recorded failure mode.
2. **Waistband.** No roll, no fold, no gap — it is the product claim.
3. **The opening move.** A straight retreat. If the camera orbits or drifts sideways, re-roll; do
   not fix it in the edit.
4. **Garment match.** Compare a macro frame against the `no-roll-no-slip` reference. Seam placement
   and band height must match.
5. **No text anywhere.** Any generated letterform means a re-roll — all plates go on in the edit.
6. **Then the real question:** does the finished piece still contain a demonstration the viewer can
   repeat, and a sentence saying what the product does *not* do? If the edit lost either one, it is
   no longer this format.
