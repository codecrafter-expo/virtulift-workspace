# @johnmalek — Text Overlay Meme batch #1

10 finished videos in `videos/`, format-matched to the reference in your style
Drive folder. Every file is 1080×1920, 30fps, H.264 + AAC, watermarked
`@johnmalek`, 8.5–14.5s long.

---

## Format spec (measured, not guessed)

I pulled `M1.mp4` from your style folder and measured it rather than eyeballing it:

| Property | Reference `M1.mp4` | These 10 |
|---|---|---|
| Canvas | 1080×1920, 30fps | identical |
| Footage band | 1080×1080 square, rows **420–1499** (420px black bars) | identical, verified per video |
| Caption | white Arial/Helvetica-family bold, centred, ~62px, soft dark shadow, centre at y≈987 | identical |
| Prop card | white gauge graphic, low-left of band (~375×255 at x95/y1180) | reproducible at any value |
| Length | 12.7s | 8.5–14.5s |
| Structure | A/B comparison — setup, then payoff montage under one caption | same |

`pipeline/verify_all.py` re-checks resolution, fps, audio, duration and band
geometry at four points in every video. Current run: **10/10 correct.**

> One caveat on that script: `04_sphere` reports a 1–2px band offset. That is a
> false positive — the Sphere footage is near-black at its top edge, so the
> luma-threshold detector misses the first two rows. I verified pixel-by-pixel:
> row 419 = luma 4 (canvas), row 420 = luma 23 (footage), row 1499 = footage,
> row 1500 = canvas. The geometry is exact.

---

## The 10 videos, with captions

Captions are written to invite comments — comments move reach harder than likes.

**01_sunday_reset** — "Sunday scaries" → "Sunday in Medellín" *(cortisol gauge)*
> Cortisol went to zero 🇨🇴 where should I go next?
> `#medellin #colombia #sundayreset #cortisol #travel #fyp`

**02_staying_in** — "Me at 9pm" → "Me at 1am"
> Every single time 😭 tag the friend who does this to you
> `#vegas #nightout #relatable #bros #fyp`

**03_bro_vs_her** — "Her: we need to talk" → "Bro: I got bottles" *(cortisol gauge)*
> Only one of these raises your cortisol and it's not bro 😤
> `#bros #cortisol #relatable #vegas #fyp`

**04_sphere** — "The Sphere in person"
> No video does it justice. Have you been yet?
> `#sphere #lasvegas #vegas #sphereexperience #fyp`

**05_told_my_mom** — "What I told my mom" → "What I actually did"
> Mom if you're seeing this I was asleep by 10 🙏
> `#vegas #whathappensinvegas #relatable #fyp #foryou`

**06_ufc_seats** — "Bro: the seats are mid" → "The seats:"
> Bro fumbled that description 😭 UFC from the floor is different
> `#ufc #mma #vegas #octagon #fyp`

**07_ringside** — "I got us decent seats" → "Decent seats:"
> Ryan Garcia three rows back. Bro owes me for life.
> `#ryangarcia #boxing #ringside #kingryan #fyp`

**08_business_class** — "Me booking the 6am flight" → "Bro upgrading us"
> I saved $80. Bro saved the whole trip 💀 who's the better travel partner?
> `#businessclass #travel #japan #flightupgrade #fyp`

**09_thai_food** — "$18 Thai food in America" → "$6 Thai food in Thailand"
> Six dollars. I'm never eating at home again 🇹🇭
> `#thailand #bangkok #thaifood #foodie #travel #fyp`

**10_my_monday** — "Everyone else on Monday" → "Me on Monday" *(cortisol gauge)*
> Left the 9–5 and my cortisol never recovered (it went down)
> `#monday #medellin #remotework #cortisol #fyp`

---

## Add trending audio in-app — do not skip this

Each video keeps its natural location audio. **Add the trending sound in the
TikTok/Reels editor at post time**, don't ask me to burn one in. Two reasons:
attaching a sound natively puts you in that sound's discovery feed, which a baked-in
track does not; and it keeps you clear of copyright claims on a monetising page.
Pick a sound trending that day and set the original audio to ~0–20%.

---

## Posting plan against the campaign doc

The doc says text-overlay memes are capped at **50% of output**, with an explicit
exception: *"on newer pages up until the first payout you can run only text overlay
to get traction."*

Your ask was for everything in meme format, and the doc's new-page exception covers
that — so batch #1 is 100% text overlay by design. Two phases:

**Phase 1 — until first payout.** 100% text overlay. Post 2–3/day; this batch is
roughly 4 days. Lead with `04_sphere`, `07_ringside`, `06_ufc_seats` — spectacle
footage travels furthest cold. Hold `03` and `05` for when the page has a pulse;
they reward an audience that already knows you.

**Phase 2 — after first payout.** Text overlay drops to ≤50%. The other half has to
be talking head (`malektalks`) or giveaway (`winwithmalek`). That's what the Opus
project below is for.

At 2–3 posts/day you'll burn this batch in under a week. Re-run the pipeline for
more — I only used **119 of 2,259** source files, and none of the vlog folders.

---

## OpusClip — giveaway / talking-head pillar

Straight answer on Opus: it cannot produce this meme format. Opus outputs
full-bleed 9:16 with karaoke captions driven by the transcript; this format needs a
square-in-9:16 canvas, static custom text, a composited prop card and replaced
audio. None of those are Opus features. So the 10 memes were rendered with ffmpeg
to the measured spec, and Opus is pointed at the job it's genuinely best at —
mining your long-form vlogs for talking-head and giveaway clips.

Submitted: **"Surprising Sandwich Workers With $1,000 Tip"** (26 min)
- project `P30728161NM6` → https://clip.opus.pro/clip/P30728161NM6
- ~26 of your 793 remaining monthly credits — still processing at handoff

**Check the clip-length setting before you trust the output.** You already ran this
exact video twice on 26 Jul (`P3072623PgHl`, `P3072622xdgF`). Both say COMPLETE, but
each returned a **single 1581-second item** — the whole vlog with captions burned on,
not short clips. So neither run actually produced anything postable, which is easy to
miss from a green "complete" badge. If `P30728161NM6` comes back the same shape, set
an explicit clip duration (e.g. 15–60s) in the Opus project settings and re-run;
the API submission alone doesn't appear to force short-form segmentation.

The one useful artifact from those earlier runs is the auto-written copy on
`P3072622xdgF` (hook score 8, trend score 7) — reusable as a caption starting point:
> $5000 Giveaway, Korean Food & Porto's! Unexpected Encounters
> `#Giveaway #KoreanFood #Portos #FoodVlog #LAFood #StreetFood #Foodie #Vlog`

Five more long-form vlogs are on the channel (21–31 min each) if you want the whole
giveaway pillar queued:

| Duration | Title |
|---|---|
| 31.5m | I Gave Away $2,000 at the Worst Casino in Vegas |
| 26.4m | Surprising Sandwich Workers With $1,000 Tip *(submitted)* |
| 26.4m | Surprising Boba Shops With $1,000 Tip |
| 23.1m | Surprising Las Vegas Street Performers With $1,000 |
| 21.9m | I Tipped Boba Shops $1,000 |
| 20.9m | I Tried to Survive a Mayweather Workout |

---

## Re-running the pipeline

```bash
cd pipeline
python manifest.py     # index the source Drive folder (2,259 files)
python fetch.py        # bounded download: 350MB/file cap, 5GB total, round-robin
python sheets.py       # contact sheets in the real square crop, stable CLIP IDs
python build_spec.py   # concepts -> validated spec.json
python render.py spec.json
python verify_all.py   # geometry/duration/audio check
```

Edit the `CONCEPTS` table in `build_spec.py` to add videos — reference clips by the
CLIP ID burned into the contact sheets, so what you reviewed is what renders. The
build refuses copy over 26 characters (it would wrap to two lines, which the
reference never does) and refuses cut points past a clip's real duration.

`gauge.py` regenerates the gauge prop at any value:
```bash
python gauge.py "CORTISOL" 0.9 props/cortisol_high.png
```

### Two things worth knowing about the source footage

- **Folder names lie.** "Spa B Roll" contains living rooms and 3-minute talking
  clips; "Beach B Roll" is a restaurant. Always review the contact sheet, never
  trust the folder.
- **Handheld iPhone takes pan off the subject after ~1.5s.** Several of my first
  cuts landed on empty rooms. Keep A-side cuts near the head of the clip and check
  the frame before committing.

### Footage I deliberately left out

Some Colombia and Vegas club clips are close-range shots centred on women's bodies.
I left them out — the women are identifiable and didn't sign up to be meme content,
and that footage risks a sexual-content limit on a page whose whole purpose is
reach and monetisation. Also excluded: anything 640×352 or lower (mushy upscaled to
1080), anything averaging under ~30 luma (unreadable at thumbnail size), and clips
with burned-in text like the "Saturday" overlay that would collide with the caption.
