# Leggings UGC multi-look — render brief

Ready to render. Everything that made the article recreation (v6) work is carried over, with the
three-stage structure extended to four outfits.

## Run it

```bash
bash celeste-leggings-ad-formats/batches/leggings-ugc-generate.sh
```

`seedance_2_5` · `omni_reference` · 9:16 · 1080p · **duration 13** · five `--image` references
→ **~156 credits**.

If it returns *"Unsupported validation rules … supported limits"*, that is the flaky validator.
**Resubmit unchanged.** Do not trim the prompt in response to it — that misdiagnosis cost a whole
round last time.

## References

| Token | Sheet | Media id |
|---|---|---|
| `<<<image_1>>>` | PILATES look | `bbf8b9b9-515d-4e84-9d59-7db8d9ebb728` |
| `<<<image_2>>>` | ERRANDS look | `703a1f78-a8fe-436d-ace2-cc352d1f8f3f` |
| `<<<image_3>>>` | WORK look | `eb12f31f-d987-423f-85a2-aba1cc79f3bc` |
| `<<<image_4>>>` | DINNER look | `f50770a3-8375-4f9b-88c6-2988310be215` |
| `<<<image_5>>>` | LEGGING, live PDP hero | `370d9304-4b04-4e0a-ac37-4a59bdaa0d7a` |

## Stage map — 13s, four stages, three hard cuts

| Stage | Window | Location | Why it earns its place |
|---|---|---|---|
| 1 PILATES | 0–4.5s | Reformer studio, oak floor, chrome rails, sheer shades, low warm morning light | Gym/squat-proof is the largest signal in both the ad library (26+20 mentions) and Celeste's reviews (27%) |
| 2 ERRANDS | 4.5–7.2s | Residential brick path, open car tailgate, cold flat daylight | mom / errands / walk / all-day cluster |
| 3 WORK | 7.2–10s | Open-plan office, pale concrete, glass partition, olive tree | work is the third-largest signal (18 / 9.1%) |
| 4 DINNER | 10–13s | Restaurant at night, amber pendants, dark timber bar | *"my go-to for both workouts and going out"* — the crossover claim real ads lean on |

Stage 1 is longest because it carries the three-second pull-back.

## The six things that made v6 work, and where each lives now

1. **Extreme macro opening, then one straight pull-back.** "Opens on the product close" is read as a
   *medium* shot and the camera drifts sideways. The opener now names the detail — the waistband
   V-seam and the top edge of the side pocket — says "filling the frame edge to edge", and states
   the move as "PULLS STRAIGHT BACK in one continuous unbroken move … never drifts sideways, never
   orbits, never pushes back in". In CAMERA and again in ACTION TIMING shot 1.
2. **An explicit outfit-order line.** Without it the model reuses one look for every stage. Sits
   directly under ACTIVE REFERENCES.
3. **Each constraint stated once, in its own block.** Repeating the carry rule in every shot is what
   made attempt 2 drop the outfit changes entirely. Prompt attention is zero-sum.
4. **Colour locked with negatives** — "TRUE BLACK matte knit (never charcoal, never navy, never
   shiny)". Positive colour words alone drift by the third stage.
5. **Product present in every stage**, stated explicitly as RULE 2 — v3 lost the product from the
   gym stage without it. Reinforced by the coat "swinging open to keep the legging fully visible".
6. **A moody, low-key opener.** The target's first stage is dim and warm, not bright and flat.

## Grounding

Settings and the emotional spine come from the leggings ad library (768 lifestyle ads, 126 brands)
cross-checked against Celeste's 2,602 reviews. The anxiety real ads answer, almost verbatim and
repeatedly: *"squat proof"*, *"not see-through at all"*, *"no peeks"*, *"didn't have to worry about
squats and people seeing way too much"*, *"slip-proof fit for any move"*, *"POCKETS (yes)!"*.

That is why the film opens on the waistband and pocket, why stage 1 starts from the bottom of a
squat, why the waistband is pinned flat in PHYSICS and the HOLD block, and why a phone stays seated
in the pocket across all four stages.

## Known, and not worth paying to fix

- **Cuts land within a few tenths of their marks**, not exactly on them. Model variance; a re-roll
  moves them, it does not converge.
- **1080p is the ceiling.** The article's published file is 4K via a separate upscale.
- **Output is HEVC / 32 kHz** regardless of the export line. Transcode if H.264/48k matters.
- **Graphics and music are the editing pass**, never the generation.

## Prompt length

7,801 characters. v6 ran at 6,802; the fourth stage adds a reference, a location, a lighting line,
an acting task and a shot block. Length has not correlated with the validator failures — a
6,566-char prompt passed while a 6,462-char one failed — so treat a rejection as flaky and resubmit.

---

## Render 1 — 2026-10-13, job `02caec5c`

Accepted first submission. 1080x1920, 24 fps, **13.05s**, 156 credits.

**Cuts at 4.21s / 7.12s / 9.88s** against the specified 4.5 / 7.2 / 10.0 — four stages, within a
few tenths. The structural work held.

### Passed

- **Frame one is the extreme macro** of the waistband seam and side-pocket edge at very shallow
  depth of field, and the camera pulls straight back through hips and torso to full length by ~3s.
  No lateral drift. This is the hardest thing to get and it landed first time.
- All four locations rendered as written: reformer studio with chrome rails and raking morning
  light; brick path with hedge and open car tailgate; open-plan office with glass partition and the
  olive tree; night bar with amber pendants and bottles behind.
- The 360 turn is present in stage 1.
- Legging constant and correct throughout — true black, waistband flat, side pocket visible.
- Same face across all four stages.
- Grade shifts per stage as specified: warm and low-key at pilates and dinner, cool and flat at
  errands and work.
- Ends on the legging and blazer hem filling frame.

### Failed — one stage

**Stage 2 (ERRANDS) reused stage 1's outfit.** She walks the brick path in the pilates crop tank
and cream grip socks; the cream sherpa, white tee, white trainers and tan crossbody are all absent.

This is the same failure that hit attempt 2 and attempt 3 of the bag recreation: a stage loses its
look. Note that the mitigation which fixed it there was already in place here — SHOT 2 names the
reference inline (`in the <<<image_2>>> cream sherpa and white tee`) — and it still dropped. So
naming the outfit in the shot line is necessary but not sufficient.

Stages 3 and 4 both changed correctly, so the binding is not broken in general; it failed on the
stage that is shortest and sits immediately after the long opening.

### Fix to try on a re-render

Rather than adding more words about stage 2, which risks the zero-sum attention problem:

1. **Lengthen stage 2.** It is the shortest at 2.7s and follows a 4.5s opener. Rebalance toward
   roughly 4.0 / 3.2 / 3.0 / 2.8 so the model has more frames in which to establish the change.
2. **Give stage 2 an outfit-specific action** — she pulls the sherpa closed against the cold, or
   shifts the crossbody strap. An action that only works in that outfit forces the garment to
   exist, the way the coat "swinging open" held stage 3.
3. Keep everything else untouched; it worked.

One re-render at 156 credits.

---

## Render 2 — job `bc3690b4` — the one to use

Accepted first submission. 1080x1920, 24 fps, 13.05s, 156 credits.
Cuts at **4.25 / 7.25 / 9.83s** against the rebalanced 4.0 / 7.2 / 10.2.

**Stage 2 fixed.** All four looks now render distinctly:

| Stage | Look | Status |
|---|---|---|
| 1 PILATES | cream crop top, black legging, cream socks, reformer studio | correct |
| 2 ERRANDS | **cream sherpa open, white tee, tan crossbody, white trainers** | **fixed** |
| 3 WORK | long charcoal coat open, black knit, glass + olive tree | correct |
| 4 DINNER | black blazer, camisole, heeled boots, amber bar | correct |

### What fixed it

Two structural changes, no extra insistence:

1. **Rebalanced the windows** so stage 2 was no longer the shortest sitting after the longest
   (4.5/2.7/2.8/3.0 became 4.0/3.2/3.0/2.8).
2. **Gave stage 2 an action only possible in that garment** — she pulls the open sherpa closed
   against the cold and settles the crossbody strap. A garment that must be *used* has to exist.
   This is the same mechanism that held stage 3 all along via the coat "swinging open".

The lesson generalises: when a stage drops its look, do not add more words about the look. Give the
stage more frames and an action the garment is required for.

### Bonus the model found

Frame one opens on the side pocket **with the phone already seated in it** — the prompt asked for
the waistband seam and pocket edge, and the model chose to include the phone. That is the single
most-mentioned feature in both the ad library and Celeste's own reviews, so the film now opens on
its strongest proof point.

### Remaining drift, not worth a re-render

Stage 3 wears **white trainers rather than the specified black ankle boots**. Trainers under a long
coat with leggings is a real look and reads fine; fixing it costs 156 credits for a footwear change.

### Still the editing pass, never the generation

Graphics, music, and 4K. Output is HEVC/32kHz; transcode if H.264/48k is needed.
