# Phase 5: everything still to generate (start here)

This zip holds every image still needed for the pack page. Two are needed now; six are optional.

## Needed now: 2 images, 1 day

That's 4 messages, 2 of them with attachments.

| job | image | where it goes |
|---|---|---|
| P5-LEN-02 | **7/8 Length vs Full Length** - two leggings side by side (Carbon 7/8 on the left, Black Full on the right), the same layout as True Classic's "Your Tee. Your Length." picture | the new **Compare** pop-up next to "Length" on the pack page |
| P5-6P-05 | **6-Pack Earth** pack photo with **Woodsmoke** in place of Buckskin | the 6-Pack Earth tile and its gallery photo. Buckskin only comes in 7/8, so a Full Length Earth pack couldn't ship as pictured |

ChatGPT makes the comparison picture **without any words**. I add the headline ("Find Your Length."), the labels
("7/8 Length / 25" Inseam" and "Full Length / 2" Longer") and the dashed hem lines on the computer. Those numbers come
from your size chart (25" vs 27" inseam), and ChatGPT can't misspell them that way.

## Optional: the 10-Pack set (6 images)

`phase4_jobs.json`: run it only if you're adding a 10-Pack tier. Same as the phase 4 zip; this one replaces it.

## Run it (Claude Code + the Claude in Chrome extension)

1. Unzip this folder anywhere (or on top of your existing `celeste-pack-hero-kit` folder; nothing in it is overwritten).
2. In Chrome, sign in to ChatGPT and make sure the Claude in Chrome extension is connected.
3. In Claude Code, say:

   > Run the Celeste pack hero kit PHASE 5 in `<path to this folder>`. Follow RUNBOOK-FOR-CLAUDE.md with the
   > `runbook_delta` rules in `phase5_jobs.json`. Save each image to `outputs/p5/raw/`, record `tracker-p5.csv`,
   > and stop there.

   For the 10-Pack too, add: "then run `phase4_jobs.json` the same way into `outputs/p4/raw/`".

Each group runs in a fresh ChatGPT chat with one image per message. Every result is checked against that job's
colour, count and layout rules, anything that drifts gets a retry, and each image is saved under its final name.

## Rules the kit already follows

- Colour codes come from your product photos (`phase5_jobs.json` → `colour_hex`).
- No text, logos, reviews or numbers in any image. No True Classic garments, words or branding.
- Setup messages are phrased "for this chat only", so ChatGPT doesn't save them to memory.
- The download helper is v4 (`helpers/chatgpt-helpers.js`).

## When it's done

Say "phase 5 is done". I'll then:
1. check both images;
2. add the words and the dashed lines to the comparison picture and swap it into the Compare pop-up;
3. swap Woodsmoke into the 6-Pack Earth pack, with its new photo on the tile and in the gallery;
4. check it all on the dev theme, then push it live.
