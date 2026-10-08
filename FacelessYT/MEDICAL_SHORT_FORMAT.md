# Medical-Explainer Short — Reverse-Engineered Format Spec

Source: `How body burns fat !` — Apollo Spectra Hospitals, YouTube Shorts `eyVHZnQMXh4`
Published 2024-09-08. **9.79M views / 463,357 likes / 1.2K comments.**
Measured 2026-08-02 from the downloaded master + YouTube's public retention graph.

---

## 1. Measured specs (not estimated — pulled from the file)

| Property | Value |
|---|---|
| Master resolution | **2160 × 3840** (4K vertical, 9:16) |
| Frame rate | 30 fps |
| Duration | 50.3 s |
| Shot count | **25 shots / 24 cuts** |
| Avg shot length | 2.0 s |
| **Cuts, first 19.8 s** | 17 shots → **1.16 s/shot** |
| **Cuts, last 30.5 s** | 9 shots → **3.4 s/shot** |
| Audio | Continuous bed — `silencedetect -32dB/0.25s` found **zero** gaps, so music/ambience runs under the whole VO |
| VO | AI/TTS narrator, ~150 wpm, 118 words total |
| Captions | **One word at a time**, centered, ~60% down frame, white bold geometric sans + dark drop shadow |
| End card | Instagram follow card composited over the final shot, ~48–50.3 s |

### Why 4K vertical matters
A 2160×3840 master is the signature of **rendered/animated source**, not filmed footage.
3D medical animation renders at any resolution for free. Uploading 4K also gets YouTube to
serve the higher-bitrate VP9/AV1 ladder — the video looks visibly cleaner in-feed than a
1080p competitor. This is a free quality edge. **Always master at 2160×3840.**

---

## 2. Shot map (cut times in seconds)

Cuts at: `0, 2.4, 2.97, 4.33, 6.4, 7.13, 9.07, 9.7, 10.43, 11.83, 12.33, 15.23, 15.93,
16.77, 16.8, 19.0, 19.8, 22.87, 24.93, 28.7, 32.17, 35.13, 39.17, 40.97, 44.57, [50.3]`

| # | t | Content | Asset class |
|---|---|---|---|
| 1 | 0.0 | **HOOK** — 3D posterior female anatomy, muscle exposed, bright yellow subcutaneous fat over glutes/hips/thighs, black bg | 3D medical anim |
| 2–3 | 2.4 | Runner on beach, low-angle legs, golden hour | Live-action stock |
| 4 | 4.3 | Sweating woman in gym, close-up face | Live-action stock |
| 5–6 | 6.4 | 3D anterior female anatomy, yellow fat layer, white bg | 3D medical anim |
| 7 | 9.1 | Extreme close-up skin surface / sweat pores | Macro stock |
| 8–10 | 9.7 | 3D torso cutaway — fatty liver, visceral fat | 3D medical anim |
| 11–12 | 12.3 | 3D skeleton/muscle figure at squat rack, two lifts | 3D anim |
| 13 | 15.9 | Artery cross-section, yellow plaque | 3D medical anim |
| 14 | 16.8 | Molecular/ATP particles, teal bokeh | Abstract 3D |
| 15–16 | 19.0 | Subcutaneous fat cells under skin cross-section | 3D medical anim |
| 17–18 | 22.9 | Lungs + trachea, red highlight, CO₂ exchange | 3D medical anim |
| 19 | 28.7 | Alveoli close-up, capillary network | 3D medical anim |
| 20–21 | 32.2 | Lungs in ribcage, diaphragm, vascular tree | 3D medical anim |
| 22 | 35.1 | Open mouth / tongue / airway | 3D medical anim |
| 23–24 | 39.2 | Stomach and esophagus interior, peristalsis | 3D medical anim |
| 25 | 44.6 | Ribcage → intestines → liver highlight, then **lean male torso + IG follow card** | 3D anim + overlay |

Roughly **80% of runtime is 3D medical animation.** Two live-action stock clips and one
macro clip carry the "human/relatable" beats early. That ratio is the format.

---

## 3. Why it got 9.8M views

**Like rate is 4.73%** (463K / 9.79M). Anything above ~2% is a strong Short. This did not
go viral on distribution luck — the creative earns it.

### 3.1 The hook is a body, not a diagram
Frame 1 is a human silhouette with the skin removed and the fat rendered in aggressive
yellow. It is simultaneously:
- **Recognizable in <200 ms** — you know it's a body and you know where the fat is.
- **Mildly transgressive** — flayed anatomy triggers a threat/curiosity response you can't
  scroll past cleanly.
- **Self-referential** — it's the viewer's own hips and thighs. Every viewer maps onto it.

YouTube's most-replayed graph confirms the payoff: intensity **1.0 at 0.0–0.5 s**, decaying
to 0.745 → 0.502 → 0.397 → 0.300. The steep, clean decay from a 1.0 peak is what a working
hook looks like — nobody bails *before* the hook lands.

### 3.2 Line 2 is an explicit retention command
> "**be sure to watch this video to the end**"

Said at 0:02, before any content. Crude, and it works — it converts a scroll decision into
a completion goal. Shorts ranking is completion-weighted, so this single line is
disproportionately valuable.

### 3.3 It picks a fight with a belief the viewer holds
> "most people **falsely believe** that sweating leads to burning fat… in reality sweating
> only expels **water**"

This is a **myth-correction** structure, and it's the strongest format in health content:
1. Names a belief the viewer probably holds → self-recognition.
2. Declares it wrong → mild status threat, must resolve.
3. Promises the real mechanism → open loop that only closes at the end.

Note it also creates the comment war that drove 1.2K comments — the "breathing and fasting"
claim is oversimplified enough that people argue, and argument is engagement.

### 3.4 Cut density is front-loaded — measured, deliberate
**1.16 s/shot for the first 20 seconds, then 3.4 s/shot.** Nearly 3× slower.
Drop-off is steepest in the first 20 s, so that's where the visual novelty is spent. Once
the viewer is committed, cutting relaxes and the anatomy shots are allowed to breathe.
Most amateur edits cut at a *constant* rate and lose people at 0:08.

### 3.5 One-word captions
Sound-off legibility, forced eye fixation at frame center, and a rhythmic pulse that reads
as "pace" even during a slow shot. Word-level (not phrase-level) is the choice — it keeps
something changing on every beat.

### 3.6 The end card is the aspirational payoff
Final shot is a **lean, defined male torso** — the "after". The IG follow card sits on it.
The replay graph *rises* through the last 2.5 s (0.101 → 0.196 → 0.279 → 0.353), meaning
people are looping. Ending on the reward instead of a logo card is why.

### 3.7 Channel context — this is a repeatable machine
Same channel, same format: 40.0M (dry fruits), 12.0M (superfoods), 12.0M (turmeric milk),
9.8M (this), 7.4M (sugar), 6.6M (fake jaggery). **Six Shorts over 6M.** The format is the
asset, not any single video.

---

## 4. Recreating it with license-free assets

### 4.1 The honest constraint
The 3D medical animations here are **premium licensed stock** (the house style matches
SciePro / Scientific Animations, sold through Adobe Stock, Shutterstock, iStock). There is
no free library that mirrors that catalogue. Anyone claiming otherwise is pointing you at
something that will get claimed.

**Two legitimate paths.** Path B is the one worth building.

---

### 4.2 Path A — free stock only (fast, ~60% of the look)

Covers the live-action and abstract beats. Will NOT cover organ-level anatomy.

| Source | License | Attribution | Best for |
|---|---|---|---|
| **Pexels Video** | Pexels License | No | Running, gym, sweat, food, lifestyle |
| **Pixabay Video** | Pixabay Content License | No | Cells, molecules, abstract bio loops, particles |
| **Coverr** | Coverr / free | No | Lifestyle, ambient |
| **Mixkit** | Mixkit License | No | Fitness, macro. *No redistribution as stock* |
| **Videvo** | **Mixed — filter first** | Varies | Some medical anim. Filter to Public Domain / CC0 |
| **Mazwai** | CC-BY | Yes | Cinematic b-roll |

Stills:
| Source | License | Attribution |
|---|---|---|
| **Unsplash** | Unsplash License | No |
| **NIH BIOART Source** (`bioart.niaid.nih.gov`) | Free use | **Yes** — and no implied NIH endorsement |
| **NIAID Flickr** | CC BY 2.0 | Yes |
| **NCI Visuals Online** | Mostly US-Gov public domain | Per-item — **check each** |
| **Smithsonian Open Access** | CC0 | No |
| **Wikimedia Commons** | Per-file (CC0 / BY / BY-SA) | Per-file |

⚠️ **CC BY-SA is viral.** If you build on a BY-SA asset, there's a real argument your
finished video is a derivative and must also be BY-SA. For a monetized channel, **avoid
BY-SA entirely.** Prefer CC0 / Pexels / Pixabay / Unsplash.

Still images animate fine — Ken Burns push at 1.03–1.08× over the shot length.
**Reminder: a still fed to ffmpeg needs `-loop 1`** or you get one video frame and full
audio (see `ffmpeg-still-clips-need-loop` memory / DEFECTS).

---

### 4.3 Path B — render your own anatomy in Blender (the actual unlock)

This is the same insight as the FacelessYT vector arm: **the format renders in code for $0.**
Anatomy is no different. Render it yourself and you own the footage outright — no license,
no attribution, no claim risk, no per-clip cost, unlimited shots, native 2160×3840.

**CC0 base meshes — clean, no share-alike:**
| Asset | License | Notes |
|---|---|---|
| **Blender Studio Human Base Meshes** | **CC0** | Male/female base bodies, production quality |
| **MakeHuman** | **CC0 output** | Parametric human generator; exported meshes are CC0 |
| **NIH 3D** (`3d.nih.gov`) | Many **CC0/public domain** | Organs, cells, pathogens — verify per model |

**Higher anatomical fidelity — but share-alike, so use with care:**
| Asset | License | Warning |
|---|---|---|
| **Z-Anatomy** | CC BY-SA 4.0 | Full Blender anatomy atlas. **BY-SA — see warning above** |
| **BodyParts3D / Anatomography** | CC BY-SA 2.1 JP | Z-Anatomy's upstream source. Same issue |

> Use Z-Anatomy to *study* the reference, then build your shots on CC0 base meshes.
> That keeps your output unencumbered.

**Recreating the hook shot specifically:**
1. CC0 base mesh, posterior view, arms slightly abducted.
2. Muscle layer: deep red, subsurface scattering, fine directional striation on the normal map.
3. Fat layer: duplicate the mesh over glutes/hips/thighs, offset ~15 mm, **saturated yellow**,
   heavy bump for the lobular popcorn texture. That yellow is the whole hook — do not tone it down.
4. Pure black background, single key light + rim.
5. Render 2160×3840, very slow orbit (~2°/s). Even 2 s of near-stillness reads as premium.

Blender is GPL, but **your renders are yours** — GPL binds the software, not the output.

---

### 4.4 Voice, music, captions — all free, all already built here

| Layer | Tool | Cost | Status |
|---|---|---|---|
| VO | **edge-tts** | $0 | `engine/voice_edge.py` ✅ |
| Music bed | Pixabay Music / YouTube Audio Library / Uppbeat free | $0 | `engine/music.py` ✅ |
| Word captions | ffmpeg drawtext / ASS | $0 | caption logic in `engine/assemble.py` ✅ |
| Assembly | ffmpeg | $0 | `engine/remux.py`, `engine/assemble.py` ✅ |

**The existing FacelessYT engine already does 90% of this.** What's missing is a
`scenes_medical.py` producing 3D-render or stock-clip shot lists instead of SVG stickman
scenes — everything downstream (voice → caption → mux) is unchanged.

Caption spec to match:
- One word per cue, timed off edge-tts word boundaries (already emitted by `voice_edge.py`).
- Centered, baseline ~60% of frame height → **y ≈ 1150 at 1080×1920**, y ≈ 2300 at 4K.
- Bold geometric sans (Poppins Bold / Montserrat Bold), cap height ~4% of frame height
  → ~80 px at 1080×1920.
- White fill, dark drop shadow ~3 px offset for legibility over bright anatomy.
- Watch the caption/artwork collision rule already fixed once at y=1028 for the stick format.

---

## 5. Build checklist

- [ ] Script: 110–120 words, 45–52 s at ~150 wpm
- [ ] Line 1 = the question. Line 2 = "watch to the end". Line 3 = the myth being killed.
- [ ] Hook shot must be a **body**, yellow fat visible, black bg, ready by frame 1 — no fade-in
- [ ] First 20 s: cut every **~1.2 s**
- [ ] After 20 s: cut every **~3.4 s**
- [ ] One-word captions, y ≈ 60% frame height
- [ ] Continuous music bed under the entire VO (no dead air between sentences)
- [ ] End on the aspirational body + follow card, not a logo
- [ ] Master 2160×3840 @ 30 fps
- [ ] `-loop 1` on every still-image clip
- [ ] Log the license + source URL of every asset in a per-video `SOURCES.md`

## 6. Compliance notes

- **Medical claims.** "Breathing and fasting are the two most effective methods" is a
  simplification the original gets away with as a hospital brand. A non-clinical channel
  making the same claim carries more risk. Keep to the uncontested mechanism (fat oxidizes
  to CO₂ + H₂O, exhaled via the lungs) and skip the prescriptive ranking.
- **Attribution file.** Keep `SOURCES.md` per video even for no-attribution licenses. It's
  the only defense if a claim lands months later.
- **Never** use a BY-SA asset in a monetized video without accepting share-alike on the video.
