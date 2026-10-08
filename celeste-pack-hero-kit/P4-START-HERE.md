# Phase 4: the 10-Pack images (start here)

**These are the only images still left to generate, and they're optional.** Run them only if you're adding a 10-Pack
tier. Everything the pack page uses today is done:

| image | status |
|---|---|
| 22 pack photos + Custom Pack bag | ✅ phase 1 + retries, live in the tiles and the gallery |
| fabric ×2, DETAILS bases ×2, 7/8 vs Full base | ✅ phase 3, passed QC (labels are added on the computer, not in ChatGPT) |
| Dawn Brown front | ✅ phase 3, passed QC |
| Custom Pack bags with 3 and 6 leggings | ✅ phase 3, passed QC (Hot Fudge reads a touch rich, inside the limit) |
| Black front + Black side | ✅ Black's original studio photos (no generation needed) |
| Dawn Brown full body + side | ✅ made on the computer from your own photos: Volcanic Ash and Black are the same photo in two colours, so the shading is exact and only the colour changes (no ChatGPT, no quota) |

Nothing failed QC, so nothing needs regenerating.

## What this kit makes (6 images, 1 day)

That's 8 messages, 4 of them with attachments.

| job | image |
|---|---|
| P4-10P-01 | 10-Pack All Black |
| P4-10P-02 | 10-Pack The Staple |
| P4-10P-03 | 10-Pack Black + Almond |
| P4-10P-04 | 10-Pack Classic |
| P4-10P-05 | 10-Pack Earth |
| P4-CUS-10 | Custom Pack bag with 10 leggings, anchored on the new 6-legging bag so the 3 / 6 / 10 bags match |

**Before you add a 10-Pack tier:** under today's discounts, 10 leggings cost **more per legging than the 6-Pack**
($30.98 vs $26.67). The tier needs its own pricing first (PACK-GALLERY-PLAN.md, decision 4).

## Run it (Claude Code + the Claude in Chrome extension)

1. Unzip this folder anywhere (or on top of your existing `celeste-pack-hero-kit` folder; nothing in it is overwritten).
2. In Chrome, sign in to ChatGPT and make sure the Claude in Chrome extension is connected.
3. In Claude Code, say:

   > Run the Celeste pack hero kit PHASE 4 in `<path to this folder>`. Follow RUNBOOK-FOR-CLAUDE.md with the
   > `runbook_delta` rules in `phase4_jobs.json`. Save each image to `outputs/p4/raw/`, record `tracker-p4.csv`,
   > and stop there.

It runs the same way as phase 3:
- a fresh ChatGPT chat for each of the two groups;
- one image per message;
- every result checked against that job's colour and count rules, with retries for anything that drifts;
- each image saved under its final name.

## Rules the kit already follows

- One fresh chat per group; one image per message.
- Colour codes come from your product photos (`phase4_jobs.json` → `colour_hex`).
- No text, logos, reviews or numbers in any image. No True Classic garments or branding.
- Setup messages are phrased "for this chat only", so ChatGPT doesn't save them to memory.
- The download helper is v4 (`helpers/chatgpt-helpers.js`).

## When it's done

Say "phase 4 is done". I'll check every image the same way as the others. They only go anywhere once you've decided
on the 10-Pack tier and its price.
