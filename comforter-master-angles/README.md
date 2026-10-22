# Cloud comforter — master locked product angles

Three reference stills pulled from a single source video, for use as the **master locked
product images** in an image/video generation prompt ("lock in these three product images,
upload them with every prompt you generate").

## The images

| File | Source frame | What it locks in |
|---|---|---|
| `01-full-spread-on-bed.png` | t = 2.00s | Size and coverage — the comforter spread over a king bed, both side falls and the foot drape visible. Establishes scale and the full tie-dye colourway. |
| `02-edge-and-loft.png` | t = 5.50s | Thickness — the folded edge over the mattress corner, read against white bedding underneath. The rolled hem shows the true loft in profile. |
| `03-lifted-volume.png` | t = 0.00s | Texture and body — the comforter gathered and lifted, showing the ruched channel direction, the bubble/pile surface and how much volume it holds when bunched. |

All three are 1600px on the long edge, Lanczos-upscaled from a 720x1280 source.

## What the product actually is

Chunky **ruched faux-fur** (bubble/pintuck channel) comforter in a hot-pink and white
tie-dye marble. The channels run in parallel ribs; the dye is irregular, not a repeat
print — magenta blotches over white, with no two panels alike. Thick, high-loft, soft
drape; heavy enough to hold a rounded edge rather than falling flat. King/queen coverage.

## Caveats, before you paste these into a prompt

1. **One camera angle, three product states.** The source video is a locked-off tripod
   shot — the camera never moves. These are not front / side / three-quarter *camera*
   angles; they are the three most different *views of the product* the footage contains.
   If the prompt genuinely needs orthogonal camera angles, that takes a new shoot.
2. **A burned-in social caption was removed.** The source had
   "your bed + this blanket + one more episode" plus emoji burned in at x 232-488,
   y 598-704. It was located by per-pixel temporal variance across all 320 frames and
   repaired with a Poisson seamless clone of adjacent blanket texture — not a blur or a
   smear. Inspect the mid-frame area if you want to confirm.
3. **Provenance is not established.** The source file is a third-party short-form video
   (`7634326333555887373.mp4`) shot in someone else's bedroom. Frame extraction for
   reference is one thing; using these as the locked master for commercial creative
   assumes rights that have not been verified here.

## Regenerating

The PNGs are deliberately untracked (`.gitignore` hard-denies raster assets repo-wide).
They are reproducible from the source video:

```bash
python -P extract_angles.py /path/to/7634326333555887373.mp4 .
```

Requires `opencv-python` and `numpy`. Deterministic — same frames, same crops, same repair.
