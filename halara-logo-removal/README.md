# Halara de-branding — three creator videos

Removes every Halara reference from three sourced UGC videos so they can run as
Celeste creative: the spoken brand name, the branded packaging, and the logo on
the leggings themselves.

## Source → output

| Source (Downloads) | Output | Length | What changed |
|---|---|---|---|
| `7573443558061919502.mp4` | `renders/7573443558061919502_clean.mp4` | 44.00s (unchanged) | waistband badge painted out, 978 frames |
| `7579050132944014605.mp4` | `renders/7579050132944014605_clean.mp4` | 133.93s → 125.63s | 8.3s cut + badge/figure mark painted out, 1265 frames |
| `7572072268587715895.mp4` | `renders/7572072268587715895_clean.mp4` | 61.23s (unchanged) | waistband badge painted out, 1331 frames |

`renders/` is gitignored — the mp4s stay local.

## What was found

Audio transcribed with WhisperX (large-v3, word-aligned); every frame OCR'd in
both orientations with RapidOCR; brand-green pixels scanned across all 7,175
source frames.

- **Spoken "Halara"** — only in `7579050132944014605`, at 34.75–36.53s
  ("These are from a brand called Halara."). The other two never say it.
- **On-screen "Halara"** — only in `7579050132944014605`: the mailer wordmark
  (frames 1050–1220, confirmed by OCR) and a green hang-tag (frames 1263–1273).
  Both read mirrored, because she holds the bag reversed.
- **Logo on the garment** — all three. Two variants: an oval white badge with the
  figure inside (deck creator) and the bare figure mark (second creator). Both
  sit centre-back on the waistband and are about 14px across.

## The cut (video B only)

The spoken brand name and the visible packaging overlap, so one cut at frames
1037–1286 (34.57–42.87s) removes both. Both cut points sit at −50 dB — silent
gaps between sentences — so the join is inaudible. The line before it runs
straight into "Ooh, okay — is passing the test, it's very buttery soft."

## The logo: why this took three attempts

Worth recording, because the first two approaches each looked reasonable and
each left the logo on screen.

**Attempt 1 — template matching per frame.** Finds the badge by correlating a
picture of it against each frame. Fails two ways: on some frames a fabric fold
scores *higher* than the badge (at frame 420: fold 0.72, badge 0.52), so the
single-frame winner is the wrong object; and when the badge blurs or rotates the
match drops below threshold entirely. Tuning the threshold for precision left
only 461 of 1,320 frames painted in video A — the rest still showed the badge.

**Attempt 2 — paint everything that looks like a bright spot on fabric.** The
reasoning was that inpainting smooth navy with smooth navy is invisible, so
false positives are free. True, but the detector finds ~28 blobs per frame at
that sensitivity — mostly fabric sheen — and painting them all flattens the
garment.

**Attempt 3 — persistence AND appearance.** Neither signal works alone:
template matching picks the wrong object on single frames, and persistence alone
keeps fold highlights, which last just as long. Together they are decisive.
`track9.py`:

1. detects every bright blob per frame and scores each against the badge template;
2. links blobs into tracklets across frames;
3. keeps only tracklets that are **both** long-lived **and** badge-looking —
   2,878 candidate tracks down to 26 real ones in video A;
4. then re-locates the badge on every frame of a kept tracklet's span by template
   search in a small window around the predicted position.

Step 4 matters. Frames the blob detector missed were previously filled by linear
interpolation between neighbours, and the interpolated point drifts off a
fast-moving badge — that is exactly what left it visible at frames 308, 316 and
317. 1,833 of 1,863 spots in video A are now fixed by search rather than guessed.

A second bug had the same effect: the badge usually sits right under the
waistband, so the "is this fabric?" ring test was sampling skin and rejecting the
frame. It now measures only the navy part of the ring.

Removal itself is `cv2.inpaint` (Telea) over a feathered disc, with film grain
re-added at the sigma measured on the surrounding fabric — a plain inpaint reads
as a smooth blob against the grain of the source.

## Verification

Every frame of every render was reviewed, two independent ways.

**Visual.** `reviewall.py` crops the badge region from every frame and tiles them
280 to a sheet — a surviving badge shows up as a bright dot. 26 sheets covering
all 6,926 output frames, all read. This is what caught the frame 259/260 and
308/316/317 misses that the detectors reported as clean.

**Programmatic.** `verify4.py` re-runs the persistence+appearance detector
against the rendered file; anything it keeps is a badge-shaped object that
survived. Results, each inspected by eye:

| | tracks flagged | what they actually are |
|---|---|---|
| A | 3 | her fingernails, a fabric fold, hair |
| B | 7 | hair strands, the purple top, the wooden railing |
| C | 19 | fabric creases and the inner-thigh seam highlight |

No real badge remains in any of the three. Note the scanner flags white ovals on
dark fabric, and fingernails are exactly that — the programmatic pass alone is
not sufficient, which is why every flag is checked visually.

## Quality

Single decode → encode per file, no intermediate re-encode. Original resolution,
frame rate and pixel format throughout. libx264 CRF 15 preset slow, which lands
well above source bitrate:

| | source | output |
|---|---|---|
| A | 3.67 Mbps | 8.35 Mbps |
| B | 1.09 Mbps | 2.79 Mbps |
| C | 2.53 Mbps | 6.58 Mbps |

Audio is stream-copied for the two files with no cut. B's audio is re-encoded
once at 192 kbps AAC because the cut requires it; its video and audio durations
agree to 0.02s.

`renders/previews/` holds compressed copies for sharing only — never ship those.

## Re-running

```bash
python scripts/track9.py A /path/A.mp4 tpl_A.png,tpl_C.png 0.20 0.80 28 6 0.58 8
python scripts/render2.py A /path/A.mp4 track9_A.json out.mp4
python scripts/reviewall.py A out.mp4 track9_A.json review/A_%02d.png 170 66
python scripts/verify4.py A out.mp4 tpl_A.png,tpl_C.png 0.20 0.80 28 6 0.58
```

Video B needs tighter thresholds (`32 8 0.66`) — it is lower resolution, so
templates match more loosely and the looser settings over-select. It also needs
the cut passed to the renderer: `render2.py ... out.mp4 1037 1286`.
