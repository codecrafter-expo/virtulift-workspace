# How the pack images are made — the whole logic, traced

Reconstructed 2026-11-11 from the source files and the original chat transcripts, so a new pack can
be made without re-deriving any of it.

The page these images belong to:
<https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs>

---

## 1. Where everything lives

**The chat that created it** — one session, not several:

| | |
|---|---|
| session id | `371bc74f-0688-460b-8e4c-5a102be6bed3` |
| transcript | `C:\Users\keita\.claude\projects\C--Users-keita-OneDrive-Desktop\371bc74f-0688-460b-8e4c-5a102be6bed3.jsonl` (69 MB, 9,675 lines) |
| span | 2026-10-05 23:48 → 2026-10-12 12:31 UTC, 45 of your turns, 3 context compactions |
| opened with | *"please make sure to study and fully understand how the Quantity Section has been built out: trueclassictees.com/products/black-triblend-long-sleeve … for singles, 3-pack and 6-pack … how the images and color are chosen"* |

Nine other transcripts mention the kit in passing (cart-simplify `5a9f5c98`, `ae7ab6db`;
quantity-break `f46aa72a`; ad-copy `0de70ecd`; GitHub setup `904324b8`; and four short sessions that
only recalled the memory note). **None of them authored anything.** All image work is in `371bc74f`.

The four turns that produced the image pipeline:

| turn | time (UTC) | what you asked | what it produced |
|---|---|---|---|
| **#8** | 10-06 03:05 | *"please create a prompt so that I can properly recreate the correct images needed for the … packs hero images similar to what true classic does … and then look at what's being done for my site and write prompt so I can create similar hero images as true classic but for leggings"* | `PACK-HERO-IMAGE-PROMPTS.md` — the study + the prompt pack |
| **#9** | 10-06 03:22 | *"note create it as a zip file I can run in chatgpt using claude chrome extension"* | `celeste-pack-hero-kit/` + `celeste-pack-hero-kit.zip` |
| **#23** | 10-06 15:33 | *"for the images that need to be regenerated, please provide zip file that I can put into claude chrome extension and run with chatgpt"* | phases 3–5 (`phase3_jobs.json` … `phase5_jobs.json`) |
| **#36** | 10-08 12:12 | *"come up with detailed workflow to recreate this entire process with any product/url that I provide … writing the zip files with reference that I can put into chatgpt"* | `PACK-PAGE-WORKFLOW.md` + `config/pages/*.json` + `tools/make_kit_zip.py` |

**The two folders.** They are separate on purpose: one makes pixels, the other puts them on the store.

```
Desktop\celeste-pack-hero-kit\      ← the image factory (tracked in the Desktop repo)
  START-HERE.md                     you read this
  RUNBOOK-FOR-CLAUDE.md             the agent reads this — the operating procedure
  P3- / P4- / P5- / PLUS-START-HERE.md   per-phase versions of the same
  docs/WHY-AND-HOW.md               the True Classic study (= PACK-HERO-IMAGE-PROMPTS.md)
  jobs.json                         phase 1+2: 7 chats, 42 jobs  ← the spec
  phase3_jobs.json phase4_jobs.json phase5_jobs.json retry.json plus_jobs.json
  prompts/                          111 .txt files — every message, already written out
  refs/celeste/<product>/           your own photos: __front / __swatch / __ghost per colour
  refs/celeste/_style-anchors/      the product-only ghost shots ChatGPT copies the garment from
  refs/true-classic/                TC's pack photos — layout, background and light ONLY
  helpers/chatgpt-helpers.js        in-page: waits for the render, grabs it, saves it by name
  tools/                            make_kit_zip, fit_to_site, make_tiles, contact_sheet, …
  outputs/raw → final → tiles + gallery
  dist/                             the zips you hand to ChatGPT

Desktop\celeste-qty-break\          ← the storefront side (tracked)
  PACK-HERO-IMAGE-PROMPTS.md        the original study, turn #8
  PACK-PAGE-WORKFLOW.md             the any-product runbook, turn #36
  config/pages/straight-pack.json   the page contract — the live page
  config/pages/plus-pack.json       the 1X–4X twin, measured, not built
  hero-refs/                        the reference photos as first downloaded
  theme/snippets/clx-pack.liquid    where the finished images get wired in
  tools/upload_pack_assets.py       uploads them as theme assets
```

---

## 2. The one idea the whole thing rests on

True Classic was measured, not guessed — 11 pack tiles, the Custom Pack tile, 5 bottoms packs:

- Every curated pack is **its own product with ONE hero photo**. That photo is the tile *and* gallery
  image 1.
- Each garment is an **invisible-mannequin ("ghost") front view** — the *same* garment repeated, only
  the colour changing.
- They sit in a **diagonal cascade in listing order**: colour 1 back-left and highest, each next one
  stepping right and down in front, the last fully visible front-right. "Black, Navy, Carbon" means
  black at the back.
- **Pants spread wider than shirts** — their chino 3-pack is the leggings analogue, and it overlaps
  far less than their shirt packs. That is the geometry this kit copies.
- Background **flat #E8E8E8** on older tiles, warmer **#DEDDDB** on the newest. No text, no props.
- **There is no image per custom combination.** The Custom Pack tile is one generic folded-stack-in-a-
  poly-bag photo; the builder's slots just show single-colour photos.

So the pipeline is: **one generation per pack, not per colour combination** — and the *set* of packs
is deliberately small (6 three-packs + 5 six-packs + 1 custom tile per product) because that is what
TC ships.

---

## 3. The data flow, end to end

```
your product photos ──► refs/celeste/<product>/<colour>__front|__swatch|__ghost
                              │
   measured hex (sampled off the photo, never off the swatch table)
                              │
                              ▼
       jobs.json  ─ chats[] ─► prompts/<CHAT>__00-setup.txt   (the style contract)
                  └─ jobs[]  ─► prompts/<JOB>.txt             (one pack = one message)
                              │
          tools/make_kit_zip.py  (resolves every path, refuses on a dangling ref)
                              ▼
                        dist/<kit>.zip
                              │
          Claude in Chrome drives YOUR ChatGPT, chat by chat, one image per message
                              ▼
                 outputs/raw/celeste-<product>-<pack>.png      (1024 x 1536, 2:3)
                              │
          tools/fit_to_site.py   crop-only to 2414:2800 → ~1024 x 1188
                              ▼
                 outputs/final/   ──► tools/make_tiles.py  ──► outputs/tiles/   600 x 696 JPEG q86
                                 └─► gallery heroes        ──► outputs/gallery/ 1024 x 1188
                              │
          celeste-qty-break/tools/upload_pack_assets.py <theme_id> --gallery --write
                              ▼
          theme assets  clx-pack-us-3pack-top-seller.jpg  +  clx-pack-us-hero-3pack-top-seller.jpg
                              │
          wired in theme/snippets/clx-pack.liquid, lines ~397–426
                              ▼
                        the live pack page
```

**Naming is the join.** Nothing is matched by hand at any step:

```
job id        US-3PACK-01
prompt        prompts/US-3PACK-01.txt
raw           outputs/raw/celeste-ultrasculpt-3pack-top-seller.png
final         outputs/final/celeste-ultrasculpt-3pack-top-seller.png
tile          outputs/tiles/clx-pack-us-3pack-top-seller.jpg
hero          outputs/gallery/clx-pack-us-hero-3pack-top-seller.jpg
preset        {"colours": ["Black","Mood Indigo","Hot Fudge"], "badge": "Top Seller",
               "image": clx-pack-us-3pack-top-seller.jpg,
               "hero":  clx-pack-us-hero-3pack-top-seller.jpg}
```

`make_tiles.py` derives the tile name from the raw name by splitting on the third `-`
(`celeste-ultrasculpt-3pack-top-seller` → `us` + `3pack-top-seller`). Rename a file and the chain
breaks silently.

---

## 4. The prompt format

Two kinds of message, always. This separation is the thing that makes the output consistent.

### 4a. The setup message — one per chat, carries the attachments and the whole style contract

Eight labelled blocks, in this order, every time. From `prompts/US-3PACK__00-setup.txt`:

| block | what it pins down |
|---|---|
| preamble | *"Follow these rules for EVERY image I ask for in this chat only (do not save them to memory). … I will ask for one image per message."* |
| `CELESTE STYLE ANCHORS (attached)` | "copy this presentation and fabric rendering. **Do not copy their colour unless I ask for it.**" |
| `TRUE CLASSIC REFERENCES (attached)` | "use them **ONLY** for layout, background tone, soft even light, the cascade, spacing, margins. **NEVER** copy their garments, colours, labels, text, logo or branding." |
| `PRODUCT` | the garment described in words — wide smooth high-rise waistband at the natural waist, one side pocket per outer thigh (two, both visible from the front), no front seam, skinny taper to the ankle, full length, smooth opaque nylon/elastane, matte-to-satin sheen |
| `PRESENTATION` | front-on, upright, 3-D as if worn by an invisible body; waistband top, legs straight and slightly apart, waistband to ankle visible; **no person, skin, mannequin, hanger, feet, shoes**; every legging the same size, shape and pose — only the colour changes |
| `BACKGROUND` | "seamless, perfectly flat warm light grey **#DEDDDB** … edge to edge. No gradient, no vignette, no floor line, no props." |
| `LIGHT` | soft diffused studio, gentle key from the **upper right**, so each legging drops a faint shadow on the one behind it; clean fabric, no wrinkles or lint |
| `CANVAS` | "portrait 2:3 (1024 x 1536) … about **24% empty background above** and **24% below**, within the **central 85%** of the width. The image will be cropped to 2414 x 2800 and shown in 4:5 frames, so nothing may sit near any edge." |
| `COLOUR` | "**The hex code is a guide; the photo is the truth.** Colours must not drift toward each other or toward the colours of earlier images in this chat." |
| `NEVER` + handshake | no text, logos, labels, size/price tags, watermarks, badges, borders, people, extra garments; "**ONE single image** — never a collage, a grid, or several options"; then *"Reply "Ready" and wait for my first pack."* |

The handshake matters: the run does not send job 1 until ChatGPT has replied `Ready`.

### 4b. The job message — one per pack, short, and nothing but the delta

```
[US-3PACK-01] 3-Pack Top Seller - make ONE single image (not a collage, not a grid, not several options).
Exactly THREE leggings in a staggered diagonal row, like the True Classic pants reference: legging 1
at the back, furthest left and highest; legging 2 in front of it, about 21% of the image width
further right and about 4% of the image height lower; legging 3 at the front, shifted right and down
by the same amount again, fully visible. Each legging is about 27% of the image width wide and covers
only about a quarter of the legging behind it, so the rear leggings stay mostly visible. The whole
group spans about 70% of the image width.
Colours from back (left) to front (right):
1. Black (#000000) - the Celeste style anchor attached at the start of this chat
2. Mood Indigo (#3F4356) - Celeste photo(s) attached in THIS message
3. Hot Fudge (#3A2B28) - Celeste photo(s) attached in THIS message
Background #DEDDDB, flat. Follow every rule from the start of this chat. Exactly three leggings,
nothing else, no text.
```

Six fixed parts: **`[JOB-ID] Pack name`** → **"ONE single image"** → **the geometry, in percentages**
→ **the numbered colour list, back to front** → **per-colour provenance** → **the recall line**.

The provenance suffix is load-bearing and has exactly three forms:

- `- the Celeste style anchor attached at the start of this chat`
- `- Celeste photo(s) attached in THIS message`
- `- Celeste photo(s) attached earlier in this chat`

That is how a colour used twice in one chat costs only one attachment — which is what keeps the run
inside ChatGPT Plus's ~18-attachment-messages-per-day cap.

### 4c. The measured geometry — copy these numbers, don't invent them

| pack | each legging wide | step right | step down | group spans | overlap |
|---|---|---|---|---|---|
| 3-pack | 27% | 21% | 4% | 70% | ~¼ of the one behind |
| 6-pack | 22% | 12% | 3% | 82% | ~½ |
| 10-pack | 14% | 7.5% | 2% | 82% (height 26%→72%) | ~½ |
| Custom Pack | stack = 70% wide, centred, slightly below middle, 28% clear above / 27% below, central 80% of width | | | | |

Six-packs keep the three-pack footprint — the garments shrink and the steps tighten. That is TC's
own behaviour, measured.

### 4d. The Custom Pack tile — a different prompt entirely

`prompts/CUSTOM__00-setup.txt`: folded leggings in crisp rectangles, stacked squarely, inside a
clear slightly-glossy resealable poly bag with soft reflections and a gentle shadow under it. TC
bakes its wordmark and the words "Custom Pack" into the picture; **ours does not** — the headroom
(28% / 27%) exists because the widget lays live text over the photo at 13% and 86% height.
`make_tiles.py` therefore re-crops these two from `outputs/raw/` with the bag top at 22.5%, not from
`fit_to_site.py`'s 17% pack headroom.

---

## 5. Colour: the rule that cost a whole retry round

**Derive every hex by sampling the garment body in your own product photo. Never from the colour
name, and never from `custom.pdp_swatch_hex_map`.**

Phase 1 shipped hexes taken from the swatch table. 24 images rendered, an independent Lab/ΔE check
against Celeste's own photos **passed 19 and failed 5** — and the root cause was the kit's hexes, not
the model. Corrected values are in `jobs.json` (the pre-fix file is kept as
`jobs.before-hexfix.json`); the retry plan is `retry.json` + `RETRY-5-IMAGES.md`.

The plus product was worse — the table is out on **every** colour, by 3.5 to 27.5 ΔE00:

| colour | measured off the photo | the table says | ΔE00 out |
|---|---|---|---|
| Black | `#202020` | `#000000` | 7.3 |
| Dawn Brown | `#736457` | `#5C4033` | 13.4 |
| Iceberg Green | `#919E94` | `#BBD9C9` | 16.2 |
| Evening Red | `#58333B` | `#8B2330` | 13.9 |
| Aura Orange | `#AF222F` (a red) | `#E8743B` (an orange) | — |

Record every measurement in a `MEASURED.json` next to the refs, as
`refs/celeste/plus/MEASURED.json` does. Two known traps: sample **hue separately from lightness**,
because a thigh median is shadow-weighted; and check that adjacent colours in a 6-pack are far
enough apart to read as two colours — plus Carbon and Mood Indigo are 5.4 ΔE00 apart and sit side by
side in The Staple.

---

## 6. How the pack line-up is chosen

TC's slots, your colours. Each pack has a stated role, so a colour swap is the only edit:

| TC slot | the rule | UltraSculpt |
|---|---|---|
| 3-Pack Top Seller | **your actual best sellers by units** | Black, Mood Indigo, Hot Fudge |
| 3-Pack All Black | mono | Black ×3 |
| 3-Pack Core | dark / mid / light neutral | Black, Volcanic Ash, Almond Milk |
| 3-Pack Stealth | black / navy / military green | Black, Carbon, Deep Woodland Green |
| 3-Pack Classic | black / navy / white | Black, Carbon, Almond Milk |
| 3-Pack Earth *(replaces TC's All White)* | Celeste-only earth tones | Hot Fudge, Dawn Brown, Almond Milk |
| 6-Pack The Staple | six different, **dark → light** | Black, Carbon, Mood Indigo, Hot Fudge, Volcanic Ash, Almond Milk |
| 6-Pack Black + light | 3 + 3 | Black ×3, Almond Milk ×3 |
| 6-Pack All Black | mono | Black ×6 |
| 6-Pack Classic | 2 + 2 + 2 | Black ×2, Carbon ×2, Almond Milk ×2 |
| 6-Pack Earth | six earth tones, dark → light | Chocolate Torte, Hot Fudge, Thick Earthy Brown, Dawn Brown, Buckskin, Almond Milk |

Casting rules worth keeping: **Carbon photographs as deep navy**, so it plays TC's Navy. **Almond
Milk** plays TC's White (Scrunch has none, so Blue Flower Gray does). "Top Seller" must be **backed
by sales** — UltraSculpt Black 9 / Mood Indigo 3 / Hot Fudge 2 of 16 units since 2025-10-01; Scrunch
had 3 units total, too few, so it borrows the line-wide sellers.

**The line-up is the page's, not the kit's.** On the plus build the pack line-ups are read out of the
page's own `custom.pack_config`, so the kit always renders what the page actually sells.

---

## 7. Path A vs Path B — and why B won

**Path A (TC's own method):** generate one ghost legging per colourway, then composite the cascade in
a script. Exact background, exact geometry, any future combination free.
**Path B (what shipped):** one generation per whole pack. Faster, no compositor to write, but each
image is independent so background and garment can drift between tiles.

Phase 1 ran **both**: 22 packs + 2 custom tiles via Path B *and* 18 single ghost leggings
(`US-GHOST-*`, `SC-GHOST-*`) which double as the bundle-slot photos and as Path A's building blocks.
The memory note still recommends A for a bigger set — and the plus kit is pure A for its phase 2.

---

## 8. The operating procedure (RUNBOOK-FOR-CLAUDE.md)

The two rules that carry the whole thing:

> **One chat per batch, never mixed.** Long threads poison colour — the model starts copying the
> palette of earlier images instead of the attachment.
> **One image per message.**

Per job: `__CL.mark()` → upload this job's new refs → type the prompt → **click Send by `ref`, never
by coordinate** → *confirm it is actually generating* (Stop button or a progress %), because the Send
click fails silently and leaves the prompt sitting in the composer → `__CL.grab(1)` → poll
`__CL.status()` every ~30 s (the in-page grab keeps waiting even when the tool call times out) → QC →
`__CL.arm(0,'<name>')` + click a neutral spot to save under the final name → update `tracker.csv`.

**QC gate before saving** — exactly `expect_leggings` and nothing else; colours in
`colours_back_to_front` order back-left to front-right; each colour matching its photo (Carbon navy
not grey, the browns distinct); the garment is the Celeste legging (side pockets, smooth front, high
waistband) not a TC shirt or chino; flat warm grey edge to edge; nothing touching an edge and ~¼ of
the height clear top and bottom.

**Retry by naming the defect** — it works first time far more often than "try again". The canonical
six, now stored per job in the newer schema as a `retry` array:

| defect | the line |
|---|---|
| collage | `You returned several pictures in one. I need ONE single image: exactly [N] leggings in one cascade.` |
| wrong count | `That has [X] leggings. Make it again with exactly [N] leggings, nothing else.` |
| text / logo | `Remove every letter, word, label and logo. The image must contain no text at all.` |
| TC garment copied | `You drew a shirt/chino from the True Classic reference. The garment must be the Celeste legging from the style anchors; the True Classic photos are only for layout, background and light.` |
| colour drift | `Legging [k] must be [Colour] ([hex]) like its attached Celeste photo; yours is too [blue/purple/light/warm]. Keep everything else exactly the same and fix that colour.` — if it drifts twice, re-attach that colour's photo |
| background | `The background must be one flat warm light grey #DEDDDB from edge to edge: no gradient, vignette or floor line.` |
| wrong silhouette *(plus)* | `That legging is a slim straight-size shape. It must be the PLUS-SIZE legging in the attached Celeste photo: fuller through the hip and thigh, a wider waistband, the same V seam and two side pockets.` |

At most **2 retries per job**, then mark it `failed` with a one-line reason and move on. **Two colour
drifts in a row means the chat is saturated** — open a new chat, re-send the setup, continue from the
next job.

**Limits and quirks:** ~18 attachment messages/day on Plus (text-only jobs are free; phase 1 needs
19, so it finishes on day two); the extension drops roughly every 20 min and `tabs_context_mcp`
reconnects, but refs must be re-found; clicking a generated image opens a fullscreen editor that
unmounts the chat — press Escape; `browser_batch` times out at ~2 min, the in-page grab does not.

**Never, per the runbook:** touch the store, type a password, reuse your existing ChatGPT
conversations, or print image URLs (the signed query strings trip the transcript's DLP filter).

---

## 9. ChatGPT never writes a single word

Not a letter, number, label or logo — every prompt forbids it and every check rejects it.

**All wording on these pages is drawn afterwards on this machine, in headless Chromium**
(`tools/callout_overlay.py`, `tools/compare_overlay.py`). That is why the live text is sharp and says
exactly what it should. A render that comes back with writing on it is a defect.

Two of the plus product's own photos have text burnt in — a "Flat Tummy Effect" badge and a
Halara-branded feature card. `tools/plus_refs.py` **refuses to export those two**, so they can never
reach ChatGPT as a reference.

---

## 10. Finishing: crop only, never upscale

`tools/fit_to_site.py` — raw → final:

- Your catalogue photos are **2414 x 2800** (ratio 0.862): 202 of 235 on UltraSculpt, 148 of 178 on
  Scrunch. TC's own 4:5 would be narrower — **match yours, not theirs.**
- The theme displays every photo in a **4:5 frame with `object-fit: cover`** (PDP gallery
  `aspect-ratio: 358/448`, cards `4/5`, pack tiles), trimming ~3.6% per side; thumbnails are square.
- So: **pure crop** of plain background off top and bottom to hit 2414:2800 — no resampling, no
  upscaling, no "enhancement". Keep 17% headroom, keep the bottom **15% clear** (the tile's Customize
  bar covers it), keep the garments inside the central 4:5 window plus 2% safety.
- Then every final is downscaled (never up) to the batch's narrowest width, so all pack images share
  pixel dimensions. ~1024 x 1188 from a 1024 x 1536 render. `--exact` would upscale to 2414 x 2800 —
  **off by default, and keep it off:** upscaling looked worse live and resurrected a logo that had
  been removed.
- It **exits 1** and names any image the display crop or the Customize band would cut. Regenerate
  those; don't nudge them.

Then `tools/make_tiles.py` → `outputs/tiles/` at **600 x 696, JPEG q86**, progressive, 4:2:0, sRGB
untagged, ≤120 KB; and `tools/contact_sheet.py` → one sheet with each image's swatches underneath for
the eyeball pass.

For another product, keep the renders in their own folders so the script does not re-crop finished
work: `python tools/fit_to_site.py --raw outputs/plus/raw --final outputs/plus/final`.

---

## 11. Wiring them in

```bash
cd ..\celeste-qty-break
python tools/upload_pack_assets.py <dev_theme_id> --gallery --write
```

Images go on as **theme assets**, not product media — deliberately: no 250-media cap, no colour-alt
substring leak (the theme's colour filter is a substring match on `alt`), product photos untouched,
and dev-first actually works. 30 assets per product under the prefix `clx-pack-us-`.

They are read in `theme/snippets/clx-pack.liquid` (~lines 397–426), one entry per preset:

```liquid
{"colours": ["Black", "Mood Indigo", "Hot Fudge"], "badge": "Top Seller",
 "image": {{ 'clx-pack-us-3pack-top-seller.jpg' | asset_url | json }},
 "hero":  {{ 'clx-pack-us-hero-3pack-top-seller.jpg' | asset_url | json }} },
```

`image` = the tile, `hero` = gallery photo 1 when that pack is selected. A preset with no `hero` falls
back to composing the tile from per-colour photos — which is what the page did before these images
existed, and it reads as "three photos", not a pack.

**Standing order, unchanged:** stage on a dev theme, send the preview URL, wait for the owner. A
commit is a backup and needs no approval; a publish is gated.

---

## 12. Making more packs

### A. More packs for a product the kit already covers

1. **Pick the line-up** and give it a role from §6. Order it **back-left → front-right**, dark → light
   for a Staple-style six.
2. **Check the refs exist** for every colour: `refs/celeste/<product>/<colour>__front.*` and
   `__swatch.*`. If a colour is new, export it and **measure its hex off the garment body** — add it
   to `MEASURED.json`.
3. **Add a job to the jobs file.** Copy the nearest existing entry. The full schema (newest form, from
   `plus_jobs.json`):

   ```json
   {
     "job": "US-3PACK-07", "chat": "US-3PACK", "phase": 1, "product": "ultrasculpt",
     "pack": "3-Pack Midnight",
     "colours_back_to_front": ["Black", "Carbon", "Mood Indigo"],
     "attach": ["refs/celeste/ultrasculpt/carbon__front.png",
                "refs/celeste/ultrasculpt/carbon__swatch.png"],
     "prompt_file": "prompts/US-3PACK-07.txt",
     "output": "outputs/raw/celeste-ultrasculpt-3pack-midnight.png",
     "final":  "outputs/final/celeste-ultrasculpt-3pack-midnight.png",
     "expect_leggings": 3,
     "kind": "pack hero",
     "fills": "tile + gallery hero for the Midnight 3-pack",
     "mirrors": "TC 'Stealth' slot, cool neutrals",
     "finish": { "mode": "fit_to_site",
                 "how": "pure crop to 2414:2800 -> 1024 x 1188; never upscale" },
     "qc": { "count": 3,
             "colour": "sampler vs each colour's __front; REGENERATE at >= 6 dE00, NOTE at >= 5",
             "visual": ["no person, skin, hanger, mannequin",
                        "two side pockets, smooth front, wide high-rise waistband",
                        "flat #DEDDDB edge to edge", "no text, no logo, no badge"] },
     "retry": ["…the six lines from §8, with [N] and the hexes filled in…"]
   }
   ```

   `attach` holds **only colours not yet attached in that chat** — anything already sent gets
   `- Celeste photo(s) attached earlier in this chat` in the prompt instead.
4. **Write the prompt file** to the §4b shape with the §4c geometry for that pack size. Do not
   paraphrase the fixed sentences; they were tuned against real failures.
5. **Build the zip** — this is the step that catches mistakes:

   ```bash
   cd C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit
   python tools/make_kit_zip.py --product ultrasculpt --phase 1              # dry run
   python tools/make_kit_zip.py --product ultrasculpt --phase 1 --write
   ```

   It resolves every path in `setup_attach`, `setup_prompt_file`, `attach` and `prompt_file` and
   **refuses to build on a dangling reference**, prunes `refs/` to exactly what the selection uses,
   rewrites `jobs.json` + `tracker.csv` with a `-SETUP` row at the head of each chat, ships the
   runbooks, helpers and finishing tools, writes `MANIFEST.txt` with the attachment-message maths,
   and zips deterministically. `--chat` / `--job` cut a smaller slice; `--jobs <file>` picks another
   jobs file. **`outputs/` never travels.**

   Why the refusal earns its keep: a kit with a missing reference does not error — **ChatGPT just
   invents the colour**, and you find out hours later in the colour check.
6. **Run it:** *"Run the Celeste pack hero kit in `<path>`. Follow RUNBOOK-FOR-CLAUDE.md, phase 1
   only."* New ChatGPT chat at every `-SETUP` row.
7. **Finish:** `python tools/fit_to_site.py` → `python tools/make_tiles.py` →
   `python tools/contact_sheet.py`, and regenerate anything `fit_to_site` flags.
8. **Wire:** upload with `upload_pack_assets.py`, add the preset entry (`colours` + `image` + `hero`,
   `badge` only if sales back it) to `clx-pack.liquid`, push to dev, send the preview URL, wait.

### B. A pack page for a new product

Follow `celeste-qty-break/PACK-PAGE-WORKFLOW.md` — seven phases with a named gate each, driven by one
config file. Copy `config/pages/straight-pack.json` and fill in `source`, `product`, `page`, `axes`,
`colours`, `lengths`, `offer`, `metafields`, `assets`, `image_kit`, `qa`, `guards`. Images are its
Phase 4 (§6 of that doc). Budget **30 assets per product**: 11 tiles + 2 custom tiles + 11 gallery
heroes + 2 custom heroes + 1 compare picture + 1 DETAILS callout + 2 fabric cards, plus per-colour
role overrides where the product's own photo is wrong for a gallery slot.

**Run phase 2 before phase 1 when the catalogue has no product-only frames.** Measured: the straight
product has 4 usable ghost frames of 211, flare has 1 of 113, **bootcut has 0 of 140** — every photo
has a model in it. And the per-colour sets are *not* pixel-aligned recolours of one shoot (garment-mask
IoU 0.06–0.43), so one render cannot just be recoloured 20 times. With no anchor, phase 1 **silently
falls back to the straight-size anchor and draws a slim legging into every pack image** — nothing
errors. `tools/check_phase1_ready.py` exists for exactly this; if it says stop, stop.

---

## 13. The traps, in one list

1. **A dangling reference is silent** — ChatGPT invents the colour. Always build through
   `make_kit_zip.py`.
2. **A missing style anchor is silent** — it draws a True Classic garment, or the wrong silhouette.
   `check_phase1_ready.py` before phase 1.
3. **Hexes from the swatch table are wrong** — 5 of 24 phase-1 images failed on this; the plus table
   is out on every colour. Measure off the photo.
4. **Long chats poison colour.** One chat per batch; two drifts in a row means start a new chat.
5. **Never upscale.** Settled already: worse, and it resurrected a removed logo.
6. **Keep the bottom 15% clear** — the Customize bar covers it. The Custom Pack tile needs 28%/27%
   because the widget draws live text over it.
7. **Match 2414 x 2800, not TC's 4:5**, and remember the theme crops ~3.6% per side on top of that.
8. **Never let ChatGPT render text.** All wording is drawn locally in headless Chromium.
9. **Filenames are the join** between prompt, raw, final, tile, hero and preset. Renaming breaks it
   without an error.
10. **Send by `ref`, and verify it is generating** — coordinate clicks miss after a reflow and a
    failed Send leaves the prompt in the composer.
11. **The line-up belongs to the page** (`custom.pack_config`), not to the kit — read it, don't
    duplicate it.
12. **"Top Seller" must be backed by units.** Separately: never touch or remove the unbacked review
    counts, and no review percentage under 52% goes on a page.

---

## 14. What is unfinished

- **Phase 1 retries:** 19 of 24 passed the colour check first time; the 5 that failed are tracked in
  `RETRY-5-IMAGES.md` / `retry.json`, with corrected hexes already in `jobs.json`.
- **The plus (1X–4X) page:** `config/pages/plus-pack.json` is measured but not built. The image kit is
  fully authored — `plus_jobs.json`, `PLUS-START-HERE.md`, and both zips already built in
  `dist/celeste-kit-plus-p2.zip` (run first, 9 ghost anchors) and `dist/celeste-kit-plus-p1.zip`
  (13 pack images). `outputs/plus/` holds only its READMEs, so **neither has been run.**
- **Phase 5:** compare base + an Earth 6 with Woodsmoke replacing the 7/8-only Buckskin — authored,
  not run (`outputs/p5/raw` is empty).
- **Phase 4 (10-pack):** `phase4_jobs.json` + its prompts are authored, but **no zip exists** (the
  memory note's `celeste-pack-hero-kit-phase4-10pack.zip` is not on disk — rebuild it with
  `make_kit_zip.py --jobs phase4_jobs.json --write`). Optional, not run.
- **Flagged and deliberately not changed:** the measurement strip reads `Inseam: 25 IN` for both
  lengths while the Compare popup says Full is 2" longer — `custom.pdp_size_chart_data` holds one
  inseam per size, not per length.
