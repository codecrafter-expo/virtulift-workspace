# Celeste pack hero kit - START HERE

This kit generates the pack hero images for the UltraSculpt and Sculpt Scrunch PDPs in **your
ChatGPT**, driven by **Claude through the Claude in Chrome extension**. They're made in the True
Classic style: invisible-mannequin leggings in a diagonal cascade on warm light grey - but sized to
match **your** product photos, not True Classic's.

## Run it (recommended: Claude Code + the Chrome extension)

1. Unzip this folder anywhere, for example your Desktop.
2. In Chrome: be signed in to ChatGPT (Plus) and have the Claude in Chrome extension connected.
3. In Claude Code, say:

   > Run the Celeste pack hero kit in `<path to this folder>`. Follow RUNBOOK-FOR-CLAUDE.md, phase 1 only.

Claude then opens a new ChatGPT tab and works through `jobs.json` chat by chat: it uploads the right
photos, sends each prompt, checks each result, retries defects, and saves every image to your
Downloads folder under its final file name. At the end it fits everything to your photos' shape into
`outputs/final/` and makes `outputs/contact-sheet.png` for a final look.

**Time and limits:** phase 1 is 24 images, about 1-2 hours of generation. It needs 19 messages with
attachments, and ChatGPT Plus allows about 18 a day, so expect to finish on a second day.
`tracker.csv` records progress, so a stopped run picks up where it left off.

## Run it by hand instead

Open `tracker.csv`, which lists every message in order. For each row, start the right chat, attach
the files listed for that job in `jobs.json` (the `attach` / `setup_attach` lists, all inside
`refs/`), and paste the matching file from `prompts/`. Start a **new chat** at every `-SETUP` row.

## What's inside

| path | what |
|---|---|
| `RUNBOOK-FOR-CLAUDE.md` | step-by-step instructions for the Claude doing the run |
| `jobs.json` | every chat and job: attachments, prompt, output name, colours, expected count |
| `tracker.csv` | the run order and status of each message |
| `prompts/` | every message as a text file, `<CHAT>__00-setup.txt` first, then `<JOB>.txt` |
| `refs/celeste/` | your colour photos: `__front` (front view), `__swatch` (flat colour square), `__ghost` (product-only shot), plus `_style-anchors/` |
| `refs/true-classic/` | True Classic's pack photos: the chino-pants 3-pack (the spacing for leggings), a shirt 3-pack and 6-pack, the Custom Pack tile, and two overview sheets |
| `helpers/chatgpt-helpers.js` | in-page helpers that wait for, collect and save the generated images |
| `tools/make_kit_zip.py` | builds this zip from a jobs file: prunes `refs/` to what the selection actually references, refuses to build on a dangling reference, rewrites `jobs.json` + `tracker.csv` for the slice. `python tools/make_kit_zip.py --product <key> --phase 1 --write` |
| `tools/fit_to_site.py`, `tools/contact_sheet.py` | the finishing steps: fit to your photo size, check, review |
| `docs/WHY-AND-HOW.md` | the True Classic study, the recommended line-up and the reasoning |

## Phases

- **Phase 1 (default), 24 images:** 6 three-packs and 5 six-packs for each legging, plus a Custom
  Pack tile for each. Custom Pack tiles come out without text; add your logo above and the words
  "Custom Pack" below in Canva or Figma.
- **Phase 2 (optional), 18 images:** one ghost legging per colourway. That's True Classic's own
  composite method; useful for perfectly consistent packs and as the photos in the bundle slots.
  Ask for it explicitly.

## Sizing - made to match your other product photos

- **Shape:** your product photos are **2414 x 2800** (ratio 0.862): 202 of 235 on UltraSculpt, 148 of
  178 on Sculpt Scrunch. Every final image is cropped to exactly that shape, so it behaves like every
  other photo you have. True Classic's 4:5 would have been slightly narrower than yours.
- **How your site shows them:** the PDP gallery, product cards and pack tiles all display photos in
  **4:5 frames** (`object-fit: cover`), trimming about 3.6% off each side, and thumbnails are square.
  The prompts keep the leggings in the middle of the frame, and `fit_to_site.py` flags any image where
  that display crop - or the pack tile's Customize bar - would cut a legging.
- **Pixels:** ChatGPT renders about 1024 px wide, so finals come out about **1024 x 1188**, the same
  shape as your 2414 x 2800 photos at lower resolution. Your ChatGPT-made Black photos already live
  are 1164 x 1351, the same situation, and Shopify serves every image downsized for display anyway.
  All finals are made the same pixel size. `--exact` will upscale to 2414 x 2800 if you want identical
  pixel dimensions, but upscaled renders looked worse live before, so it's off by default.

## How the True Classic photos are used

They're attached so ChatGPT copies their **layout, background tone, light and presentation**. Every
prompt forbids copying their garments, colours, text, logo or branding: the garment is always your
legging, from your own photos.

## When the images are done

Send me `outputs/final/` and I'll wire them into the pack tiles and set the curated line-up on both
PDPs (dev theme first, as before).
