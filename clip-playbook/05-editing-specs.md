# Editing & Technical Specs

---

## One encode, three platforms

```
1080 × 1920  ·  9:16  ·  H.264 High  ·  MP4  ·  yuv420p
30 fps (60 if the source is 60)  ·  CRF ~18 / 12–16 Mbps VBR
AAC-LC  48 kHz  stereo  192 kbps
-movflags +faststart      # moov atom at the front
```

ffmpeg:

```bash
ffmpeg -i in.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18 -c:a aac -b:a 192k -movflags +faststart out.mp4
```

This clears all three simultaneously: TikTok's API floor (min 360px, max 4096px, 23–60fps,
≤4GB), Meta's ceiling (max 1920 horizontal px, VBR ≤25 Mbps, ≤300MB), and YouTube Shorts
(max 1080p).

---

## 🚨 Safe zones — where text is allowed to live

Platform UI covers the frame. Text outside this box gets hidden behind captions, buttons and
the progress bar.

### Standard safe box

| Edge | Margin | Absolute (1080×1920) |
|---|---|---|
| Top | 288 px | text starts at y ≥ 288 |
| Bottom | 672 px | text ends at y ≤ 1248 |
| Left | 65 px | x ≥ 65 |
| Right | 194 px | x ≤ 886 |

→ **821 × 960 px, anchored at (65, 288)**

### Paranoid box — use this one

Survives a 4-line TikTok caption plus the CTA row:

| Edge | Margin |
|---|---|
| Top | 288 px |
| Bottom | 864 px |
| Left | 119 px |
| Right | 238 px |

→ **723 × 768 px, anchored at (119, 288)**

**Use the paranoid box.** Your caption formula — subject + all-caps verb + object + 2 emoji +
2–4 hashtags + @mention — regularly runs 3–4 lines, and TikTok displays a **maximum of 4 lines**
of caption over the video.

> **Sourcing honesty:** Meta is the only one of the three that publishes safe-zone percentages
> as text — those are verified. TikTok's and YouTube's pixel values are the ad-ops consensus
> and should be treated as good estimates, not published constants. The paranoid box exists
> precisely because of that uncertainty.

---

## The craft — what separates 4.1M from 10.2K

### The stranger test — apply before you edit
> **Can someone who has never heard of this streamer feel something within one sentence?**

If no, **don't edit it** — editing cannot raise the ceiling on a clip whose premise requires
context the viewer doesn't have. A 200× gap inside an 11-minute posting window is not an
editing-quality gap; it's an *addressable-audience* gap. The boxing-talk clips were capped at
the boxing-aware audience (~10–22K, which looks like that account's baseline follower delivery).
The emotional clips were legible to anyone, so they escaped into the general feed.

### Hook — the first 1–2 seconds
- **Text hook on screen from frame 1.** Not a title card that delays the content — an overlay
  *on* the action.
- The hook restates the caption's stakes. Redundancy is correct here: many viewers read one or
  the other, not both.
- **Never open on a logo, an intro, or a slow zoom.**

### Cut points differ by streamer
- **N3on** — pays off on the **shock frame**. Cut tight to the moment of impact.
- **Lacy** — pays off on the **reaction frame**. Hold on the *listener's* face, not the speaker's.

That distinction comes straight from the measured data: the 2M-view clip is captioned "Ryan
Garcia was SPEECHLESS" — the reaction *was* the content.

### Captions
- **Burned-in, word-level synced**, inside the paranoid box
- Most viewers watch muted — captions are not optional
- **Your own styled captions, not auto-subs.** TikTok names *"simply adding subtitles based
  entirely on the original audio"* as unoriginal. Same work, different originality signal.

### Music
Mirror the measured pattern:
- **Emotional clips** → soft piano bed under the dialogue. The account uses Emile Mosseri's
  *Jacob and the Stone* on two of its four biggest posts.
- **Funny / shocking clips** → raw original audio, no bed.
- **Upload as your own sound where you can** — ~half of @atomlightningyt's posts use
  "AtomLightning's original sound." That's a free originality signal.

### Length
- **15–34 seconds** for reaction and streamer moments — completion rate drives distribution
- Up to 60s only if the clip genuinely needs a story
- **End on the reaction, not after it.** The most common avoidable mistake is 2 extra seconds
  of dead air after the payoff.

---

## Hard rules

- ❌ **No other platform's watermark, ever.** TikTok names this explicitly as unoriginal — a
  Twitch or Kick watermark is a self-inflicted reach penalty. Crop or cover it.
- ❌ No unedited straight re-uploads
- ❌ No "splicing clips together" with nothing added — named verbatim by TikTok
- ✅ New in-point and out-point on every clip
- ✅ Your own caption styling and hook overlay
- ✅ On **YouTube specifically**: add spoken commentary where you can. That's what moves a Short
  from the "not allowed" column into YouTube's explicitly allowed *"edited footage from other
  creators where you add a storyline and commentary."*

---

## A note on the sources for this file

The open web in 2026 has almost no genuine clipper teardowns indexed. Searching for clip
technique returns a layer that is ~90% AI-generated marketing content from clipping-tool
vendors, asserting confident numbers ("75% completion threshold," "clips under 15s get 4.6×
more views") **with no methodology, no sample size, and no citation.** None of that is used here.

What survived: TikTok's own advertiser and API documentation, Meta's published safe-zone
percentages, YouTube's policy pages, and the 16-video sample I measured directly. Where a number
is consensus rather than published, this file says so.
