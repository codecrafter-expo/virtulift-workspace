# FacelessYT — animated explainer pipeline

Topic → script → voiceover → animated 16:9 video, with no footage, no camera and
no per-video art budget.

Built by reverse-engineering the format of **Zenn** (`@Zenn0009`, 172K subs) —
specifically *Why Are Humans Dumber Now?* — then rebuilding the production system
from scratch with an independent art identity.

---

## What the reference format actually is (measured, not guessed)

| | |
|---|---|
| Runtime | 8–10 min (reference: 10:26) |
| Script | ~1,760 words @ **169 wpm** |
| Visual beats | **~170 per video** — a new composition every **3.7 s** |
| Art | Flat vector on cream. **No AI video, no stock footage, no faces.** |
| Palette | ~6 muted colours + one dark ink outline |
| Cast | A recurring blob mascot, recoloured per role |
| Captions | Rolling 1-line block, bottom-centre, bold |
| Cadence | A video every **2–5 days**; 29 videos → 172K subs |
| Views | 4.6K–65K per video |

The important finding: **the visuals are illustration, not generation.** That is
why this is reproducible in code and why it costs approximately nothing per
video. Ten minutes of AI video would run $250+; ten minutes of SVG runs $0.

Structure of the hook (first 40 s), which the demo script mirrors:
> direct question → set up the consensus → name the concept → break the
> consensus → open the loop.

---

## Install

Already satisfied on this machine. For a fresh one:

```bash
python -m pip install playwright edge-tts requests pillow && python -m playwright install chromium
```

ffmpeg is taken from the `imageio_ffmpeg` wheel — see `engine/assemble.py`.

## Run

```bash
cd engine && python build.py ../projects/demo/script.json
```

That is a **dry run**: it prints beat count, word count, estimated runtime and
estimated cost, and spends nothing. Add `--confirm` to actually build.

```bash
cd engine && python build.py ../projects/demo/script.json --confirm
```

Useful flags: `--engine edge|elevenlabs`, `--clean` (discard cached frames),
`--fps 30`, `--out path.mp4`.

Re-running is cheap. The voiceover is content-hash cached and every scene's
frames and clip are cached on disk, so editing one beat re-renders one beat.

---

## Writing a video

A script is a JSON list of **beats**. One beat = one sentence or two of
narration + the picture that goes with it.

```json
{
  "title": "Why Can't You Remember Being a Baby?",
  "engine": "edge",
  "beats": [
    { "say": "Almost nobody remembers anything before the age of three.",
      "scene": { "type": "bignum", "value": "3", "label": "years old" } }
  ]
}
```

Target ~170 beats and ~1,800 words for a 10-minute video. Beat durations are not
authored — they are derived from where the words actually land in the rendered
voiceover, so the picture can never drift out of sync.

### Scene types

| type | use it for | key fields |
|---|---|---|
| `chars` | comparison, generations, "people" | `items[{color,face,scale,dy,label}]` |
| `title` | naming a concept | `text` (use `\|` to split lines), `size` |
| `bignum` | one statistic | `value`, `label`, `dot_count` |
| `line` | trend, rise, reversal | `points[[x,y]…]` 0–1, `drop`, `markers` |
| `bars` | discrete comparison | `values[]`, `labels[]`, `colors[]` |
| `icons` | "here are the three things" | `items[]`, `scale`, `gap` |
| `compare` | A = B, A → B | `left`, `op`, `right` |
| `timeline` | eras, progressions | `from`, `to`, `items[]` |
| `arrow` | emphasis beat | `dir`, `color` |
| `stack` | hierarchy, accumulation | `n` |
| `grid` | proportions you can count | `total`, `filled`, `cols`, `label` |

Faces: `neutral · happy · worried · flat · surprised`.
Icons: `brain book clipboard clock bulb chip phone plant dollar question check
cross eye seed flask globe`.

Adding a scene type is one function in `engine/scenes.py` returning SVG, plus an
entry in `RENDERERS`. Adding an icon is one entry in `_icon_body`.

---

## Re-skinning the channel

Everything visual lives in `style/theme.json` — palette, ink, stroke weight,
fonts, caption style, mascot proportions, motion feel. Change that file and the
entire channel changes; no engine code moves.

The shipped identity ("Driftwood") is deliberately **not** a copy of the
reference channel's art. Copying a format is normal — this is an established
genre. Copying a specific channel's mascot and palette makes you a knockoff
competing head-on with the original, and invites a trade-dress complaint. Own the
identity; borrow the system.

---

## Costs

| Step | Cost |
|---|---|
| Script | your Claude session |
| Voice — `edge` | **$0** |
| Voice — `elevenlabs` | ~$0.17 per 1,500 chars (~$1.10 per 10-min video) |
| Art, render, assembly | **$0** |
| **Per 10-min video** | **$0–1.10** |

Render time for a full 10-minute video is roughly 15–25 min on this machine,
almost all of it in ffmpeg, and it is resumable.

**Voice licensing:** `edge` uses Microsoft's Edge read-aloud endpoint — fine for
prototyping and internal review, but it carries no commercial licence. Before
monetising, move to `--engine elevenlabs` (blocked right now: the ElevenLabs
account returns `payment_issue` — an unpaid invoice, not a code fault) or to
Azure Speech / Google / Play.ht, which have explicit commercial terms.

---

## Status

Working end to end and verified.

| project | | |
|---|---|---|
| `projects/demo` | 93 s, 21 beats | first proof of the pipeline |
| `projects/baby` | **10:25, 174 beats, 1,757 words** | full-length |

Both 1920×1080, 48 kHz stereo, captions burned from real voice timings. Verified
at the 10-minute mark: **zero caption drift** — every cue still lands on its own
scene, because durations come from voice timestamps rather than being authored.

### Format match against the reference

| | Zenn | this |
|---|---|---|
| Runtime | 10:26 | 10:25 |
| Script | 1,762 words | 1,757 words |
| Pace | 169 wpm | 169 wpm |
| Visual beats | ~170 (one / 3.7 s) | 174 (one / 3.6 s) |
| Music bed | none | none |
| Loudness | −15.1 LUFS | −14 LUFS |
| Background | `#F4F0ED` | `#F4F0E6` |

Pace is set by `"rate"` in the script (`-7%` for edge, which otherwise runs
181 wpm). The reference carries **no music bed** — measured, 18 true silence gaps
per 90 s — so `music: null` is the faithful setting, not a gap.

`projects/baby/script.json` carries a `_sources` field listing the five papers
behind its claims. Keep doing that — it is the difference between a research
channel and the mass-produced content YouTube demonetises. Where a finding is
contested (the Simcock & Hayne replication), the script says so out loud rather
than picking the tidier version.

Not built yet, in the order I would do them:

1. **Thumbnail generator** — same SVG engine, 1280×720. Thumbnails drive CTR more
   than anything else in this genre.
2. **Research step** — the scripts must be factually sound. Faceless channels get
   demonetised for mass-produced low-effort content, and the defence is real
   sourcing. Worth wiring a research pass that cites sources per claim.
3. **Music bed** — `assemble.finish` already accepts `music=`; it needs a licensed
   track and a ducking pass.
4. **More scene types** — map, quote card, split-screen, process/flow.
5. **Upload** — YouTube Data API scheduling.
