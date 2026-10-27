# Blanking a printed hang tag

Written while de-branding #17 of the Kalodata top 20, which is 20 seconds of a
creator fanning out a stack of leggings with the brand's green hang tags
attached. Per-frame OCR puts the wordmark on screen in 209 of 613 frames and the
tag itself is visible in 526. That looked at first like a video that could not
be de-branded without wrecking it.

It could, because of one property: **the tag is a near-solid card.** Masking the
whole card leaves an obvious rectangle, but removing only the printing and
repairing from the card's own colour leaves a plain green hang tag — which is
what an unbranded garment carries anyway. Nothing about the shot changes.

## Finding the printing

Four rules were tried. The three that failed are the useful part.

**A brightness threshold** ("the white type is much brighter than the green
card") fails on a bright card. Where the card is lit hard it sits at V=187 and
its own printing at ~230, so a threshold tuned on a mid-exposure frame selects
nothing. Measured: 0% of the mask on one frame, with the word plainly legible.

**A saturation threshold** ("the type is white, the card is green") is better —
it survives exposure changes — but still needs a constant chosen per clip, and
on the blown frames the card desaturates too.

**Otsu over the card** fails in the opposite direction. The card has a lighting
gradient, so the two classes Otsu finds are the lit and shaded halves of the
card, not type and card. The mask swells to half the tag.

**A white top-hat works.** The printing is thin bright strokes on a smoothly
varying card: an opening wider than a stroke erases the printing and keeps the
card, so the difference is the printing alone with the gradient removed. Otsu is
then safe *on the top-hat*, because what it is splitting really is two classes.

Three details decide whether it holds:

- **Size the kernel to the stroke, not the card.** Sized to the card it reaches
  70px, opens away the gradient as well, and the mask swells again.
- **Take a fraction of Otsu's level** (0.42 here). Otsu splits stroke cores from
  card; the anti-aliased skirts sit below that split, and leaving them is what
  keeps a word faintly readable. Bare card has near-zero top-hat response once
  the gradient is gone, so a low bar costs only speckle, which a
  component-size filter removes.
- **Erode the card before masking.** Its lit edge is bright and unsaturated too,
  and repairing it eats the card's outline.

## Repairing it

Not with inpainting. Telea propagates inward from the mask boundary, and the
boundary *is* the letter edge, so every stroke is re-drawn in smeared form and
the word stays readable.

A near-uniform card does not need structure propagated into it; it needs its
colour field rebuilt. Seed the masked pixels from the ring of card just outside
and relax with a few large blurs, re-anchoring the real card pixels each pass.
**Scale those kernels to the hole.** A word spans a couple of hundred pixels;
with fixed 35px blurs the surrounding card never reaches the middle and the seed
colour survives there as a flat patch a shade off the card — which reads as a
ghost of the word that was removed.

## Finding the card

The colour test alone returns a ragged strip, because wherever the card is lit
hard its saturation collapses and those pixels drop out. Printing on the bright
side then falls outside the searched region — the failure looks like "ra"
repaired and "Hala" shipped. Two fixes, both needed:

- **Fit a rectangle** to the green that was found and fill it. The card is a
  rectangle; this recovers the blown parts without lowering the colour gate onto
  the creator's (much less saturated) green sweatshirt, which would have erased
  her own lettering.
- **Union the OCR box in.** Where the reader found the word, that area is
  searched whatever the colour test thought. On some frames the colour region
  covered under a fifth of the word.

And pick the card that holds the wordmark: the largest green region in frame is
sometimes the sweatshirt at the bottom of the shot while the tag is at the top.
Repairing that region does nothing and the brand ships.

## What this does not cover

The garment marks. Those are a separate pass — see `TOP20.md`.
