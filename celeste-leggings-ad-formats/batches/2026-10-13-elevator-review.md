# Elevator film — draft reviewed against the Higgsfield original

Source: `d67a487c-8600-41cf-a90d-8430ed8b1a1e.mp4` (the "1 JERSEY. 100 OUTFITS." film)
Mine: `elevator_draft.mp4`, generation `0701442b`, 45-credit draft

## Measured

|  | Original | Mine |
|---|---|---|
| Duration / fps | 12.125s · 24 | 15.042s · 24 |
| Resolution | 1080×1920 | 480×854 (draft) |
| Hard scene cuts | **0** | **0** |
| Looks | 3 | 6 |
| Seconds per look | 4.04 | 2.09 |
| Final look held | 4.6s (38% of film) | 3.6s (24%) |
| Brightness-centroid travel | 0.126 | 0.211 |
| Mean centroid delta / 0.125s | 0.0053 | 0.0141 |
| Max centroid delta | 0.0275 | **0.1732** |
| Frames jumping > 0.03 | **0** | **17** |
| Mean-luminance range | 47 – 94 | 38 – 164 |

Both films hide every outfit change successfully — that mechanism is solved and
should not be touched. Everything below is about everything else.

## Two things I reported wrongly before this review

1. I said the end card didn't render. **It did** — "PICK YOUR COLOUR." over a
   white SHOP NOW button, well set, at 13.5–15s. I had sampled only 13.0s, where
   the heroine occludes it.
2. I implied the draft was too static next to the original's travel. The
   measurement says the reverse: the original is the steady one (zero jumps
   above 0.03 across its whole runtime), and mine lurches 17 times.

## What the original actually does

- The camera is locked to the **building**, not the cabin. The cabin is nearly
  stationary in frame; what changes is the landing seen past the doorway.
- The cabin is visible in **every single frame** — steel or travertine jambs,
  a lit ceiling strip, side walls. It is the container that makes three outfits
  read as one continuous ride.
- One warm exposure throughout. Landings tint the surround; they never relight
  the heroine, and they never become the floor she stands on.
- Posture is real: contrapposto, weight on one leg, feet apart, a hand on the
  bag strap, sunglasses in look 1 and clear glasses in look 3.
- The offer block is on screen from frame 1 to the last frame — 12 straight
  seconds, bottom-left, never moving.
- Typography: heavy condensed grotesque, all caps, white, with the offer in
  **#D3ED66** lime. A tiny tracked label sits above the hero lines.
- It ends with her walking out of the cabin to screen-left while a second block,
  "PICK YOUR COLOR. / SHOP NOW", appears mid-right clear of her path.

## What the draft got right

Six looks on six real colourways with no repeat; the same woman throughout;
every landing legible and correctly matched to its look; footwear changing with
each look including the heeled sandals that make the SKIMS look read as street;
the hidden cuts clean; the exit walk correct; and the end card rendered legibly
without being asked twice.

## Defects, ranked

### 1. Camera instability — 17 jumps vs the original's 0
Worst at **t=7.38s (Δ0.173)** entering the rooftop and **t=5.38s (Δ0.131)**
entering the weights room.
*Cause, in my prompt:* two instructions that cannot both hold — "all foreground
architecture travels UPWARD at one constant speed" and "one camera, rigidly
mounted to the cabin frame … it travels with the cabin". The model resolved the
contradiction by moving the whole frame.
*Fix:* drop the travelling-architecture conceit. Lock the camera to the
building; the cabin sits still in frame; only what is visible past the doorway
changes. Keep the slab occlusions as the masking device, nothing more.

### 2. The cabin disappears in four of six looks
Looks 2, 4, 5 and 6 lose it; look 6 is a plain white room with no elevator at
all. Without the container the film stops being one ride and becomes six
unrelated photos.
*Fix:* state once that the steel doorway jambs, the lit ceiling strip and the
cabin side walls are visible in every frame, and that each landing is only ever
seen **past** the doorway — never underfoot.

### 3. Exposure discontinuity
Luminance swings 38 → 164 against the original's tight 47 – 94; the film
flickers dark-bright-dark between looks.
*Fix:* one warm cabin key as the constant bed, stated as the thing that does not
change, with landings allowed to tint only the surround.

### 4. Mannequin posture
Arms straight down, feet together, square to camera in most looks — product-
photo posture where the original has a person standing.
*Fix:* direct the body physically rather than by adjective: feet about 20 cm
apart, weight named on a named leg, one hand given an actual job.

### 5. Pacing
2.09s per look against the original's 4.04. The original spends 38% of its
runtime on the final look, which is where the CTA lands and where the viewer
finally settles.
*Fix:* either drop to four looks at 15s (3.0s each) or hold the final look
longer at the expense of the middle four.

### 6. No offer on screen until 12.6s
The original carries its offer for 100% of its runtime; mine carries it for 16%.
On paid traffic that is a lot of impressions with nothing to act on.
*Fix:* composite a persistent block locally, 0 credits.

### 7. A gym plate carries visible lettering
Against the no-wordmarks rule. Partly a 480p artefact; add a negative.

## The one thing that must NOT be copied

**The original's graphics placement.** Its block sits bottom-left and covers the
lower third of frame — on the source that buries the model's legs entirely, which
costs a jersey ad nothing because the product is on the torso.

For a legging ad the lower two-thirds **is** the product. Copying that placement
would hide the thing being sold in every frame of the film.

Take the original's *persistence* and its *typography*; reject its placement. The
offer block has to sit high, or narrow against one edge, with the legs clear from
hip to ankle.

## Graphics spec to build

- Face: **Arial Narrow Bold** (`ARIALNB.TTF`) — the closest condensed grotesque
  on this machine. Impact is the only other condensed face installed and is too
  heavy-footed.
- Offer colour: **#D3ED66**.
- Persistent block, top-left, legs clear: tiny tracked label, two hero lines,
  small lead-in, offer line in lime.
- Copy, from the landing page's own language:
  `ONE LEGGING. EVERY COLOUR.` / `SHOP NOW & GET` / `BUY 1, GET 1 FREE →`
- End card from 12.6s, mid-right, clear of her exit path:
  `PICK YOUR COLOUR.` over a solid white `SHOP NOW` button.
  The model already renders this one itself — composite only if the full render
  drops it.

## Cost, measured

Draft at 15s: **45 credits**. Full render at 1080p/15s: **240 credits** — not the
180 I first quoted, which I had scaled from a 13s render's 168. It does not
scale that way; price the 15s full render at 240. Six nano_banana_2 look sheets:
12. Graphics compositing: free.
