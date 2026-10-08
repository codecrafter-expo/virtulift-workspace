# BP-Tracker Ad — recreation of the `iCardiac` Shorts format

Output: `out/bp_tracker_ad.mp4` — 1080×1920, 30 fps, H.264 + AAC, 43.3 s, ~29 MB, faststart.

Rebuilt from the teardown of YouTube Shorts `NWxxeI2oqn8`
(`03_V1_23062025_HR_FB_Video_EN_Comp_iCardiac_Attack_New_MC.mp4`, 57.5 M views).
That video is a **paid Meta/Google ad creative**, not an organic hit — it was uploaded
through a Google Ads video-ad channel (customer ID 257-225-0648) and shows a 0.28 %
like rate with 3 comments. The *structure* is what was worth copying.

## What changed from the original, and why

The source ad claims a phone camera can measure blood pressure. It cannot. No
smartphone-camera-only BP app has FDA clearance; the only FDA-cleared cuffless device
is a dedicated wearable band. Reproducing that claim violates Meta and Google health
policy and has FTC precedent (Aura Labs, "Instant Blood Pressure", 2016).

So the skeleton is preserved exactly and the offer is swapped to a defensible one —
**log your readings from a real cuff and show your doctor the trend**. Every factual
line is CDC/NCHS-backed:

| Line | Basis |
|---|---|
| "4 in 10 people with high blood pressure don't know it" | ~41 % of US adults with hypertension are unaware (NCHS) |
| "It has NO symptoms" | CDC: high blood pressure "typically has no signs or symptoms" |
| The 8 risk factors | Standard CDC-listed modifiable + non-modifiable risk factors |

Nothing in the cut claims the app measures, diagnoses, or lowers blood pressure.

## Act structure (mirrors the reference)

| Act | Time | Beat |
|---|---|---|
| 1 | 0.00–3.85 | Hook — runner (looks healthy) + red bar. Slow 1.09× punch-in |
| 2 | 3.85–23.13 | 8 risk cards on a persisting cascade collage, ~2.13 s each |
| 3 | 23.13–31.38 | Pivot — symptom checklist struck through in red |
| 4 | 31.38–43.30 | Demo — one static shot, no cuts, chart builds, end card |

Act 4 is 27 % of runtime as a single unbroken shot — the reference does the same thing
(40 %), and it's deliberate: by then only qualified viewers remain.

## Measured caption spec (scaled 1.5× from the 720×1280 reference)

- Red bar: `#FD4C4C`, 80 % frame width, top edge at 9.5 % of frame height, 66 px Fredoka Bold
- Risk captions: Fredoka Bold 104–116 px, white, 13 px black stroke, baseline 261 px off the bottom

## Pipeline

```bash
python fetch_clips.py   # Pexels-licensed footage -> clips/ + SOURCES.md
python build_gfx.py     # captions, symptom card, app UI frames, end card -> gfx/
python vo.py            # edge-tts VO on a fixed grid -> audio/vo.m4a + timeline.json
python assemble.py      # 4 acts -> concat -> mux -> out/bp_tracker_ad.mp4
```

`timeline.json` is the single source of truth — every visual cue is derived from the VO
beat timings, so changing a line of script re-times the edit automatically.

## Known gaps

1. **No music bed.** `style/music/` only holds nursery-rhyme tracks from the kids arm.
   Drop any file at `audio/music.mp3` and re-run `assemble.py` — it is detected
   automatically and mixed at −22 dB with a 1.4 s tail fade.
2. **edge-tts licensing.** Per `engine/voice_edge.py`, the Edge endpoint is fine for
   prototyping/internal review. For a monetised or paid-media run, re-cut the VO through
   a TTS product with explicit commercial terms.
3. **`r3_salt` card is dark** (edamame in a black bowl) and reads murky at card size.
   Swap for a brighter salt-pour clip if it underperforms.

## Licensing

All footage is Pexels License (commercial use, no attribution required); per-asset
attribution is logged in `SOURCES.md` anyway as claim defence. All graphics — captions,
symptom card, phone frame, app UI, end card — are rendered in code by `build_gfx.py`,
so there is no third-party image license and no Apple device IP (the reference ad
composites a real iOS home screen; this does not).

Note on stock licensing: Pexels/Pixabay restrict portraying identifiable people in
connection with sensitive subjects. This cut never labels a person as *having* a
condition — the risk-factor cards show objects, activities, and neutral portraits, and
the "no symptoms" beat is a rendered graphic. That is deliberate, not incidental.

## Gotcha fixed during the build

The end-card `fade=alpha=1` silently never appeared: a bare PNG input is a single frame
at t=0, so the fade evaluated alpha at t=0 (transparent) and froze it. Fixed with
`-loop 1 -framerate 30 -t <len>` on that input. Same class of bug as the
`ffmpeg-still-clips-need-loop` note.
