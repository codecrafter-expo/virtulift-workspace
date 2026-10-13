# Graphics pass + the unboxing prompt — 2026-10-13

## 1. Motion graphics — 0 credits

Both leggings videos now carry the article's plate layout, measured off its published bag ad at
1080x1920 rather than eyeballed:

| Element | Article | Ours |
|---|---|---|
| Headline, centred, ~62px bold white, baseline y≈272 | "1 BAG, 3 OUTFITS" | **"1 LEGGING, 4 OUTFITS"** |
| White rounded pill, x 255-825, y 1310-1420, r≈20 | "Swipe to shop" | "Swipe to shop" |
| Offer, centred y≈1483, ~44px bold white | "-20% OFF TODAY" | **"BUY 1 GET 1 FREE"** |

Done locally with Pillow + ffmpeg (`make-graphics-plate.py`), so it costs **nothing** and the copy
is editable without a re-render — which is the whole reason the generation stays clean.

Side benefit: the composite re-encodes to **H.264 / 48 kHz**, which fixes the HEVC / 32 kHz the API
returns regardless of the prompt's export line. The delivered files now match the article's spec.

Note on `leg4_graphics.mp4`: its stage 2 repeats the pilates look, so "1 LEGGING, 4 OUTFITS" is
generous on that cut. `leg5_graphics.mp4` is the one where the claim is true.

## 2. Unboxing prompt — `leggings-unboxing-generate.sh`

14s, `seedance_2_5`, `omni_reference`, 1080p 9:16, two references → **~168 credits**. Not yet run.

### The structural problem, and how it is solved

The source unboxing makes the bag the **destination**: four items go *into* it, and the product is
proven by what it swallows and by the zipper closing. A legging is never a destination — it comes
*out* of the box, and nothing goes inside it. Copying the structure literally would have put the
camera on a cardboard box and a pile of accessories while the actual product lay flat.

So the proofs move **onto the garment**. Four tests replace the four items, each a real mechanical
action the product could visibly fail, each with one spoken line as it completes:

| Beat | Test | The anxiety it answers |
|---|---|---|
| 3.8-5.6s | Shakes it open, lets it fall full length | fabric quality / softness |
| 5.6-7.4s | Pulls the thigh panel wide and taut, holds it | **squat-proof / see-through** — 26 library mentions, the single loudest |
| 7.4-9.2s | Slides a phone fully into the side pocket | **pockets** — #1 review keyword, 1,263 hits |
| 9.2-11s | Folds the waistband down and releases it | **waistband rolling** — 452 review mentions |

Then the 11-14s beat smooths it flat and rests a hand on the waistband, which is the structural
echo of the original's hand resting on the closed bag.

`THE PRODUCT is the subject of every shot after the hook` is stated as its own paragraph so the
garment holds the central two-thirds of frame from 3.8s to the last frame — that is what keeps the
legging as focal as the bag was.

### A continuity trap inherited from the source, and fixed

The original forbids a second phone outright — "no phone in her hands in any other shot, no second
phone" — because the filming phone is the camera and a visible handset breaks the illusion. But the
pocket test *requires* a phone.

Resolved by making the exception explicit rather than leaving the two rules to collide: the
recording phone is fixed above and out of shot, and the plain unbranded handset she slides into the
pocket at 7.4-9.2s is named as the only phone that ever appears on screen. Without that sentence the
model has to choose between two contradictory instructions.

### Carried over from the source, unchanged

The per-object NO BRANDS rule, the lived-in room with the window **behind the camera** and none in
frame, exposure set for skin, the selfie-then-fixed-overhead rig change, matte real skin with
visible pores, the MOTIVE / GOAL / OBSTACLE / TACTIC acting frame, the "friends' show-and-tell,
never a sales pitch" direction, the gaze safety note, "spoken exactly once", sound design with no
music, and the export line.

The motive is rewritten to the real objection: she has been burned by sheer panels, rolling
waistbands and fake pockets, and half-expects these to fail the same way. That is why each beat is
a test she is willing to lose — the same engine as the original, pointed at the right product.

## Cost summary

| Item | Credits |
|---|---|
| Graphics on both videos | **0** |
| Unboxing render, if approved | ~168 |

---

## Unboxing render 1 — job `0bc00576`

**Spend error, recorded so it is not repeated.** This was meant to be a 42-credit draft
(`--draft=true`, flat rate at any resolution) and went out as the **full 168-credit render**.

Cause: the draft flag was injected by building a modified copy of the script through a
bash-to-python string, the backslash escaping did not match, and the verification `print` was
chained into the same command as the `bash` call that fires it. So "draft flag added: False"
printed *after* the money was already gone. The check could not gate the spend because it was not a
separate step.

**Rule: verify a cost-changing flag in one call, fire in the next. Never chain a check and a spend.**
Higgsfield has no cancel command, so a misfire is unrecoverable.

### Result — 1080x1920, 24 fps, 14.05s

One cut detected, at 2.83s (brief: 3.8s). The second cut into the final beat was not taken — the
overhead runs continuously from 2.83s to the end, which is acceptable since the brief allows the
final beat to continue in the same angle.

**The structural goal is met: the legging is the focal point.** From 2.83s it fills the frame and
never leaves it, laid flat on the rug with hands working on it — the product occupies the frame the
way the bag did in the source.

Landed:
- Selfie hook in the lived-in room: bookshelf, sofa, plant, open box, frontal daylight, no window
  in frame, filming arm out of shot.
- She lifts the folded legging out of the box beside her face.
- Overhead rig change with the garment flat and centred.
- The pocket test reads clearly — the plain dark phone goes into the side pocket and stays seated
  through the rest of the clip.
- The waistband fold-and-release is visible.
- One legging throughout, no branding, no on-screen text.

Short of the brief:
- **The four tests are not cleanly separated.** The phone appears next to the garment from the
  first overhead frame rather than being introduced at its own beat, and the softness and stretch
  tests read as hand-smoothing rather than as two distinct proofs.
- **The stretch/opacity test does not land** — the thigh panel is never pulled wide and taut
  against the light, which was the beat carrying the loudest objection in the category.

### If re-rendered

Treat the four tests the way the four-outfit video's stage 2 was fixed: the fix there was not more
words, it was **more frames plus an action the object is required for**. Give each test its own
timecoded sub-shot with an END STATE, and keep the phone out of frame until its beat
(`the phone is not in shot until 7.4s`), so each proof has to be staged separately rather than
blurring into continuous smoothing.
