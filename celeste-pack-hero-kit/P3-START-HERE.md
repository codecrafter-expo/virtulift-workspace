# Phase 3: the new gallery images (start here)

Phase 1 made the pack photos. Phase 3 makes the other images that True Classic shows around a pack, so the pack page
gallery can follow the same pattern: pack photo, the first colour on a model, a DETAILS callout, the other colours, and
a fabric card last. The length comparison goes in a Compare Lengths pop-up, as on True Classic, not in the gallery.

## What it makes

**Core: 8 images, 1 day.** That's 12 messages, 6 of them with attachments, so you have about 12 left for retries.

| job | image | why |
|---|---|---|
| P3-FAB-01 | Black fabric close-up | TC ends most pack galleries with a fabric card |
| P3-FAB-02 | Hot Fudge fabric close-up | the same slot, for the two Earth packs |
| P3-CAL-01 | front-details base: one legging, labels added later | TC's callout image ("No-Itch Label"…) |
| P3-CAL-02 | back-details base, labels added later | the second callout image |
| P3-LEN-01 | 7/8 vs Full Length base, labels added later | TC's "Compare Lengths" |
| P3-ONM-01 | Dawn Brown on-model front, recoloured from the Volcanic Ash photo | Dawn Brown has no straight front photo |
| P3-CUS-06 | Custom Pack bag with 6 leggings | the 6-Pack Custom tile (TC uses a 6-garment image) |
| P3-CUS-03 | Custom Pack bag with 3 leggings | today's image shows 4 leggings on the 3-Pack tile |

**Optional: 6 images for a 10-Pack.** Skip these unless you decide to add a 10-Pack tier. They need pricing first.
They are P3-10P-01 to 05 (All Black, Staple, Black + Almond, Classic, Earth) and P3-CUS-10 (bag with 10 leggings).

The callout and length images are made **without text**. I add the labels afterwards, using only true claims from the
product page, so nothing comes out misspelled. A fabric video can't be made in ChatGPT; the stills fill that slot.

## Run it (recommended: Claude Code + the Claude in Chrome extension)

1. Unzip this folder anywhere.
2. In Chrome, sign in to ChatGPT and make sure the Claude in Chrome extension is connected.
3. In Claude Code, say:

   > Run the Celeste pack hero kit PHASE 3 in `<path to this folder>`. Follow RUNBOOK-FOR-CLAUDE.md with the
   > `runbook_delta` rules in `phase3_jobs.json`, day 1 (core) only. Save each image to `outputs/p3/raw/`, record
   > `tracker-p3.csv`, and stop there - skip the finishing and label steps.

Claude opens a new ChatGPT tab and works through each chat in turn:

- uploads the right reference photos;
- sends each prompt;
- checks every result against the colour and framing rules in that job's `qc` block;
- retries anything that drifts;
- saves the image under its final name.

To run it by hand instead: for each chat in `phase3_jobs.json`, start a new ChatGPT chat, send its setup message, then
send each job's prompt from `prompts/P3-*.txt` with the files listed in its `attach`.

## Rules the kit already follows

- **One fresh chat per group.** Long chats drift in colour.
- **One image per message**, never a collage.
- **Colour codes come from your product photos.** The corrected values are in `phase3_jobs.json` → `colour_hex`.
- **No text, logos, reviews or numbers in any image.** No True Classic garments or branding.
- **Setup messages are phrased for that chat only**, so ChatGPT doesn't save them to your ChatGPT memory.
- **The download helper is v4.** ChatGPT changed how it serves images; v4 handles both the old and new forms.

## When it's done

Send me the folder, or just say "phase 3 is done". I'll then:

1. check every image the same way as the pack photos;
2. crop each one to your photo shape and add the labels;
3. wire everything into the pack page's gallery on the dev theme, for you to review before anything goes live.

The pack page is https://celestelamour.com/products/ultrasculpt-high-rise-pocket-legging-packs.
