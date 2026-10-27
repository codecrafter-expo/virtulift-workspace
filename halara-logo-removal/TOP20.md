# Kalodata top 20 — de-branding the highest-revenue UltraSculpt videos

Scope: the 600 highest-revenue TikTok videos across four UltraSculpt products
(25 Oct 2025 – 24 Oct 2026) are catalogued in
`kalodata/halara_top600_by_revenue.xlsx`; the top 20 by revenue were de-branded
as a pilot to measure the real per-video cost before deciding on the rest.

Ranking is global across all four products, not per product.

## Two defects found after the first delivery

Both were found by re-checking delivered work, not by the pipeline. Both have
the same shape: **a measurement that reports presence was read as if it
reported completeness.**

### 1. Eleven videos kept a spoken brand mention

`transcribe20.py` searched the transcript for the literal string `halara`.
WhisperX hears the brand as **"Hilara"** far more often than "Halara" — 11 of
the 16 spoken mentions in this set — plus "Hilar" and "Hilara's". Every one of
those passed the filter as clean.

The same script also discarded the `words` array that `whisperx.align` had just
computed, leaving only segment text. Segments here run 3–15s, so even once a
mention was found there was no way to remove it without destroying the sentence
around it.

And two videos returned **zero segments**, which the run reported as "no brand
mentions" rather than as a failure. Both have loud trending music over the
voice; Pyannote's VAD rejected them outright. Re-running without the VAD gate
showed both are song lyrics with no voiceover at all — genuinely clean, but the
pipeline had no way to tell the difference between "no speech" and "speech not
detected".

Corrected in `align_only.py` (phonetic matcher on the consonant skeleton
`h?·l·r`, word timings kept, zero-segment treated as failure) and `novad.py`.
Result: **12 of 20 videos carry a spoken mention, 16 mentions in total.** The
original pass found 2.

### 2. The logo detector reported one mark per frame

The roundel detector returns its single best match per frame. Its summary line
read `427 detections in 427 frames`, which looks like full coverage and is not:
the subject wears leggings, both legs are in shot, and **215 of those frames
carry a second logo on the other leg.** It was never detected, so it was never
painted, and nothing in the detector's output hinted at a gap.

`mark2.py` replaces it. It enumerates every structured white blob in a frame —
no ranking, no single winner — then scores each against the canonical glyph in
both polarities. Extent finds them, appearance keeps them; neither signal is
sufficient alone, which is the same lesson `track9.py` already encodes.

## Treatment

| Kind of mention | Treatment |
|---|---|
| Spoken brand name | cut from the picture as well as the track |
| Wordmark on packaging / hang tag | `untext` — repaint only the glyphs, keep the tag |
| Wordmark in a caption or sticker | flat fill sampled from the caption background |
| Wordmark over live video | downscale-and-blur, nothing behind it is recoverable |
| Logo on the garment | Telea inpaint + matched film grain |

Mentions were first **muted** rather than cut. That was wrong: a hole in the
audio with the mouth still moving reads as damage. They are now cut, and each
cut boundary is nudged to the quietest 5ms within ±55ms so the splice lands in
the gap between words instead of mid-vowel.

Two cuts were widened past the brand word to the end of the clause, because
cutting the word alone left a dangling sentence:

- #04 `"I know, these are from Hilar."` → the whole line goes; the exchange runs
  `"I know, but they're not."` → `"They really feel and look just like my
  expensive ones."`
- #09 `"...that amazing tummy control Hilara's known for."` → cut back to
  `"These have that amazing tummy control."`

Re-rendering is done from the **source**, not from the delivered file, so each
output stays one generation from the original rather than two.

## Measured cost — 20 videos, 19.2 min of footage

| Stage | Wall clock |
|---|---|
| OCR sweep, every 10th frame, both orientations | 163.8 min |
| Logo tracking | 110.6 min |
| Re-tracking after QC | 33.7 min |
| Transcription (first pass, large-v3) | ~64 min |
| Word alignment (corrected pass, re-using segments) | 2.8 min |
| Rendering | 7.0 min |
| Residual re-scan of the delivered renders | 24.9 min |

The binding constraint is **not** compute. Only 7 of the 20 videos carry a
Halara logo at all; on the other 13 the brand is identifiable only from the
TikTok Shop link, not from the footage. What each video needs is a judgment
call about whether there is anything to remove, and that judgment is what a
600-video run would have to buy 600 times.

## Verification of the delivered set

Every delivered render was re-scanned with `mark2.py` and each video's contact
sheet read independently, then every claimed survivor was checked at 10-18x
against the source. **Five of the twenty still carried a Halara mark.** All five
had been classified "nothing to remove" on the first pass, and three of them had
therefore been delivered as byte-identical copies of their sources — so the
first pass's own report of them was not evidence of anything.

| | what survived | now |
|---|---|---|
| #02 | roundel on the leggings, f0–22 and f205–240 | painted, verified at 10x |
| #07 | badge on the waistband of the black leggings, f1530–1592 | painted, verified |
| #09 | roundel on the thigh, f24–85 | painted, verified |
| #14 | glyph printed on the grey leggings, f212–235 | painted, verified |
| #17 | wordmark on hand-held packaging across 36% of frames | **not fixed — see below** |

The other fifteen are clean: the detector fires freely on acrylic nails, teeth,
eyes, hair, porch lights, ceiling lights, white hoodies, a snowman ornament, a
teal cushion edge and a "It's lower now!" reply sticker, and every one of those
was ruled out by eye.

### Why the first pass missed them

The roundel detector returned its single best match per frame and reported
`427 detections in 427 frames`. That reads as full coverage. It is not: the
subject wears leggings, both legs are in shot, and 215 of those frames carried a
second logo that was never detected and never painted. **Presence was measured
and completeness was reported.**

Three further gaps, each of which hid a mark from a different detector:

- On #02 the roundel is 13px on tan fabric and cleared the threshold in 3 frames
  of the ~70 it is visible for. Seeding a template tracker from one confirmed
  sighting gets the rest, but match quality cannot gate it — once the mark
  leaves the shot the tracker locks onto static background and reports 1.00.
- On #09 the real roundel and a teal cushion edge score within 0.01 of each
  other, and the cushion is longer-lived, so no automatic length-or-score rule
  separates them. Linking spots into tracklets (`link.py`) reduces 682 spots to
  57 tracks, which is a number a person can look at once and judge.
- On #14 the glyph is printed straight onto grey fabric and only 42 pixels clear
  a bright-and-unsaturated gate. No relaxation finds it without also finding
  every ceiling light in the Target it was shot in. Template matching on shape
  does find it, at p99 of the score distribution.

### #17 is done after all

The first read of #17 was that it could not be de-branded economically: the
wordmark is legible on hand-held packaging in 209 of 613 frames, all mirrored,
and the garments carry the mark through most of the rest. Masking that much
moving type would leave a video that reads as damaged.

That was wrong, and it was wrong because of how the surface was described rather
than how it behaves. The packaging is a **near-solid green card**. Masking the
card leaves a rectangle, but removing only the printing and repairing from the
card's own colour leaves a plain green hang tag, which is what an unbranded
garment carries anyway. `TAGS.md` records how to find and repair the printing,
and the three rules that failed first.

The garments took four passes, and each pass found a population the previous
detector could not see:

| pass | detector | what it found |
|---|---|---|
| 1 | glyph template | the mark on dark fabric |
| 2 | same, lower threshold | the mark on mid-tone fabric |
| 3 | shape-only disc detector | the white disc badge - **never reported at any threshold by 1 or 2** |
| 4 | disc detector run on the RENDER, fed back | marks sitting beside a stronger one, which the source scan merged away |

Pass 3 is the one that matters. The badge does not score high enough against the
glyph template to survive that gate, so the first two detectors never emitted it
- and a residual scan built on those same detectors reported the render clean.
Finding it needed a detector with no opinion about what is printed inside the
disc. The owner spotted one of these in a QC sheet before the scan did.

Pass 4 converged by feeding the render's own scan back into the paint list:
81 surviving spots, then 26, 14, 7, 6 - the last six all look-alikes (the tag's
edge, a fabric fold, skin, hair). Detecting on the render is strictly better
than detecting on the source for this, because whatever is still visible there
is by definition what was missed.

## A defect that affected all twenty videos

`paint_badge` began:

```python
if y0 < 0 or x0 < 0 or y1 > h or x1 > w:
    return
```

Any mark whose disc crossed a frame edge was **silently skipped**, while the run
still reported its full spot count. A logo half out of frame is still a logo on
screen. It now clips the window to the frame and builds the mask and feather for
whatever part of the disc is visible.

A second one in the same area: the "is this the same mark?" test used
`0.7 x max(radius)`, which swallowed a genuine second badge 17px from an
existing paint and shipped it. It now judges against `0.5 x min(radius)` - a
redundant paint on smooth fabric costs nothing, a suppressed one costs the job.

## Re-verification of the other nineteen

Because pass 3 showed the glyph-template detector is blind to the disc badge,
every delivered render was re-scanned with the shape-only detector and each
candidate read by eye. All nineteen are clean: the candidates are white socks on
a wooden floor, hair, sunlight on pavement, a building window, shoes, a
doorknob, a countertop, faces and a care label whose printing is illegible at 8x
in both orientations.
