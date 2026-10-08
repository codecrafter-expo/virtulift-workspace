# kids — toddler content engine for the 24/7 loop channel

Generates the episode library that feeds `Desktop/yt-loop-live`. Same engine as
the explainer channel, different skin and a different scene vocabulary.

```
generate.py        write 66 episode scripts (+ timing validation)
build_library.py   build them all, deliver to C:\yt-loop-media\source
episodes/<slug>/script.json
```

```bash
python generate.py                    # writes scripts, reports total runtime
python build_library.py               # dry run: what would build, how long
python build_library.py --confirm     # build everything (~5 h, resumable)
python build_library.py --confirm --only letters
```

Cost is **$0** — free edge TTS, all art rendered locally as SVG.

---

## What it produces

66 episodes, ~1.9 h of distinct footage, across five families:

| family | episodes | shape of each |
|---|---|---|
| counting | 40 | one item, counted to 5 or 10, forwards then backwards |
| alphabet | 13 | two letters, each with case pairing + a noun + a count |
| colours | 4 | two colours, each named, counted, then "find one near you" |
| shapes | 4 | two shapes, each named, counted, then traced |
| animals | 5 | three animals, each named, its sound, then counted |

All narration is original descriptive text. No rhymes, no songs, no borrowed
characters, and every piece of art is original geometry — which matters more
here than on a normal channel, because a 24/7 broadcast is the worst possible
place to be carrying someone else's melody or mascot.

---

## The timing constraint

`assemble.scene_clip` cuts each scene at `-t beat_dur`, and `beat_dur` comes
from where the words land in the voiceover. A count scene that staggers ten
objects animates for ~8 s; if its narration were "Ten apples" (~1.2 s) the clip
would be truncated and a child would watch four objects appear and then a hard
cut.

So counting beats narrate the count aloud, and two knobs keep picture and voice
together:

- **`start`** — when the first object lands. Set from the measured duration of
  whatever is said *before* counting begins, so object one arrives on the word
  "one" rather than during the introduction.
- **`step`** — 0.80 s, matched to the narrator's pace on "One. Two. Three."

`generate.py --check` validates every beat against its own animation length and
refuses to pass silently if narration is too short. Keep it clean; a failure
there is a scene that will visibly truncate.

If you change `WPM`, `RATE`, or the voice, re-run `--check` — the speech model
that computes `start` is calibrated to those three values.

---

## Three engine bugs found and fixed while building this

These were pre-existing and affected the explainer channel too.

**1. Animation never rendered.** `render.scene_frames` drove the animation clock
by hand, then called `page.screenshot(animations="disabled")`. That Playwright
option fast-forwards every finite CSS animation to its end state before
capturing, silently overriding the clock — so all N frames of a burst came out
byte-identical and every "animated" video was a slideshow of settled cards.
Measured before the fix: 242 frames, **1 distinct**. After: **85 distinct**.
Worth re-rendering `projects/baby` and `projects/demo` with `--clean` — they
have never actually animated.

**2. `--clean` left stale clips.** It wiped `frames/` but not `clips/`, and clip
caching was on file existence alone. Re-rendered art never reached the output.

**3. Clip cache ignored duration.** Editing a script changes voiceover timing,
but `c0000.mp4` was reused regardless — so the video kept the old beat lengths
while the audio changed, and `finish()`'s `-shortest` then cut the tail off.
One episode lost 7 seconds of narration this way. Clips are now keyed
`c{i}_{dur}.mp4`.

---

## Re-skinning

`style/theme_kids.json` ("Bloom") holds the entire toddler look — palette, ink,
stroke weight, caption size, motion feel. The engine picks it up via
`FACELESS_THEME=theme_kids.json`; without that variable it renders the
explainer identity ("Driftwood") and nothing here is disturbed.

Scene types live in `engine/scenes_kids.py`: `count`, `shape`, `colorcard`,
`animal`, `letter`, plus 13 animals and 22 everyday objects. Adding one is a
function returning SVG and an entry in `KIDS_RENDERERS`.

---

## Open item: voice licensing

`edge` TTS is free and has no commercial licence — it exists to serve Edge's
read-aloud feature. Fine for building and reviewing the library, which is what
it is doing here. Before monetising, move to a backend with explicit commercial
terms. `voice.py` (ElevenLabs) already takes the same script format, and Azure
Speech, Google, or a local Piper install would each be a drop-in module
implementing `synthesize(beats, out_dir, ...)`.

Swapping later is cheap: re-run `build_library.py --confirm` with the new
engine. The scripts, art, and timing model are unaffected.
