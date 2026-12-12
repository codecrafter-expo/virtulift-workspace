# Tier 0 review — can these 271 ship as they are?

**No. 25 of 271 carry Halara.** Checked 2026-12-12.

| surface | videos | how it was found |
|---|---|---|
| spoken name | 8 | ASR manglings: `Laura`, `Lara`, `Marca Lara`, `UltraSkull`, `ultra sculptural` |
| on-screen text | 11 | OCR manglings past exact matching: `Htalara`, `HALARAS ULTRASCUPLT`, `HALARAS BUTTERY SOFT`, `Halaras tummy control`, `Haiara Legging`, `RUN!HALARA`, `IloveHalara`, `Halar` |
| garment glyph | 4 | a four-pointed device printed on the leggings |
| swing tag | 2 more | green Halara tag held to camera / on a rack |

The remaining 246 are *not* cleared — see the open item at the bottom.

## The garment mark is real, and earlier passes said it wasn't

The leggings carry a small four-pointed glyph, usually on the hip above the V-seam.
Earlier passes reported no garment mark because 51 crops were judged one at a time and
45 of them genuinely were earrings, phone flashes, eye catchlights and slipper studs.

Two things settled it:

1. **Track, don't stare.** A specular highlight slides across fabric as the body turns;
   a print holds station against a seam. Nine frames (f395–f480 of `7707411640727260429`)
   showed the glyph fixed relative to the garment seam.
2. **The tag names the glyph.** `7697025947467320607` holds a green Halara swing tag to
   camera: the word `Halara` above the same device printed on the leggings. OCR read that
   tag as `Haaa` — it scored on the matcher's exact threshold and nearly went out as a
   false positive.

## Three detectors were blind at once

- **OCR matched exactly.** Measured against 24 videos whose captions are known to carry
  the brand: 64 of 559 fragments — 11% — spelled past it. Fixed in `rules.scan_ocr`.
- **The mark gate keys on brightness, not shape.** It fires on any small bright blob, and
  still found only 2 hits in a video carrying the glyph in every frame sampled. Loose and
  tight in the wrong directions at once.
- **The tag pass reports 0 tag frames** while at least three videos show a tag plainly.

## The glyph detector does not work — do not quote its numbers

`sparkle_scan.py` matches the glyph by shape (multi-scale NCC, gated on a dark smooth
surround). Validated against 4 eye-confirmed positives and 4 eye-confirmed negatives:

```
lowest POSITIVE : 0.845
highest negative: 0.906
separated       : NO
```

No threshold splits them. An earlier probe reported 121 videos; it ran at
`--step 20 --max-frames 12`, so it saw only the first 240 frames of each file and scored
0.000 on a confirmed positive whose glyph is at frame 270.

## Audio tier: closed and verified on the render

The 19 videos with mangled speech were re-detected, re-edited and checked two ways:

- 35 of 35 mute spans measure RMS 0.0; picture byte-identical except where blur boxes
  legitimately force a re-encode.
- All 19 re-transcribed **from the rendered file** and re-matched: brand still audible 0.

RMS 0 only proves the editor silenced what it was told to. Re-transcribing the render is
what proves it was told the right thing.

## Open

**How many of the 1,265 carry the glyph is unknown**, and nothing should ship until it is
known, because the glyph is on the product rather than in the edit — any video showing the
leggings at sufficient resolution may carry it.
