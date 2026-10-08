## The image kit: from a product to a zip ChatGPT can run

This is the step that turns "we need pack photography" into a folder the owner can hand to ChatGPT, run through the Claude in Chrome extension, and get back a set of files that pass a measurable gate. It exists today as `C:\Users\keita\OneDrive\Desktop\celeste-pack-hero-kit`, built by hand for one product (the straight-leg UltraSculpt pack). This section specifies the generalised version: `build_kit.py <handle> --ladder 3,6 --phase <n>` in, a zip out.

Division of labour, and the reason for it: **ChatGPT makes garment pixels only. Every word, number, line, icon and claim is composited locally in code.** The four text-bearing gallery images the kit ships today (`clx-pack-us-details.jpg`, `clx-pack-us-fabric-card-black.jpg`, `clx-pack-us-fabric-card-hot-fudge.jpg`, `clx-pack-us-compare-lengths.jpg`, all confirmed on live theme 146022301747) get their text from `tools/compare_overlay.py` and `tools/callout_overlay.py`, which render in headless Chromium and `SystemExit` if the web font has not loaded before the screenshot. That is deliberate: a number rendered locally can be traced to `custom.pdp_size_chart_data`, cannot be misspelled, and can be checked against `claims.never`. A number rendered by an image model can be none of those things.

Two honesty notes about that rule, because the playbook should not overstate it: `tools/make_tiles.py` and `tools/contact_sheet.py` draw their preview/QC text with PIL and hard-coded `C:/Windows/Fonts` TTFs, and `make_tiles.font()` silently falls back to `ImageFont.load_default()` on a missing font instead of failing. And three strings over kit imagery are never baked at all — `.clx-pk__custom-brand` ("CELESTE L'AMOUR"), `.clx-pk__custom-label` ("Custom Pack") and `.clx-pk__tile-edit` ("Customize") are live DOM text from `clx-pack.liquid`. The generalised builder must keep the hard-fail on anything that ships as a pixel, and treat the PIL paths as preview-only.

---

### 1. The slot template rule: how many images a pack needs, and in what order

This is read out of the shipped code (`celeste-qty-break/theme/snippets/clx-pack-gallery.liquid`, `packList()` at ~L213-229, `CHAIN`/`PAD` at L92-94), not from the brief. It applies to `mode: 'preset'` galleries — the pack tiers. `Customize` uses `bundleList()` and `Singles` is not touched by the module.

**Order is fixed:**

1. `hero` — the pack photo (present only when the preset carries `hero` or `img`)
2. `c1 front` — first colour, front view
3. `DETAILS` — the callout card (a theme asset, from `CFG.details`)
4. **body slots** — see the table
5. desktop-only pad photo (inserted *before* the fabric card so the card stays last)
6. `fabric` — the fabric card (a theme asset, from `CFG.fabric`), always last

**Body slots as a function of the preset's distinct colour count N:**

| N | body slots, in order | body(N) |
|---|---|---|
| 1 | c1 back, c1 profile, c1 crop, c1 full | 4 |
| 2 | c1 full, c1 back, c2 front, c2 full, c2 crop | 5 |
| 3 | c1 full, c2 front, c2 full, c3 front, c3 crop | 5 |
| ≥4 | one `front` per colour c2..cN | N-1 |

**Counts:**

```
mobile  = hero? + 2 + body(N) + fabric?          // hero? and fabric? are 0 or 1
desktop = mobile + (mobile is odd ? 1 : 0)       // the two-column grid borrows one pad photo
```

With hero and fabric both present, that gives, for N = 1..6: mobile **8, 9, 9, 7, 8, 9** and desktop **8, 10, 10, 8, 8, 10** (desktop 8/10/10/10 measured on the shipped presets at N = 1, 2, 3, 6).

Three caveats the builder has to encode, all of them failure modes rather than theory:

- `body(N)` is a **ceiling, not a count**. Each slot is dropped when `pick()` finds no unused photo for that colour and role. The role fallback chain is `front: [front, front2, full]`, `full: [full, profile, front2, back]`, `back: [back, profile]`, `profile: [profile, front2]`, `crop: [crop, front2, back]`, and when the role map has no entry for a colour, only `front` falls through to `colourPhotos(c)`.
- `hero?` is 0 for every auto-derived preset (`autoPresets()` emits `img: ''`) and for any preset whose colour list is no longer fully offered (`mapPresets()` blanks both). So a new product with no curated line-up renders a heroless gallery until the hero lands — which is exactly why a staged rollout works: wire the page first, add images later.
- `padOne()` (L197-206) reads `ROLES` with **no `colourPhotos` fallback**, unlike `pick()`. On a product with no role map the desktop pad silently fails and the last row sits half empty (observed 10 → 9). Fix that in the snippet as part of generalising, or the kit will be blamed for a layout bug it did not cause.

**Generation demand** follows from the slot rule plus the measured reuse pattern: one unique hero per pack, plus a per-silhouette shared library, plus extra unique on-model frames for any pack that introduces a new colourway. Verified: True Classic = 19 packs / 153 slots / 65 distinct photographs, of which 31 are unique to one pack (19 heroes + 12 extras concentrated in 8 packs; 11 of 19 packs need nothing unique beyond the hero). The Celeste pack page = 13 galleries / 118 slots / 35 distinct images: 13 heroes, 15 library photos covering 50 slots, 7 generation jobs still open covering 55 slots (6 of them shared across galleries).

```
images_to_generate =
    len(packs)                                  # one hero each
  + len(fabric_groups)                          # fabric card bases
  + n_callout_bases                             # DETAILS / back callout bases
  + (1 if product has a Length option else 0)   # the length-comparison base
  + len(colours_with_no_clean_front)            # one on-model front per colour that lacks one
  - len(jobs classifiable as generator:'local') # see §6
```

**The library does not cross silhouettes.** STRAIGHT/pack, PLUS, FLARE and BOOTCUT hold 235 / 95 / 113 / 140 media; the 7/8-vs-Full comparison is meaningless on FLARE and BOOTCUT (no Length option); 1X-4X needs a different model. Only fabric-texture stills are reusable. Budget the hero-plus-library pattern **once per silhouette**.

---

### 2. The `jobs.json` schema

Today's manifests (`jobs.json`, `phase3_jobs.json`, `phase4_jobs.json`, `phase5_jobs.json`) already carry the right ideas but address references as bare repeated relative paths — `refs/celeste/ultrasculpt/carbon__front.png` appears verbatim in all four — and bind the product as a free-text key (`"ultrasculpt"` / `"scrunch"` / `"both"`) with the Shopify id only inside a prose string. Nothing in the current shape encodes a size range or a silhouette. The generalised schema fixes exactly those things and keeps everything else.

```jsonc
{
  "kit": "celeste-pack-hero-kit",
  "phase": 6,
  "built": "2026-10-08",

  // --- what product this kit is for: ids, not prose ---
  "target": {
    "product_id": "gid://shopify/Product/7988999553075",
    "handle": "hl-high-waisted-side-pocket-plus-size-shaping-training-7-8-leggings",
    "product_key": "us-plus",              // the slug used in ref paths and asset names
    "silhouette": "straight",              // straight | flare | bootcut
    "size_range": ["1X", "2X", "3X", "4X"],
    "length_axis": ["7/8 Length", "Full Length"],   // [] when the product has no Length option
    "axis_label": "Inseam",                // custom.pdp_axis_label - do NOT assume "Length"
    "template_suffix": "tc-pack-plus",
    "offer_family": "b2g1f",               // read offer_family, never offer_primary_label
    "ladder": [3, 6]
  },

  // --- global render contract ---
  "background": "#DEDDDB",
  "max_files_per_message": 8,
  "site_spec": {                           // was hard-coded in fit_to_site.py
    "photo_ratio": [2414, 2800],
    "display_frame": [358, 448],           // the PDP gallery's 4:5 cover crop
    "tile": {"w": 600, "h": 696, "jpeg_q": 86, "max_kb": 120, "customize_band_pct": 15},
    "headroom_pct": 17,
    "never": "no upscale, no detail transfer, no enhance"
  },

  // --- reference registry: ids, resolved once, validated at build time ---
  "refs": {
    "root": "refs/",
    "style_anchors": ["anchor:us-plus/ghost-front", "anchor:us-plus/ghost-back"],
    "registry": {
      "colour:Black/front":  {"path": "refs/celeste/us-plus/black__front.png",  "media_id": 29114799718451},
      "colour:Black/swatch": {"path": "refs/celeste/us-plus/black__swatch.png", "media_id": null},
      "layout:tc-compare":   {"path": "refs/true-classic/tc-compare-lengths.jpg"}
    },
    "extra_payload": ["refs/celeste/_overview-by-colour.png"]   // packed but attached by no job - must be declared
  },

  // --- colour truth: sampled from photos, never from the swatch metafield ---
  "colour_hex": {
    "Black": {"hex": "#252525", "source": "photo #1 front, robust_colour 35-90th L*"},
    "Woodsmoke": {"hex": "#A27962", "source": "photo #2 front; the store swatch map's #2C2D30 is wrong"}
  },

  "claims": { "allowed_in_images": "...", "never": ["...Halara...", "...True Classic wordmark...", "...review counts..."] },

  // --- schedule: the attachment quota is a planning constraint, not a footnote ---
  "schedule": {
    "quota_attachment_messages_per_day": 18,
    "days": [{"day": 1, "chats": ["PX-3PACK"], "messages": 9, "messages_with_attachments": 7,
              "retry_reserve": 11, "note": "text-only jobs and text-only retries are free"}]
  },

  "packaging": {
    "include_tools": true,          // phase 5's zip shipped neither tools/ nor docs/ - be explicit
    "include_docs": true,
    "prefix": "celeste-pack-hero-kit/"
  },

  "qc": { "colour_rule": "...", "every_image": ["..."], "record": "audit/heroqc/qc_p6.json", "max_retries": 2 },

  "chats": [
    { "chat": "PX-3PACK", "title": "3-Pack heroes", "day": 1, "optional": false,
      "setup_prompt_file": "prompts/PX-3PACK__00-setup.txt",
      "setup_prompt": "...for this chat only (do not save to memory)...",
      "setup_attach": ["anchor:us-plus/ghost-front", "layout:tc-pants-3pack-cascade"] }
  ],

  "jobs": [
    { "job": "PX-3P-01", "chat": "PX-3PACK", "generator": "chatgpt",   // chatgpt | local
      "kind": "pack hero", "pack": "3-Pack Top Seller",
      "slot": {"tier": 3, "role": "hero", "preset_id": "top-seller"},  // ties the job to §1's slot
      "colours_back_to_front": ["Black", "Mood Indigo", "Hot Fudge"],
      "attach": ["colour:Black/front", "colour:Mood Indigo/front", "colour:Hot Fudge/front",
                 "colour:Hot Fudge/swatch"],
      "prompt_file": "prompts/PX-3P-01.txt",
      "prompt": "[PX-3P-01] ... ONE single image ...",
      "output": "outputs/p6/raw/celeste-us-plus-3pack-top-seller.png",
      "expect_leggings": 3,
      "mirrors": "True Classic's chino 3-pack cascade",
      "finish": { "mode": "fit_to_site" },   // fit_to_site | make_tiles | compare_overlay | callout_overlay | raw
      "qc": { "count": 3,
              "colour": "each legging vs its colour_hex and its photo (L*-matched dE00 < 6)",
              "geometry": ["waistband staircase monotonic", "top 20% and bottom 18% empty"],
              "visual": ["no text, lines, logos or marks", "background flat #DEDDDB (dE00 <= 2.5)"],
              "colour_refs": ["colour:Black/front", "colour:Mood Indigo/front"] },
      "retry": ["That has [X] leggings. Make it again with exactly 3, nothing else.",
                "Legging 2 must be Mood Indigo (#...) like its attached photo; yours is too [blue/purple]."],
      "optional": false },

    { "job": "PX-LEN-01", "generator": "chatgpt", "kind": "length comparison base",
      "finish": { "mode": "compare_overlay",
                  "labels_from": "custom.pdp_size_chart_data",   // NOT a literal "2 inches longer"
                  "canvas": [1200, 1222], "garment_top": 377, "garment_h": 541, "centres": [395, 805] },
      "gate": "only emitted when target.length_axis is non-empty" }
  ],

  "overlays": {                      // what callout_overlay / label_overlay consume - was module constants
    "PX-CAL-01": { "base_job": "PX-CAL-01", "measured_on": [1024, 1536],
                   "garment_bbox": [188, 252, 515, 1223],
                   "points": {"waist": [440, 330], "pocket": [206, 505], "seam": [366, 445], "gusset": [362, 600]},
                   "labels": {"waist": "High-Rise Waistband"},
                   "composition": ["68% Nylon", "32% Elastane"],
                   "rescale": "re-measure the bbox at render time and scale the points with it" }
  }
}
```

Three schema rules that are load-bearing:

- **Three addressing forms, one resolver.** `ref:<id>`, `colour:<Name>/<role>`, `out:<job id>`. The resolver fails loudly on a missing file. Today's bare-path duplication is how the same file came to be re-declared across four manifests.
- **`refs/` in the zip = `union(setup_attach, attach, qc.colour_refs)` plus `refs.extra_payload`.** The exact set equality that holds in the phase-5 zip (22 refs = 22 union) is a coincidence of hand-assembly; the relation that holds in every zip is one-directional containment (phase 3: 57 refs vs 24 declared; base: 47 vs 40). The invariant that *is* exact in all three zips is the prompts set: `prompts/` equals the declared `setup_prompt_file` + `prompt_file` values one-to-one (12/12, 73/73, 54/54). So validate prompts for equality and refs for containment, and require extras to be declared rather than discovered.
- **`overlays` is data, not code.** `phase3_jobs.json` already names a `label_overlay_spec.tool` of `tools/label_overlay.py - NOT WRITTEN YET`; `callout_overlay.py` shipped instead and reads no JSON at all, so the spec and the shipped pixels can diverge silently. Its `POINTS` are pixel literals measured on one 1024x1536 render; on any other base the leader lines point at nothing.

---

### 3. Reference images: how they are selected and named

Naming convention, unchanged and worth keeping: `refs/celeste/<product-key>/<colour-slug>__<role>.<ext>`, with roles counted across the 72 existing ref files as `front` (20), `swatch` (16), `onmodel-front` (4), `ghost` (2), `back` (2), `pocket-closeup` (2), plus `-2414` full-resolution variants. Layout references live under `refs/true-classic/` and are attached *for layout, background tone and light only* — every prompt forbids copying their garments, colours, text, logo or branding.

Selection, per job:

1. **One `__front` per colour named in `colours_back_to_front`**, pulled from that colour's own product media by alt match — and the match must be **exact on the colour name, not a substring**. `clx-pack-gallery.liquid` L175 and L234 use `a.indexOf(n) !== -1`, which on PLUS and BOOTCUT pulls both "Black" and "Hazelnut Black" (7 photos each) for a Black selection. The ref puller must not inherit that bug.
2. **One `__swatch` per colour that has drifted before**, attached in the same message as a second opinion on hue.
3. **Style anchors**, from `refs/celeste/_style-anchors/`, attached on the chat's setup message as the definition of the garment. **Blocker: all four existing anchors are straight-leg UltraSculpt ghosts** (`ultrasculpt-{black,deep-woodland-green,grass-grey-green,nights-purple}-ghost`). No plus-size, flare or bootcut anchor exists anywhere under `refs/`. A plus or flare kit run that reuses them will generate the wrong silhouette, so `build_kit.py` must refuse to emit a chat whose `target.silhouette` has no anchor, and the first job of a new silhouette is a ghost-anchor pull from that product's own photos.
4. **Colour hexes are sampled from photos, never read from the swatch metafield.** `phase5_jobs.json` records the store swatch map as wrong for Woodsmoke (`#2C2D30`) and Carbon (`#263640`); every entry in `colour_hex` carries a photo-position provenance string. Use `audit/heroqc/refs.py:robust_colour` (median outlier reject, then a 35-90th L* trimmed mean) so the sampler on the reference is the same sampler used on the render.
5. **Brand hygiene on the way in.** All 140 BOOTCUT image alts read "Halara UltraSculpt(TM) ... - <Colour>"; PLUS media index 56 is a fabric card reading "Halara UltraSculpt(TM)"; FLARE media index 4 is a comparison card labelled "Regular" and "Halara". A ref with a competitor mark in the pixels cannot be a style anchor, and a media file with it in the alt cannot be wired into a Celeste gallery. Screen refs before packing them.

---

### 4. What the operator reads: START-HERE

One file per phase, generated by the builder from the manifest. The shape that worked (`START-HERE.md`, `P5-START-HERE.md`) is:

1. **One sentence on what this zip makes and where it goes** — a table of job → image → the exact surface it fills.
2. **The run command, verbatim**, so the owner pastes rather than paraphrases:
   > Run the Celeste pack hero kit PHASE n in `<path to this folder>`. Follow `RUNBOOK-FOR-CLAUDE.md` with the `runbook_delta` rules in `phaseN_jobs.json`. Save each image to `outputs/pN/raw/`, record `tracker-pN.csv`, and stop there.
3. **Prerequisites**: unzip anywhere; signed in to ChatGPT in Chrome; Claude in Chrome connected. Plus the standing rule that Claude never types credentials and never reuses the owner's existing ChatGPT conversations.
4. **Time and limits, stated as numbers**: images, messages, messages-with-attachments, and the day split. Phase 1 was 24 images / 19 attachment messages against a ~18/day ceiling, which is why it ran over two days. `tracker-pN.csv` is the resume record.
5. **What the kit will not do**: no text in any generated image; the words and numbers are added afterwards on the computer, from the size chart. No upload, no publish, no store change.
6. **"When it's done"** — the explicit hand-back: what the owner says, and what happens next (QC, local finishing, dev-theme preview, then a gated publish decision). Never a promise to push live.

The in-repo companions are `RUNBOOK-FOR-CLAUDE.md` (the operating instructions for the Claude doing the run: chat discipline, one image per message, the retry wording, quota recovery, extension-drop recovery) and `tracker-pN.csv` with columns `order, phase, chat, job, pack, colours (back->front), attach_count, output, status, notes`.

---

### 5. What comes back, and in what form

The transport is `helpers/chatgpt-helpers.js`, injected once per page load with the extension's `javascript_tool`. It must return `installed v4`. Per job: `__CL.mark()` → upload → type → send **by ref** → confirm generation started → `__CL.grab(1)` → poll `__CL.status()` until `done` → QC → `__CL.arm(0, '<output basename>')` → a trusted `left_click` on a neutral spot, which fires the download.

So **what comes back is one raw PNG per job, in the owner's Downloads folder, under the job's final file name**. Nothing else. Then:

- Claude Code moves the files into `outputs/pN/raw/`.
- Finishing (§6) writes `outputs/final/`, `outputs/tiles/`, `outputs/gallery/`.
- QC (§7) writes `audit/heroqc/qc_pN.json` plus a review sheet.

Three transport facts worth keeping in the playbook because each has already cost a run:

- **The helper is pinned to ChatGPT's DOM and has broken once.** v3 only knew `/backend-api/estuary/content` URLs; ChatGPT moved generated images to `blob:` object URLs with alt `Generated image N`, and `grab()` waited forever. The file grew 5687 → 9468 bytes between the phase-1 and phase-3 zips. Every run re-verifies `installed v4` and that `grab()` resolves before trusting a batch.
- **Never print or return image URLs.** The old-style URLs carry signed query strings and the transcript's DLP filter blocks any output containing them. The helpers return counts, sizes, short ids and statuses only.
- **ChatGPT re-shows uploads**, so an "image" can be the attachment echoed back. The md5-differs check in §7 is not paranoia.

---

### 6. Local finishing: done in code, never by ChatGPT

| step | tool | what it does |
|---|---|---|
| crop to the store's photo shape | `tools/fit_to_site.py` | pure crop of plain background to 2414:2800, keeps the garment inside the central 4:5 display window, keeps the bottom ~15% clear of the Customize bar, ~17% headroom, uniform batch width, downscale only |
| pack tiles | `tools/make_tiles.py` | 600x696 JPEG q86 progressive 4:2:0, ≤120 KB; Custom Pack tiles re-cropped from raw so the live wordmark does not land on the bag |
| length comparison | `tools/compare_overlay.py` | measures both leggings, lays them on the comparison canvas, then renders headline, labels and dashed hem lines at the **measured** hems in headless Chromium |
| callout + fabric cards | `tools/callout_overlay.py` | leader lines, labels and fabric rows over the base, product-copy phrases only |
| gallery/no-label finishing | `tools/finish_p3.py` | the crops and format changes for images that need no text |
| missing colourways without ChatGPT | `tools/recolour_aligned.py` | exact recolour from two pixel-aligned photos of the same shot; refuses below 60% identical pixels |
| review sheet | `tools/contact_sheet.py` | every final with its intended colours as swatches underneath |

Why in code: the numbers are traceable (the 25" vs 27" inseams come from `custom.pdp_size_chart_data`), the strings are checkable against `claims.never`, nothing is misspelled, and the render is never resampled upward. That last point is a standing rule — upscaled ChatGPT renders looked worse live and resurrected a removed logo.

**The classification step the generalised builder must add first:** label every missing image `generator: "local"` or `generator: "chatgpt"` before scheduling, because local jobs cost no attachment quota. `recolour_aligned.py` only works where two colourways are literally the same photograph — true for UltraSculpt (Volcanic Ash and Black's originals match pixel for pixel outside the legging; ~92% identical). It is **not** true in general: garment-mask IoU between the first photo of different colourways measures 0.355-0.424 on BOOTCUT and FLARE and as low as 0.098 on the pack product (Black vs Dawn Brown), which reads as separate shoots. Inference, flagged as such: for a new silhouette, assume per-colour renders and run the alignment test per pair rather than budgeting one render plus hue shifts. When pairs are not aligned, every missing frame becomes a ChatGPT job and the day split changes.

**Hard constraints to carry in the generalised tools:** both overlay tools fetch woff2 from `fonts.gstatic.com` at render time and `SystemExit` if the font does not load — there is no offline path and no local fallback, so a kit run on a disconnected machine fails at finishing, not at generation. `compare_overlay.py` additionally refuses a base where the two garments touch, or where the right garment does not end lower than the left.

---

### 7. The QC gate: what must pass before an image is wired in

Run the gate twice: a **visual pre-save gate** in the browser (before `arm`, so a bad image is retried in-chat while the context is still warm) and a **measured post-save gate** in code (before anything is uploaded or wired). The code gate is the authority. Reuse `audit/heroqc/`: `heroqc_lib.py` (Lab, CIEDE2000), `refs.py` (the shared sampler), `stairs.py` (waistband staircase counting), `tilesim.py` (tile mapping), `qc_measure.py`, `qc_verdict.py`, `qc_retry.py`, `qc_p3.py`, `sheets.py`.

Every returned image, no exceptions:

1. **Count** — exactly `expect_leggings` garments, nothing else: no person, hanger, prop, text or logo. Garments counted by the waistband staircase; bag folds by k-means on garment pixels matched one-to-one to the expected colours.
2. **No marks** — zero letters, words, labels, logos, lines, arrows or specks. Inspect at 100% zoom and run the background stray-mark scan.
3. **Background** — flat `#DEDDDB`, median border dE00 ≤ 2.5. Exception: photo-edit jobs that keep the source photo's own grey must be exempted explicitly in the job, not silently.
4. **Colour, per garment** — the error is the CIEDE2000 distance with lightness equalised (L*-matched), measured with the same sampler on render and reference, against the photo-derived hex **and** the swatch. `REGENERATE` at ≥ 6, `NOTE` at ≥ 5. Lightness alone (dL) is reported, never failed, because ghost renders are lit brighter than on-model photos. Known gotchas, each a real past failure: Carbon's C* must be at least half its photo's (C* < 4 against 8.0-8.7 reads charcoal, not navy); Almond Milk L* ≥ 78 or it reads greige, not cream; browns that should differ must land ≥ 7 dE00 apart when their refs are > 12 apart.
5. **Order** — best one-to-one assignment of the measured colours to `colours_back_to_front` must be the identity. A right-coloured, wrong-ordered cascade passes every other check.
6. **Framing** — the garment group sits inside the central 4:5 window after the finish crop; bottom ~15% clear for the Customize band; headroom within the batch norm; and the tile mapping at 390 and 1440 does not cut a legging.
7. **Per-job geometry** — whatever the job's `qc.geometry` asserts, e.g. waistband tops level within 1% of image height, hem step 4-8% of a legging's height, both garments within 5% of the same width.
8. **Identity** — md5 differs from every attachment in that message (ChatGPT re-shows uploads as if they were results).
9. **Pixel hygiene** — the final's ratio equals `site_spec.photo_ratio`; no upscale, no enhancement, no detail transfer.
10. **Claims and brand** — nothing from `claims.never` anywhere in the pixels or the alt text that will be written at wiring time: no Halara name or mark, no True Classic wordmark or copy ("No-Itch Label", "Your Tee. Your Length.", "Compare Lengths", "2\" Longer"), no review count or rating, no unbacked stretch/opacity claim, no "free exchanges", no petite/long/tall option that is not sold.

Record a verdict per file — `SHIP` / `SHIP-WITH-NOTE` / `REGENERATE` — into `audit/heroqc/qc_pN.json`, plus a side-by-side sheet. **At most 2 retries per job**, then mark it `failed` in the tracker with a one-line reason and move on. Retries are named by defect, never "try again": a defect-named retry lands first time far more often. If two consecutive jobs drift in colour, the chat is saturated — open a new chat, re-send the setup, continue from the next job.

---

### 8. Scripts: what exists, what transfers, what must be generalised

| step | script | status |
|---|---|---|
| in-page transport | `celeste-pack-hero-kit/helpers/chatgpt-helpers.js` | **GENERIC** (product-agnostic) but DOM-pinned; assert `installed v4` every run |
| operator runbook | `RUNBOOK-FOR-CLAUDE.md` | **GENERIC**; phase/tracker names come from `runbook_delta` |
| operator START-HERE | `START-HERE.md`, `P3/P4/P5-START-HERE.md` | **GENERALISE** → one template rendered from the manifest |
| manifest + prompt generator | `tools/build_phase5.py` | **GENERALISE** → `tools/build_kit.py <handle> --ladder --phase`; today it clones constants out of `phase3_jobs.json` and hard-codes two prompts and one colour |
| slot planner / missing-image list | — (logic lives in `clx-pack-gallery.liquid` and `audit/data/gallery/celeste_media.json`) | **NET-NEW** `tools/slots.py`: implement §1 once, emit `role_map.json` + the `pack_config` payload + the missing-job list from one source |
| ref puller + hex sampler | — (`audit/heroqc/refs.py` has the sampler) | **NET-NEW** `tools/pull_refs.py`: per-colour media by **exact** alt match, ghost anchors, `robust_colour` hexes with provenance |
| zip packer | scratchpad `zip5.py` (`...\371bc74f-...\scratchpad\zip5.py`, mtime 2026-10-06 14:27) | **NET-NEW in-repo** `tools/build_kit_zip.py`. The script exists and reproduces the shipped 42-entry phase-5 zip exactly, but it lives in session temp that can be purged and is committed nowhere. The builders of the base and phase-3 zips did not survive anywhere I could find — **UNVERIFIED** which script made them, though all three carry the Python-`zipfile` fingerprint (`external_attr=0x81b60000`), ruling out Explorer/Compress-Archive |
| crop to site shape | `tools/fit_to_site.py` | **GENERALISE**: `RATIO`, the 4:5 display frame and the Customize band must come from `site_spec` |
| pack tiles | `tools/make_tiles.py` | **GENERALISE**: `clx-pack-<us\|sc>-*` naming and the 600x696 target; also fix the silent `load_default()` font fallback |
| length comparison overlay | `tools/compare_overlay.py` | **GENERALISE**: canvas 1200x1222, `TOP`/`FULL_H`, `CX`, headline and the `25" Inseam` / `2" Longer` labels are literals; labels and alt text must be derived from `product_measurements`, and the whole control gated on the product having a Length option |
| callout + fabric overlay | `tools/callout_overlay.py` | **GENERALISE**: `POINTS`, `LABELS`, `FABRIC_ROWS`, `COMPOSITION` are module constants measured on one render; must read `overlays` and rescale from a measured bbox |
| label overlay | `tools/label_overlay.py` | **NET-NEW** — named in `phase3_jobs.json`, never written |
| no-label finishing | `tools/finish_p3.py` | **GENERALISE**: a literal file list (colours `('black','hot-fudge')`, bags `('3','6')`, `clx-pack-us-*` names) that reaches into an absolute path in another project folder |
| local recolour | `tools/recolour_aligned.py` | **GENERALISE**: `VA_HEX` hard-coded; add the per-pair alignment classifier that decides `generator: local` vs `chatgpt` |
| review sheets | `tools/contact_sheet.py` | **GENERALISE**: regexes hexes out of prompt text instead of reading `colour_hex` |
| QC core | `audit/heroqc/heroqc_lib.py`, `qc_verdict.py`, `stairs.py`, `sheets.py`, `tilesim.py` | **GENERIC** method; move the thresholds into the manifest's `qc` block |
| QC measurement | `audit/heroqc/refs.py`, `qc_measure.py`, `qc_retry.py`, `qc_p3.py` | **GENERALISE**: `refs.py` carries hand-placed per-photo ROI boxes; `qc_measure.py` hard-codes the tile geometry dict and the 13px lift |
| TC teardown method | `audit/gallery/tcfetch.py`, `build_tc_media.py`, `spec_tc.py` | **GENERIC** — this is how a new reference brand's slot template gets measured |
| browser harness | `audit/harness.py` | **GENERIC** — add site keys; it already carries the CelesteQAbot tag and clears popups |
| gallery QA | `audit/gallery/qa_gallery.py`, `qa_options.py`, `qa_tcgallery.py` | **GENERALISE**: they assert against typed constants and a cached metafield dump (`PRESETS` re-typed in `qa_gallery.py` L30-36, `six = "$159.95"` in `qa_options.py` L121, chip clicks by ordinal). 62/62 green today proves the page matches the script's copy of the data, not that the data is right for the product |
| asset upload (hand-off boundary) | `tools/upload_pack_assets.py` | **GENERALISE**: `--gallery` globs `clx-pack-us-*` only, and reads back with `filenames:["assets/clx-pack-*"] first:100` — 51 pack assets exist today, so a second product's ~30 files push past that page and are skipped |

**Where the kit stops.** It creates image files and nothing else. Uploading assets, writing `pack_config` / `role_map`, wiring the gallery and deploying a template are separate steps in this playbook, each gated. The kit never touches the store, never publishes, and never changes a theme.