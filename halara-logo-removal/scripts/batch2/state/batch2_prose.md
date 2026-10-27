# Kalodata ranks 21–65 — de-branding the next 45

Same scope as `TOP20.md`: the 600 highest-revenue TikTok videos across four
UltraSculpt products (25 Oct 2025 – 24 Oct 2026), catalogued in
`kalodata/halara_top600_by_revenue.xlsx`. Batch 1 took ranks 1–20 as a pilot.
This is ranks 21–65.

Forty-four of the forty-five are here. **Rank 33 (@cuddlylittleb, $119.58k)** has
been deleted from TikTok and is not recoverable from any cache; there is no
stored top-600 list past rank 65, so pulling a rank-66 substitute needs a fresh
Kalodata scrape. Say the word and it is a short job.

## What this batch found that batch 1's method would have missed

Three defects, all of the same shape as the two in `TOP20.md`: **a measurement
that reports presence read as if it reported completeness.**

### 1. The sweep built to find the garment mark could not find it

Batch 1 ended with a hip-to-knee sweep — pose-cropped tiles, one per sampled
frame, laid out in pages for a human-scale look — because no detector in this
project finds the printed glyph. All three detectors return zero detections
across all 31 frames of the one mark confirmed by hand.

Before handing 1,847 pages of that sweep to twenty reviewers, it was measured
against that same confirmed mark. It showed a 20-pixel glyph at about **9
pixels**. The calibration card (`work/refcard.png`) is the evidence: in its
unringed row the mark is a speck, and the only reason it can be located at all
is that the ringed row below says where to look.

Two causes, both arithmetic. The tile was square against a region that is far
taller than it is wide, so the fit was height-limited and threw away a third of
the scale for nothing; and the crop clipped the outer thigh, where the mark
often sits. Rebuilt portrait, 400×440, with padding: **0.90×, a 20px mark at
~18px.** Both batches were re-swept through it, batch 1's *delivered renders*
included — a sweep that cannot see the mark is not evidence that batch 1 is
clean either.

### 2. The hand-written caption list was two videos short

The on-screen brand masks came from a dict of jobs typed by hand. Re-deriving
the same list from the text reader's own output found **eight** videos with
burned-in brand text, not six.

Rank 53 (@aquilaskyofficial) was one of the two. It carries `THESE HALARA BUTT`
across frames 41–71 and `GRABYOUR HALARA` across 978–1002, and it was in
neither the mask plan nor the cut plan. It would have shipped with the brand
name burned into the picture, twice.

### 3. The sighting cap dropped twelve sightings without saying so

The review harness verified at most eight sightings per chunk. Four chunks
reported more, and **twelve sightings were trimmed before anything looked at
them** — among them a legible chest wordmark on rank 31 and three "sure"
waistband ranges on ranks 44, 45 and 49. The cap left no trace in the output; a
chunk that reported thirteen and a chunk that reported eight looked identical
downstream.

The cap is gone. Every sighting is verified, and a chunk that reports more than
eight now says so in the log.

## The three moving marks

Three videos carry a brand mark that moves with a hand rather than with a body,
so a fixed box cannot cover it.

| # | Creator | What it is | Frames | How it is covered |
|---|---|---|---|---|
| 41 | @jessfishinfordeals | green Halara packaging, held to camera, mirrored | 146–246 | colour segmentation |
| 53 | @aquilaskyofficial | cream "Halara / S / 7/8" garment size label | 877–1049 | template track |
| 65 | @vonnakv | green Halara packaging, held to camera | 320–432 | colour segmentation |

The first attempt tracked them by template matching. On rank 65 it reported the
mark held for all 161 frames of its window; rendering every keyframe at its own
tracked box showed it had locked onto a flat red sleeve, and the real mark spans
about forty frames. Template matching on a near-uniform patch will always find a
near-uniform patch. Two tests fixed it: the patch must still resemble the
*original* sighting, not just the previous frame, and a region too smooth to
contain a wordmark is rejected outright.

For the two packaging marks even a corrected track was the wrong instrument. The
card tumbles and motion-blurs, so the wordmark stops matching while it is still
perfectly legible. The green does not blur away. Segmenting the card by colour
(hue 58–88, measured off the card itself) tracks it through the blur — the hue
band was first set wider and grabbed a teal top, which is why it is measured and
not guessed.

## Repair, not erasure

Covering the green card with an inpaint turned it into a red smear for three
seconds: the region is 130×160 and the inpaint pulled the creator's red shirt
into it. The fix is not a bigger inpaint but a smaller mask — select only the
lettering, repair it from the card's own colour, and the card reads as blank
packaging with the hand intact.

That selection then caught the creator's thumbnail as lettering and turned her
thumb brown. Print is neutral; skin and painted nails are not. Dropping
saturated pixels from the selection fixed it.

Rank 53's size label needed the opposite polarity — dark print on cream, where
the packaging is white print on green — which is not guessable from the mode
name and is now explicit.

## Treatment

| Kind of mention | Treatment |
|---|---|
| Spoken brand name | cut from the picture as well as the track |
| Brand word inside a burned-in caption | inpainted; the creator's own copy around it stays |
| Wordmark on packaging / hang tag / size label | `untext` — repaint only the glyphs, keep the object |
| Printed garment glyph | painted out per frame, position tracked |

Halara's **product-line names stay in** — "Rumpalicious", "Sew Cinch", "Rumpy
Lift", at the owner's direction on 27 Oct 2026. The windows are costed in
`work/prodcuts.json` if that changes. "UltraSculpt" was never a candidate:
Celeste uses it too.

## What the audio pass covers

Every transcript was re-read against the cut plan: **34 of the 44 videos name
the brand out loud, and 50 cut windows remove every mention.** The match is phonetic,
not literal — WhisperX renders "Halara's UltraSculpt" as *"hilarious ultra
sculpting"* in rank 62, and the Spanish-language rank 52 says *Alara*. A literal
string search finds neither.

## What is NOT claimed

The verify pass re-transcribes the rendered audio and re-reads the rendered
picture in both orientations. It covers the spoken brand name and brand text in
the image. **It does not cover the printed garment glyph** — no reader in this
project detects a 20-pixel butterfly, which is why the sweep and its review
exist. A clean verify report says nothing about that mark, and the report says
so rather than letting a green tick imply more than was measured.

Band coverage, measured rather than assumed:

| Band | Region | Scale | A 20px mark reads at | What it is for |
|---|---|---|---|---|
| garment | hip to knee | 0.90× | ~18px | the printed glyph on leggings |
| torso | shoulders to hip | ~1.0× | ~20px | the same glyph on tops, bras, jackets |
| wide | whole frame | 0.45× | ~9px | **large objects only** — packaging, boxes, tags |

The wide band genuinely cannot find the small glyph and its reviewers are told
so outright. A small mark on a shoe, or reflected in a mirror, is outside all
three bands; the text reader is the only thing that would catch it.

## Source provenance

Three videos in this batch are by @vivianinvegas (ranks 31, 44) and @vivinvegas
(rank 63). Her footage is recorded as cleared for commercial Celeste use,
owner-stated, with no licence document on file. The standing rule that competitor
footage is reference-only applies to every video in this batch equally, not to
hers in particular — that is a call already made for this project, and it is
noted here rather than re-argued.
