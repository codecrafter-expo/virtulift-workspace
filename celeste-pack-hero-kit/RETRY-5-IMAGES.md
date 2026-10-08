# Retry: 5 phase-1 images (colour drift)

Phase 1 produced 24 images; an independent colour check against your own product photos passed 19 and failed 5 on
colour. Those 19 are already in the pack tiles on the dev theme. These 5 stay on the old tile art until they're redone:

| job | image | what drifted |
|---|---|---|
| US-3PACK-06 | UltraSculpt 3-Pack Earth | Dawn Brown came out warm cocoa instead of greyish taupe |
| US-6PACK-04 | UltraSculpt 6-Pack Classic | both Carbon leggings read charcoal, not navy |
| US-6PACK-05 | UltraSculpt 6-Pack Earth | Hot Fudge too red, Thick Earthy Brown too dark, Dawn Brown too warm, Almond Milk too grey |
| SC-3PACK-01 | Sculpt Scrunch 3-Pack Top Seller | Mood Indigo too light, Hot Fudge too red |
| SC-6PACK-01 | Sculpt Scrunch 6-Pack Top Seller | Carbon reads charcoal, not navy |

**Why:** the kit's colour codes for Dawn Brown, Thick Earthy Brown, Volcanic Ash, Buckskin, Hot Fudge and Mood Indigo
didn't match your photos. They're now corrected everywhere in the kit (`jobs.json`, `prompts/`, `docs/`). The originals
are kept in `jobs.before-hexfix.json`.

## Run it

Same as phase 1, with Claude Code and the Chrome extension, signed in to ChatGPT:

> Run the Celeste pack hero kit retries in `<this folder>`. Follow RUNBOOK-FOR-CLAUDE.md, but use `retry.json`
> instead of `jobs.json`.

- `retry.json` has 4 fresh chats (`US-3PACK-R`, `US-6PACK-R`, `SC-3PACK-R`, `SC-6PACK-R`) and 5 jobs, with the
  corrected prompts and every colour's photo attached to its own job.
- That's 9 messages with attachments, which fits in one day's quota.
- Each image saves as `<name>-v2.png`, so it never collides with the phase-1 file in Downloads.

**If a colour drifts again,** use the RUNBOOK §4 wording with the corrected code, re-attaching that colour's photo:

| colour | code (UltraSculpt) | code (Sculpt Scrunch) |
|---|---|---|
| Dawn Brown | #726458 | #706357 |
| Thick Earthy Brown | #725743 | #6A503F |
| Hot Fudge | #3A2B28 | #483B35 |
| Mood Indigo | #3F4356 | #383D50 |
| Volcanic Ash | #49494D | #454547 |
| Buckskin | #D89F6D | — |
| Carbon (navy, not grey) | #263640 | #263640 |
| Almond Milk (cream, not white) | #D6D0BD | — |

## When the 5 are done

Tell Claude Code: "the 5 retries are in Downloads". It will then:
1. run the same colour check on them;
2. make the tile versions with `tools/make_tiles.py`;
3. replace the 5 tile files on the dev theme (same names);
4. switch those 5 tiles to their photos.

Nothing is published to the live theme.
