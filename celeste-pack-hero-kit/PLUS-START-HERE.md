# Plus pack page image kit - START HERE

This kit makes the pack pictures for the **plus-size (1X-4X) legging pack page**
(`ultrasculpt-plus-pocket-legging-packs`). It is the plus twin of the UltraSculpt kit you already
ran: same True Classic look - leggings floating in a diagonal cascade on warm light grey - but the
garment is the plus legging, taken from the plus product's own photos.

**There are two zips and the order matters.** Run the phase-2 zip first, then the phase-1 zip.
Everything below says why.

---

## Do this, in this order

1. **Unzip this folder** anywhere, for example your Desktop.
2. **Open Chrome.** Be signed in to ChatGPT (Plus) and have the Claude in Chrome extension connected.
3. **Run phase 2 first.** In Claude Code, say:

   > Run the Celeste plus image kit in `<path to this folder>`. Follow RUNBOOK-FOR-CLAUDE.md but read
   > `plus_jobs.json`, phase 2 only.

   That is **10 messages, 9 of them with attachments** - one ChatGPT day, roughly an hour.
   It produces **9 pictures: one clean legging on its own, one per colour.**
   Claude finishes them for you with:

   ```
   python tools/fit_to_site.py --raw outputs/plus/raw --final outputs/plus/final
   python tools/contact_sheet.py --jobs plus_jobs.json --out outputs/plus/contact-sheet.png
   ```

4. **Look at the 9 pictures** in `outputs/plus/final/`, side by side in
   `outputs/plus/contact-sheet.png`. The first one, Black, is the one everything else copies - if
   its shape is wrong, redo that one before going on.
5. **Leave them where they are.** Phase 1 picks up two of them automatically, by name:
   `outputs/plus/final/celeste-plus-ghost-black.png` and
   `outputs/plus/final/celeste-plus-ghost-iceberg-green.png`. You do not need to copy anything.
   If you redo either of those two, keep the same file name.
6. **Unzip the phase-1 zip over this same folder**, so it joins your `outputs/plus/final/` instead of
   landing in a folder of its own. Then check it is ready:

   ```
   python tools/check_phase1_ready.py
   ```

   It prints `phase 1 is ready` or tells you exactly which picture is missing. **If it says stop, stop.**
   Phase 1 attaches those two pictures silently - if they are not there it carries on without them,
   falls back on the straight-size anchor, and quietly draws a slim legging into all thirteen pack
   pictures. Nothing errors; you would only find out by looking at the finished images.

   Then run it:

   > Run the Celeste plus image kit, phase 1.

   That is **16 messages, 11 of them with attachments** - a second ChatGPT day.
   It produces **13 pictures: 6 three-packs, 5 six-packs and 2 Custom Pack bags**, finished with
   the same two commands as step 3.
7. **Send me `outputs/plus/final/`.** I size them into the 11 tiles and 11 gallery pictures the page
   needs, plus the two Custom Pack ones, and wire them to the dev theme for you to look at.
   Nothing goes live without you saying so.

---

## Why phase 2 has to go first

The plus product has **95 photos and not one of them is the legging on its own** - every single
frame has a model in it. The UltraSculpt kit could skip this step because it already had clean
product-only shots to point at. This one cannot, so phase 2 makes them: nine clean leggings on grey,
all the same garment in the same pose, built out of the on-model photos.

Those nine are the reference for everything in phase 1. Without them, ChatGPT falls back on the
straight-size pictures and quietly draws a slim legging.

---

## The two things to watch while it runs

**The shape.** The style anchor the kit attaches is a *straight-size* legging, and it is attached for
one reason only: to show what a product-only photo looks like. The body must come from the plus
photos - full hip and seat, generous thigh, wide waistband. Every prompt says so and every job has a
repair line for it. If a picture comes back looking slim, it is wrong, whatever the colour is like.

**Carbon next to Mood Indigo.** On this product those two are the closest colours there are - 5.4
dE00 apart, measured off the photographs. They sit side by side in the 6-Pack The Staple. If they
come back looking like one colour, that job needs a retry.

---

## The colours

Every hex in this kit was **measured off the product photographs**, not taken from the store's
swatch table. That table is wrong on this product for every single colour - between 3.5 and 27.5
dE00 out. The worst is Aura Orange: the table calls it `#E8743B`, an orange; the garment in the
photograph is a red, `#AF222F`. (Aura Orange is not in any pack, so it does not appear here - it is
just the clearest proof that the table cannot be trusted.)

| colour | measured | the store's table says | how far out |
|---|---|---|---|
| Black | `#202020` | `#000000` | 7.3 |
| Carbon | `#2E3641` | `#263640` | 3.5 |
| Dawn Brown | `#736457` | `#5C4033` | 13.4 |
| Deep Woodland Green | `#3A3C2E` | `#334531` | 7.9 |
| Evening Red | `#58333B` | `#8B2330` | 13.9 |
| Hazelnut Black | `#393430` | `#2E211B` | 7.4 |
| Iceberg Green | `#919E94` | `#BBD9C9` | 16.2 |
| Mood Indigo | `#32374A` | `#42516B` | 9.2 |
| Volcanic Ash | `#464646` | `#5C5C5A` | 7.9 |

The full record, including how each one was measured and a second independent measurement that
agrees with it, is in `refs/celeste/plus/MEASURED.json`.

**Three colours are in no pack and so get no picture:** Night's Purple, Aura Orange and Grass Grey
Green. Grass Grey Green is left out on purpose. The pack line-ups come from the page's own
`custom.pack_config`, so this kit always matches what the page actually sells.

---

## ChatGPT never writes any text

Not a word, not a number, not a label, not a logo. Every prompt in this kit forbids it and every
check rejects it.

**All the wording on these pages - the pack names, the prices, the "Custom Pack" caption, the size
numbers, any callout - is drawn afterwards on this machine, in headless Chromium.** That has always
been the rule in this pipeline and it is why the text on the live pages is sharp and says exactly
what it is supposed to say. If a picture comes back with writing on it, it is a defect: retry it
with the job's "remove every letter" line.

Two of the plus product's own photos have writing burnt into them - a "Flat Tummy Effect" badge and
a Halara-branded feature card. **Neither is in this zip.** The kit picked clean frames instead, and
`tools/plus_refs.py` refuses to export those two.

---

## What is in here

| path | what |
|---|---|
| `PLUS-START-HERE.md` | this page |
| `RUNBOOK-FOR-CLAUDE.md` | the step-by-step the running Claude follows |
| `plus_jobs.json` | every chat and job: attachments, prompt, output name, colours, checks, repair lines |
| `tracker.csv` | the run order; it records progress so a stopped run picks up where it left off |
| `prompts/` | every message already written out as a text file |
| `refs/celeste/plus/` | the plus product's own photos: a front, a close-up and a colour square per colour, plus `MEASURED.json` |
| `refs/celeste/_style-anchors/` | the straight-size product-only shot - **presentation only** |
| `refs/true-classic/` | True Classic's pack photos - **layout, background and light only**, never their garments |
| `helpers/chatgpt-helpers.js` | the in-page helper that collects and saves each picture |
| `tools/` | the local finishing steps: crop to the store's photo shape, build tiles, contact sheet |
| `MANIFEST.txt` | exact counts and the message maths for this zip |

---

## If something goes wrong

- **"You're out of attachments for now."** ChatGPT Plus allows about 18 messages with attachments a
  day. Let whatever is already generating finish and save it, then stop; the tracker remembers where
  you were. Messages with no attachment are free.
- **A colour drifts twice in a row.** The chat is saturated. Start a fresh ChatGPT chat, send that
  chat's setup message again, and carry on from the next job.
- **A picture comes back with several options in one image.** Reply with the job's first repair
  line; naming the fault works far better than "try again".
- Nothing in this kit touches the store. It only makes picture files.
