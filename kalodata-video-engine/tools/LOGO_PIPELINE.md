# Garment-mark and swing-tag removal

`logo_clean.py` detects and erases the Halara marks in one pass, frame by frame.
It replaces `logo_scan.py` + `logo_erase.py`, which are kept only for reference.

    python logo_clean.py --video IN.mp4 --templates templates \
                         --det detections/<id>.json --out OUT.mp4 --report R.json

`verify_frames.py` checks a result frame by frame, on the render, and dumps a contact
sheet of everything it still finds. `run_debrand.py` runs a batch in parallel.

## Three surfaces

| surface | what it is | how it is removed |
|---|---|---|
| badge | white disc with the glyph inside, ~18-26px | detected, tracked, filled with cloth |
| bare glyph | the wordless mark printed straight onto the fabric | same |
| swing tag | green card carrying the wordmark and glyph | the CARD STAYS; its printing is replaced with the card's own green |

The tag is deliberately not removed as an object. Reconstructing a body and a
background behind a swinging card is where the previous attempt left visible patches,
and an unbranded hang tag is an ordinary thing to see on a garment.

## Why the first version left marks on screen

Re-scanning its output found 43 of the 64 tracks it had been **given** still present.
That was not a recall problem. Three defects, each verified on frame 45 of
`7587443723265395998`:

1. **The mask was placed at the template match, not at the mark.** `match_frame`
   searched a +-38px window and reported where the template matched inside it. The
   badge at (600,456) got a 15px mask at (602,445): it clipped the corner and the
   badge survived intact.
2. **Tracks were chimeras.** Association took the FIRST open track within 34px rather
   than the nearest, and let several detections from one sample join one track. On a
   rack with badges ~40px apart one track collected 50 points across 25 samples,
   hopping between garments. Interpolating between its points dragged a mask ACROSS
   the cloth between two badges. The "smudging" was never an inpainting artifact.
3. **Masks existed only at 6fps samples** and were interpolated in between.

Three more surfaced while rebuilding, each found by measurement rather than by eye:

4. **The blob finder could not see a whole badge.** One 15px top-hat at the frame's
   99.3rd percentile: on a busy frame the threshold reached 142, so a badge responded
   only at its rim and broke into specks of area 2-14 that the area gate dropped. On a
   shot holding a big white garment the percentile rose to 143-191 while the mark
   itself responded at 127-139, so the mark was invisible. Fixed by enumerating
   several kernels and several absolute levels and keeping every candidate that passes
   the gates. A mark is not stable at any one level: measured on this clip, level 45
   merges marks into oversized regions, 90 finds 5 of 5 on one frame, 105 finds none
   on another.
5. **De-duplication ran before the gates.** A 27x14 candidate that later failed the
   whiteness gate had already suppressed the 13x11 candidate 5px away that passed
   every gate, so the glyph on the grey legging survived the whole pass.
6. **Marks were emitted before detection ran**, so a stale tracker painted its old
   position while the mark just detected stayed on screen for that frame.

## False positives are NOT harmless

The first build was deliberately recall-biased on the reasoning that a false positive
lands on smooth fabric and gets patched with fabric. That was wrong for this footage:
they landed on pegboard, hanger hooks, a white backdrop and the eyes of a caption
emoji, where a patch is plainly visible. Gates added, all measured, never guessed:

- **ring contrast** >= 45. A mark is much brighter than the material AROUND it.
  Measured: real marks 144/147/155/162/165/179/202/225; wall and pegboard 21/41.
  Brightness alone cannot separate these, which is how a tracker came to slide along a
  white wall painting discs on it.
- **re-classification every frame** >= 0.50. `tr.score` is the tracker's match against
  its own patch and sits near 1.0 by construction; a hanger hook tracks itself
  perfectly too.
- **tag rectangularity** >= 0.80 of its minimum-area rectangle. The card scores 0.91,
  the green houseplant behind the rack scores 0.61-0.64.

## The fill

Not inpainting. `cv2.inpaint` pulls surrounding pixels inward and across a colour
boundary pulls from both sides, which smears. A surface fitted to a ring of cloth is
no better: whichever material owns more of the ring wins the whole patch, and a badge
on maroon came back as a black disc. Each hole pixel is filled from the nearest real
pixel left, right, above and below, weighted by distance, so an edge running under a
mark is carried across it.

Grain is added back, measured from the genuinely high-frequency part of the
surrounding material. The first attempt estimated it from the fit residual, which is
mostly fold curvature, and sprinkled speckled discs onto smooth cloth.

## Cost

About 0.4-0.5 s per frame at 720x1280, roughly 15x real time. Detection runs on every
frame; `--detect-fps` falls back to a sample grid and leans on the tracker between
samples, which is cheaper but only as good as the tracking.

## Defect 7 — the candidate budget was spent on the largest regions

`find_blobs` collapsed duplicates by sorting candidates largest-area-first and
keeping the first 400. On a frame holding a big white garment, hundreds of large
bright regions filled that budget before a 9x14 garment mark was ever reached.

Measured: the mark at (505,460) passed **every** gate when tested on its own at
frame 54 — cls 0.72, ring 165, v90 255, sat 18 — yet `find_blobs` returned nothing
within 30px of it. That is what made the erasure flicker: clean on frame 45, logo
back on 47, 54, 55 and 66.

Fixed by de-duplicating on position alone, through a dict, with no ordering and no
cap, keeping the tightest reading of a repeated region. A cheap brightness test now
runs before the costly ring statistics, so the pass got *faster*: 0.52 -> 0.35 s/frame.

## Defect 8 — whiteness was measured on the cloth, not on the mark

The gate sampled a square window sized to the component and took its 90th
percentile. For a mark on dark cloth that square is mostly cloth, so the percentile
read the legging rather than the glyph.

Measured at frame 97, every kernel and every level: v90 206-214 against a 230 bar.
The glyph at (583,452) was rejected on all nine readings and survived the pass.

Fixed by thresholding inside the component's own box and measuring v90 and
saturation on those pixels only.

## Recall after 7 and 8

Every known mark in the probe clip, by sequential decode index:

    f45 4/4   f47 1/1   f54 1/1   f55 1/1   f66 1/1   f95 1/1   f97 1/1

at 0.35 s/frame. Frames 132, 171 and 344 carry no bare glyph and report none.

## The swing tag

The card stays; its printing goes. Three things had to be right:

- **Outline.** The green component has holes where the lettering is, so a convex
  hull intersected with a dilated copy of the component re-opened them — a 27px
  letter is far wider than a 5px dilation can close, and the centres of the large
  letters fell outside the searched region. The card is a rectangle, so
  `minAreaRect` + `fillConvexPoly` + an 8px distance-transform margin is both
  hole-free and tight enough not to overshoot a tilted card's corners.
- **Size cap.** Printing is small relative to the card. Components over 0.10 of the
  card's area are its own edge or a neighbouring object caught by the colour test;
  blanking those tore the corner off the card.
- **Fill.** Not the directional fill, which is for cloth: the wordmark is ~90px wide
  and interpolating across that span left a bright streak. The card is a flat printed
  surface, so the surrounding colour is diffused inward (8 passes of a sigma-4 blur,
  re-stamping the hole each time). A single blur around a hole stuffed with the
  card's global median left the tag blotchy, in rectangles, because the card is lit
  unevenly.

## Defect 9 — the mask could not grow to the mark

`refine_mark` refused any refinement wider than 1.75x the detector's blob or 26px.
That ceiling was added to stop a mark beside something bright — pegboard, a cream
garment — from merging with it and ballooning into a 40px patch.

It is wrong for a close-up. The bare glyph at frame 343 is about 45px across and is
seeded by a 10px fragment of one stroke, so every refinement was refused and the
glyph stayed on screen with a bite taken out of it. Frames 328, 333–336 and 343–347
all showed it; the white badge beside it, which is small, was removed cleanly.

Fixed by growing the window until the bright region is fully inside it, and judging a
leak by how much of the window the region fills (>35% = cloth or background) rather
than by absolute size. A mark is a bright shape enclosed by darker cloth; a leak runs
off the edge of any window you give it. The stroke-joining close now scales with the
mark instead of being a fixed 3x3.

## How to read the verifier

`sites still bright` counts original mark sites whose repair still reads brighter than
the cloth around it. Two kinds of entry are not survivors:

- **y < 10.** The ring sample is clipped at the frame edge, so the statistic is
  meaningless there.
- **The hang tag.** Its print sites sit on a card that is genuinely brighter than the
  leggings behind it.

Sort `worst_residuals` and look at the sites below the top edge first — those are
where a real mark survives. Always open the crops. A number is a pointer, not proof.

## Defect 10 — a bigger mask was allowed on the same thin evidence

Lifting the size ceiling (defect 9) recovered the big glyph but let false positives
grow too. Frames 343-345 came back with a grey smear painted across the white
backdrop beside a hanger hook.

Measured in one run: the real marks scored cls 0.83-0.93 at radius 15-16; the smears
scored 0.57-0.60 at radius 38-39. No flat bar separates those, but the PAIRING does
— a big mask on weak evidence is what a false positive looks like, and a big mask is
also what makes one visible.

So the bar now rises with the radius: `need_cls` goes from 0.58 at r<=14 to 0.80 at
r>=28, `need_ring` from 45 to 115. A refinement that cannot meet its own bar falls
back to the tight mask rather than abandoning the mark.

## Defect 11 — the refinement merged the mark into the tag

The glyph at frame 329 sits beside the green swing tag. The growing bright region
joined the card, the merged blob filled the window, the leak guard fired, and the
mark fell back to a 6px mask — while scoring 0.74, a confident detection. The glyph
stayed on screen.

Fixed by restricting the refinement to low-saturation pixels. A garment mark is
white; the card is saturated green.

## Defect 12 — the leak guard judged the window before widening it

The fill-fraction test ran before the widen step. A small seed inside a big mark
fills a window cut to the seed's size, so the test saw a leak on the opening
iteration and never widened.

Measured at frame 329: seed 7x4, first window 21x21, the glyph's bright pixels 168 of
441 = 38% against a 35% bar. Rejected immediately, mask fell back to 6px, glyph
survived — while the detector scored it 0.74 with ring contrast 194.

Fixed by widening first and judging only once the region is enclosed. A region that
touches the window edge says the window is too small, not that the mark is a leak.

## Mask sizes after 9-12, by seed

    f45  13x13 -> r9.8    f45  16x17 -> r11.4    f95  13x11 -> r9.5
    f329  7x4  -> r14.0   f329  7x6  -> r14.5    f343  8x6  -> r16.1

A 7x4 fragment now recovers a 14px mark; before defect 9 it was capped at 6.5px.

## Defect 13 — the tag's size cap was a coin flip

Print components were kept only if under 0.10 of the card's area. The wordmark sits
right on that line, so the same tag in the same shot came out differently frame to
frame:

    frame 329   wordmark 1492 px   cap 1436   DROPPED -> "Halara" legible
    frame 344   wordmark 1756 px   cap 1786   kept    -> card blank

Worse, the cap kept the components it should have dropped. Measured on both frames,
luminance against the card's own median:

    wordmark  +9    glyph  +10 to +11    lower print  +19
    card edge -18   shadow -12 to -14    string hole  -54

Printing is LIGHTER than the card; its edge, shadow and the hole for the string are
darker. Blanking the dark ones is what tore the corner off the card in an earlier
version. Size cannot separate them and brightness separates them cleanly, so the test
is now `median luminance >= card + 4`, with a 0.5-of-card ceiling as a sanity guard.

After this the mask grew from 1443 to 2198 px at frame 329 and the card reads blank
on both frames, with its edges intact.

## The garment glyph: why removal is seeded by eye, not by a score

The mark printed on the leggings is a four-pointed figure above wave lines -- the same
device the green swing tag carries above the word Halara. It is about 20-30 px wide and
sits on the hip or seat.

**No detector here can decide where it is.** Three were built and all three failed to
separate it from ordinary bright specks:

| detector | keyed on | why it failed |
|---|---|---|
| `sparkle_scan.py` | template NCC + dark smooth surround | lowest positive 0.845 < highest negative 0.906 |
| `glyph_track.py` score | motion-stable bright blob | lowest positive 0.546 < highest negative 0.691 |
| `fabric_frac` prior | large evenly-coloured surround | a wall, a wood floor and a locker door are uniform too |

The ranking is not merely weak, it inverts: across 30 videos the **lowest**-scoring one
(0.375) carried a plainly legible logo, while the **highest** (0.806) was a padlock.

So `glyph_track.py` is used only to PROPOSE candidates, which it does well -- it surfaced
the mark as the top-ranked candidate in every video that had one. A human accepts the
spans. `glyph_remove.py --survey` prints one crop per confirmed run for exactly this, and
`--runs 0,1` erases only the accepted ones. Judging per video rather than per span is not
enough: one video held a true span on the leggings AND a false one on a trainer.

### Four defects the remover had, in the order they surfaced
1. **Feather ate the centre.** Blurring the mask disc leaves its middle below 1.0, so
   original pixels bleed back and the logo survives as a readable ghost. Grow the disc by
   the feather width BEFORE blurring.
2. **Tracking by brightness** followed a knuckle and a trainer once the mark left frame.
   A template gate fixed it.
3. **That gate then skipped motion-blurred frames**, leaving the logo fully legible on
   exactly the frames where the fabric folds. Confirm anchors, then INTERPOLATE between
   them -- a mark seen at f10 and f26 was on the garment at f18.
4. **TELEA dragged lightness inward** from a nearby bright edge, leaving a pale smudge on
   dark leggings. Shift the patch onto the surrounding ring's mean.

### Gotchas
- Seed a span, never a single frame: on `7706927397483875597` the eye-confirmed frame
  f502 scores `fabric=0.045` because hair crosses the mark; f500 scores `0.841`.
- A leash (`--leash 150`) is required. Unleashed, the track walks to the strongest
  straight bright edge in the room -- a skirting board or a shoe.
- Erase radius must adapt: a swinging mark smears wider than a still one, and a fixed
  radius leaves a crescent behind.
- Judge the result at viewing scale. A 3x crop exaggerates residue that is invisible at
  the size anyone watches.

## CORRECTION: the above shipped a logo. What was actually wrong.

The owner found the Halara glyph still on screen in two delivered files. A re-audit with
gate-free detection then found it in **9 of the 20**, six of which had been handed over as
clean. Everything in the section above about surveying and accepting spans by eye is
still right; the detector feeding that survey was not.

**Three bugs, all mine, all of the same kind: a filter deciding before a human looked.**

1. **The fabric gate rejected the real glyph.** On `7695552246242626830` the mark scored
   `ncc=0.784` and was thrown out for `fabric=0.291` against a 0.35 floor. That floor came
   from four positives where the mark sat mid-seat surrounded by fabric. This one sits at
   the **waistband**, so the window around it holds a seam, a top and skin. One gate tuned
   on four examples hid an entire placement. There is now NO appearance gate.

2. **Tracks were ranked by length, not match.** A coffee machine bolted to a worktop
   persists through every frame; the glyph comes and goes as the body turns. Length-first
   ranking buried the real mark below ten pieces of furniture. On frames where the mark is
   visible it ranks **#0 or #1 of 60** by match quality. Sort by `ncc_max`, never by `n`.

3. **The frame window that stopped the tracker wandering also stopped it looking.**
   `7706927397483875597` has the glyph at f60, f205 AND f515; the window covered 440-580.
   `glyph_erase.py` has no window: accepted tracks are covered wherever they occur.

Plus one bug found by verifying the render: merging several accepted tracks into ONE
anchor timeline and interpolating across it walks the patch through the empty space
between two different marks and paints neither. Plan **per track**; a frame covered by two
tracks gets two erasures.

### The rule this corpus keeps teaching
Reviewing a filtered candidate list by eye is not verification -- it just moves your
confidence onto a filter you have not tested. Detect with recall, rank by match, and let
a human reject. A false positive costs a glance; a false negative ships the logo.

### Verification that actually catches this
`verify_glyph.py` re-runs the finder on the RENDER at the exact points the mark occupied
and compares before/after. It flagged four files; looking at those frames showed three
were fabric texture and one was a genuine surviving logo. Neither the number nor the
eyeball alone would have separated them.

Audio: mux WITHOUT `-shortest`, or it clips ~20 ms off the end of the original track.

## CORRECTION 2: the detector and the eraser disagreed about which frame was which

Found while verifying the second batch of 20. Everything in CORRECTION 1 still holds; this
sits underneath it and explains several symptoms that looked like separate bugs.

**`glyph_find` seeked (`cap.set(POS_FRAMES, n)`); `glyph_erase` counted frames as it
decoded.** On H.264 those do not always agree -- on `7700669894278352142` the picture at
a sought f300 and f430 is NOT the picture at the decoded f300 and f430. So a mark measured
at "f430, (166,812)" was erased at f430 at a position 84 px away, and the logo stayed on
screen. Both now decode sequentially. The per-frame relocation step that had been added
earlier was papering over this mismatch, not fixing it.

### Everything else that had to be fixed in the fill, each found by LOOKING at a render
1. **TELEA propagates structure inward.** Near a waistband it paints a bright wedge into
   the leggings. Shifting its mean onto the fabric colour does not remove the wedge --
   the logo goes and an obvious pale cone takes its place. Replaced with a gradient fit.
2. **The ring MEAN is not the fabric.** At a waistband the ring reads luminance 68 where
   the leggings are 36. Trim ring pixels more than 2 MAD off the median luminance.
3. **A blind disc spills off the garment** onto the wall behind her and fills it with
   fabric colour. Paint the deviating blob, not a disc; a blob touching the rim is
   background and is left alone.
4. **A WIDE ring at a garment edge is half leggings and half wall**, and a fit through
   that is grey -- which painted a grey disc on a hip. Sample the collar touching the mark.
5. **A mark fused with bright clutter** (hair) forms one blob that reaches the rim, so
   rule 3 then discards the MARK. Escalate the threshold until they separate.
6. **`blob_radius` returned 32 px for a 12 px mark.** Capped at 22.
7. **The blob search stopped at 17 px.** Held up to camera the mark smears to 30. Now 26.
8. **A 6 px speck can win the blob search**, giving a 44 px patch where neighbours need
   400. A guaranteed 7 px core closes that.
9. **Anchors are measurements; do not re-search them.** A 120 px re-search at an anchor
   locked onto hair 40 px away. Relocate only on interpolated frames.
10. **Verify in a TIGHT window.** A 68 px window reports the best match anywhere nearby,
    so a seam two centimetres away reads as a surviving logo.

### What the re-review found, and the cost of a loose accept
Re-reviewing all 40 against corrected detections, THREE videos had no Halara mark at all.
What had been "removed" from them was a round lens bloom on teal fabric, a dresser in the
background, and a hoodie drawstring plus a wall fixture. An over-erase is not free: it
puts a visible patch on clean fabric. Of 40 videos, 14 carry the mark and 26 ship as
untouched originals, byte-identical to source.

**A stationary track is probably a fixture.** A mark on a garment moves with the body; a
light switch holds the same screen position while she moves. Useful as a review hint --
never as a gate, since three confirmed marks were stationary because she was holding still.
