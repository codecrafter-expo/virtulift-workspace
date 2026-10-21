# celeste-video-edits

Takes the 85 UGC clips published at `https://celeste-ad-tests.vercel.app/#videos` and
turns each into a Celeste L'Amour ad: Halara out, Celeste L'Amour and the Buy 1 Get 1
Free offer in, placed around whatever the creator already put on screen.

Four things happen to every clip, and nothing else happens to any clip.

| | what | how it is decided |
|---|---|---|
| 1 | no spoken "Halara" | `faster-whisper` word timestamps; only the word is faded out, 40ms each way, never the sentence |
| 2 | no on-screen "Halara" | OCR at 2x upscale; the rectangle is blurred for exactly the seconds it is up |
| 3 | no Halara mark on the leggings | per-frame detection of the four-point sparkle, removed with a morphological opening and closing through a mask |
| 4 | Celeste L'Amour + the offer block | rebuilt to the measurements of `hero-12s.mp4`, placed against a map of the creator's captions, face, motion and detail |

Other brands (`lululemon`, `so cinched`) are **detected and reported, not removed** -
the brief was Halara. `data/audit/*.json` lists every one.

## Run order

```bash
SRC=<folder of source mp4s>
python tools/audit.py    --src $SRC --workers 6     # speech + on-screen text + where the frame is busy
python tools/subject.py  --src $SRC --workers 4     # faces, motion, detail, per band
python tools/logodet.py  --src $SRC --workers 4 --sheet   # the garment mark -> a mask video
python tools/plates.py                              # one overlay PNG per clip, placed
python tools/render.py   --src $SRC --workers 3     # one ffmpeg pass per clip -> out/
python tools/verify.py   --src $SRC --workers 4     # re-read the OUTPUT and check every claim
python tools/sheet.py    --src $SRC --compare       # contact sheets for eyes
```

`out/` is in the repo's hard-deny block, so the renders stay on disk and only the
tools, the measurements and the QC reports are tracked.

## The overlay, exactly

Measured off `celeste-leggings-ad-formats/out/video/hero-12s.mp4` at 1080x1920:

```
left margin         x 0.069
BUY 1               Impact, cap height 118, cream #FDF3DD, cap top 0.650
GET 1 FREE          Impact, cap height 118, lime  #DCF4A1, cap top 0.732
2 PAIRS FOR $49.95  Arial Bold, cap height 26, cream,      cap top 0.808
SHOP NOW            Arial Bold, cap height 23, cream,      cap top 0.842
scrim               black, 0 -> 140 alpha from y 0.56 to the bottom edge, power 0.7
shadow              every glyph backed by black at 200 alpha, Gaussian blur 9
timing              fades in over 0.3s -> 0.75s, then holds to the last frame
```

`CELESTE L'AMOUR` is added to that system rather than beside it: the same Arial Bold
and the same cream, at cap height 30, centred, letterspaced 0.17em, carried by the
same blurred shadow and no bar of its own. It is legible on white kitchen walls and
on black gym floors, and it is never the loudest thing in the frame.

## Placement is per clip

The block starts at the hero film's own geometry and moves only when that position
would cover something. Cost per horizontal band:

- **creator captions** (weight 12) - OCR boxes, weighted down to 0.3 when they are
  low-confidence, tiny or flash past, because a water-bottle label is not a caption
- **faces** (weight 10) - Haar frontal and profile over sampled frames
- **motion** and **detail** (weight 0.35 / 0.25) - tie-breakers only

and **drift** (14 per unit) for leaving the reference position at all. The result:
65 of 82 clips take the reference geometry to the pixel. The ones that move, move
because something is there - a caption block across the middle of the frame, or a
face across the top.

## What each tool writes

```
data/audit/<id>.json    every OCR box with a time range, the word-level transcript,
                        the spans that name a brand, and a 24-band occupancy map
data/subject/<id>.json  face / motion / detail, 24 bands
data/logos/<id>.json    candidate tracks with the numbers behind each call
data/logos/mask/<id>.mkv  the per-frame mask, lossless gray
data/logos/sheets/*.png magnified crops of everything flagged, for checking
data/plates/<id>.png    the overlay, 1080x1920 RGBA
data/plates/index.json  where each block landed and what that position cost
data/render/<id>.json   what was actually removed from that clip
qc/<id>.json            the verifier reading the OUTPUT back
qc/sheets/<id>.jpg      six frames of the result, source alongside
```

## The one number worth knowing

The garment mark is about 11x11 pixels in a 540-wide frame. What finds it is not its
brightness - cabinet knobs, jar rims and sneaker highlights are all brighter - but
that it is **small** (area under 150px, where a knob is 230), **concave**
(circularity under 0.72, where a knob is 0.9), and sitting on **smooth dark neutral**
fabric (ring std under 14, mean under 100, saturation under 70). Those five numbers
were set by measuring the logo against the three knobs that the first version kept
mistaking for it; `tools/logodet.py` carries the table.
