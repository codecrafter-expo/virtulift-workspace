# Celeste L'Amour rebrand — video 17

Rebrands the hardest video in the Kalodata top 20 (`7602366880669617438`, 613
frames, 20.4s) from Halara to Celeste L'Amour: the hang tag now carries the name
and the monogram, and the brand marks printed on the garments are removed.

Built on the method in [BiggFig/ad-rebrand](https://github.com/BiggFig/ad-rebrand)
— specifically its tag pattern (segment the tag, fit an oriented quad, warp new
artwork onto it) and the pre-filter-before-warp trick from its `text_lib`.

## Why rebranding beat erasing on this video

The previous pass tried to *remove* the brand from #17 and concluded it was not
economically de-brandable: the wordmark is on hand-held packaging in 34% of
frames, and blanking that much moving type leaves a video that reads as damaged.

Replacing it is a different problem and a much easier one. **The blanking
underneath does not have to be perfect, because the new artwork lands on top of
it** — only the margin around the type has to survive inspection. Erasing had to
stand on its own and left a readable ghost.

## The hang tag

A near-solid green card carrying the wordmark and the figure glyph in white. The
replacement is the name on two lines plus the monogram, drawn once in *block
coordinates* — units of the wordmark's own box — so the per-frame geometry
carries it and the placement is never re-derived.

The name is set on two lines because "Celeste L'Amour" is fifteen characters
against "Halara"'s six; on one line at the same width it reads as a caption
rather than a brand. It is mirrored, because the source is: this is a
front-camera video and the creator's sweatshirt reads "It's giving chaos"
backwards too, so type reading forwards would be the only unmirrored thing in
the frame.

### Finding the tag: four approaches that failed first

Each produced a confident wrong answer, which is the failure mode this footage
keeps generating.

| Approach | How it failed |
|---|---|
| Colour-segment the card | Half the card blows out under the ring light to the same pale value as the leggings behind it. The mask stops at the highlight, and both the blanking and the new printing cover half the card. |
| Grow the mask into pale regions | Merged the card with the creator's sage sweatshirt and printed the new name on her chest. |
| ECC-track the card (`track_lib`) | Locked onto the dark legging strip beside the tag and reported **cc 0.94–0.96** while being completely wrong. |
| Template-match the wordmark | Scores **0.68–0.85 on every frame in the video** — the template is mostly flat green, so it correlates with any smooth region. |

What works is the OCR pass: RapidOCR read "Halara" on 209 frames at 0.97–0.99
confidence with tight boxes. That is semantic rather than correlative — it
reports "these glyphs spell the brand", not "something here resembles the
template" — which is why it does not produce the confident-but-wrong answers the
other four did.

`placements.py` takes the OCR box as a region of interest and measures the
**oriented rect of the white ink inside it**: centre, size and rotation per
frame, no template and no tracking. The angle comes from PCA on the ink pixels,
not `minAreaRect`, which on a roughly square blob returns whichever side it
likes and flips between 0 and 90 between frames. The height is not measured at
all — it is a fixed property of the printed tag (h/w = 0.40) — because measuring
it picked up the glyph below the word and inflated it by half as much again.

Gaps of up to 14 frames, where motion blur defeated the reader, are interpolated;
the tag moves continuously, so a short gap is safe and a long one is the tag
leaving the shot. Frames where OCR read the brand but the ink measurement failed
fall back to the OCR box itself — those five frames were exactly the ones that
survived into the first render.

### Repairing the card

Two repairs were tried and discarded:

- **Telea inpainting** leaves the word readable. It propagates inward from the
  mask boundary, and the boundary *is* the letter edge, so every stroke is
  re-drawn in smeared form.
- **Seed with the border median, relax with a few large blurs** left a visibly
  lighter rectangle: big kernels flatten the card's lighting gradient, so the
  patch no longer matched the card it sat in.

What works is a **harmonic extension**: repeated small-kernel averaging with the
known pixels re-anchored every pass. That converges to the solution of Laplace's
equation on the masked region, which reproduces a linear gradient exactly and
leaves no edge. The new ink is then shaded by the card's own local brightness so
it sits in the same light rather than reading as a flat white sticker.

### Two bugs worth not repeating

- **`cv2.warpPerspective` does not implement `INTER_AREA`** — it silently falls
  back. Shrinking a 560px artwork canvas onto a ~120px block therefore
  point-sampled it and tore the monogram's thin strokes into a dotted outline.
  Pre-blur by the downscale factor before warping (what `text_lib` does before
  its remap).
- **Thickening alpha in frame space speckles fine artwork.** The monogram's
  strokes are a few pixels wide after the warp, so a 3×3 dilate breaks them up.
  Add weight in canvas space, where there is resolution to spare.

And one in the logo extraction: alpha was normalised by the image's maximum
darkness rather than by the ink's own distance from white, which left solid
taupe at about half opacity — 72% of the mark's pixels were semi-transparent,
and it rendered as a dotted outline.

## The garment marks

Each of the five or six pairs of leggings in the stack carries its own printed
mark, so there are two to four per frame. These are removed rather than
replaced: at 20–60px they are far too small to carry legible artwork, and a
Celeste garment would not carry another brand's mark.

`garment_marks.py` detects them directly rather than reusing the roundel-shaped
template from the de-branding pass, which at thr 0.34 returned 2,032 spots and
still missed marks that are plainly visible. It decides by **context**: a mark
sits on legging fabric — desaturated, mid-to-dark, smooth — and the look-alikes
each fail that in a specific way (teeth and nails have a predominantly skin
surround, the reply sticker sits on a flat white panel, hair is textured, the
tag is green).

Two details that mattered:

- The surround is measured on a **close annulus**, not the whole neighbourhood.
  She is holding the garments, so a hand is adjacent to most marks, and testing
  the wider area rejected real ones for being *near* a hand rather than *on* one.
- The local baseline is taken at **two window sizes and the results unioned**. At
  51×51 a 35px disc badge dominates its own neighbourhood and fails its own
  threshold; at 141×141 the small glyphs merge into blobs that fail the size
  test. The clip carries the mark in both sizes.

Thresholds lean hard towards recall, because the errors are not equal: a false
positive lands on plain smooth fabric where the repair is invisible, while a
miss leaves a competitor's mark in a paid ad. The tests that matter are the ones
keeping the repair off skin, hair and the reply sticker.

## What is not done

- **The garment marks are reduced, not cleared.** 4,184 erased across 611
  frames, but some survive — the disc badge at f60 is a known miss. Clearing
  every mark on every frame of a six-garment stack at varying angles is
  materially harder than the tag and needs its own pass.
- **The spoken mention is cut, not re-voiced.** Frames 14–27 are removed, as in
  the de-branding pass. Having the creator *say* "Celeste L'Amour" needs a voice
  clone, which the ad-rebrand workflow gates on the speaker's consent or rights
  to the voice — not assumed here.
- **The tag's reverse reads "Athleisure / Made Better"** for about 8 frames
  (source f248–256). That is Halara's tagline, not its name. Flagged rather than
  silently edited, per the skill's guidance on surfacing rather than fixing.
- **Rights on the source footage are unresolved** and this does not change that.
  Rebranding a third-party creator's video for paid use is the same question as
  de-branding it.

## Running it

```bash
PY=C:/Users/keita/.venvs/video-edit/Scripts/python.exe
# 1. per-frame OCR of the wordmark (both orientations; the tag reads mirrored)
"$PY" -I scripts/ocr17.py <vid> analysis/ocr17.json 1
# 2. measure the printing's position on the card, in card coordinates
"$PY" -I scripts/measure.py source.mp4 analysis/ocr17.json analysis/canon.json
# 3. per-frame placement from the ink's oriented rect
"$PY" -I scripts/placements.py source.mp4 analysis/ocr17.json analysis/place.json
# 4. garment marks
"$PY" -I scripts/garment_marks.py source.mp4 analysis/gm.json analysis/place.json
# 5. render: one decode, one encode, CRF 15
"$PY" -I scripts/render_rebrand.py source.mp4 analysis/place.json analysis/gm.json \
      brand/monogram.png out.mp4 '[[14,27]]'
```

`renders/` is gitignored — the mp4s stay local.
