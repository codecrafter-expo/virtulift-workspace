# The jersey UGC hard-cut film — what it is, and how it translates to leggings

Source: `8ab0c94d-ad79-4081-9d0a-2a65e5910407.mp4`, generated from the supplied
six-stage prompt. This is a different format from the elevator film and wants a
different reference set.

## Measured

| | |
|---|---|
| Resolution / fps | 1080×1920 · 24 |
| Duration | **12.667s** (the prompt asked for 12 — it overran 0.67s) |
| Bitrate | 19.1 Mbps |
| Shots | 6 |
| Cuts requested | 2.0 · 3.2 · 4.5 · 8.5 · 10.5 |
| Cuts measured | **1.92 · 3.08 · 4.00 · 8.67 · 10.75** |
| Extra unrequested cut | 2.67 |

Every requested cut landed within 0.5s. Standard scene detection finds none of
them — the whole film sits in one brown-and-cream palette, so cuts have to be
found by direct frame differencing, not by `select=gt(scene,…)`.

## What actually happens

Three locations across three times of day: interior daylight → night gas
station → blue-hour balcony.

- **0–4.0s is PRODUCT ONLY.** The jersey lies flat on a rug, then on a sofa
  twice. The model appears only as white sock toes at the bottom edge and one
  hand that enters, does a single thing, and withdraws. No face.
- **4.0–12.667s is the garment WORN, and both blocks are shot from BEHIND.**
  Walking under the canopy, then standing at the railing, then closer on the
  back. The hero mark — the number 54 — is on his back, so the film spends its
  entire second half on it.
- **The graphics are not in the render.** Rule 4 forbids all text. "BUY 2 / GET
  1 FREE / 3 JERSEYS FOR $88 / SHOP NOW" was composited afterwards, bottom-left,
  white with the offer in the same lime as the elevator ad. Same house system,
  same post-production step we already run.

## Why the prompt works

1. **Two references, each with one named job.** `image_1` is the person —
   identity, cap, complete outfit, footwear, accessories. `image_2` is the
   garment, front and back, and the prompt enumerates its identifying features
   individually: fabric, neckline, sleeve patch, lettering, number 54. The model
   is given a checklist, not an impression.
2. **Every camera move carries a physical size.** "Moves physically closer by
   20 cm." "Short lateral handheld move 10 cm." No adjectives anywhere.
3. **Each shot pins both ends** — a `Frame one:` and an `END STATE:`.
4. **The hand is the device that makes product shots human.** It enters, does
   exactly one thing, withdraws. Three times, three different things. No face
   needed for four seconds.
5. **Rule 3 names the only exceptions.** Hands stay at his sides except the cap
   and the railing. Constraining by exception is tighter than constraining by
   description.
6. **Rule 4 keeps the frame clean** so graphics composite onto it cleanly.
7. **Rule 5 pins the last frame.**

## Translating to leggings

The jersey's hero is a printed mark. The legging's hero is **construction** —
the wide flat sandwich waistband with its shallow front V-seam, the side pocket
on each thigh, the shaping seams. The translation maps mark onto construction.

| Jersey shot | Legging equivalent |
|---|---|
| Flat on rug, front graphic | Flat, waistband at top, both side pockets visible |
| Neckline detail, hand straightens it | Waistband detail, hand stretches the band and lets it snap back flat |
| Back 54, hand smooths the print | **Pocket test** — hand slides a phone in, pats it flat |
| Walking, settling to rear three-quarter | Walking, settling to rear three-quarter — the fit turn |
| Balcony rear full body | Second location, rear full body |
| Closer on the back, 54 fills frame | Closer on the rear — waistband sitting flat with no roll, seams reading |

The pocket test replaces the back-graphic shot deliberately: **pockets are the
single most mentioned feature in this product's reviews (1,263 mentions)**, and
a phone going into a pocket is the one piece of proof a static cannot fake.

### The one timing change, and why

The jersey waits until 4.5s to show the garment worn. Celeste's own data says
that is too late. Of 98 lifetime purchases, 61 came from a single video, and the
rule taken from it is **leggings in frame 0 and a fit turn by 3 seconds** —
face-first sold zero. So the product block compresses:

```
0.0-1.5s   flat, waistband and both pockets in frame 0
1.5-2.6s   pocket test, phone in
2.6-6.5s   worn, walking, turning       <- fit turn at ~2.6s, inside the rule
6.5-9.5s   second location, rear full body
9.5-12.0s  closer on the rear
```

Four cuts instead of five, and the worn half grows from 8s to 9.4s.

## The active references

Two, mirroring the source.

**`image_1` — THE MODEL.** Exists. The redhead (`cbcbf1ed` + `6f47f0d7`), and
the six elevator sheets prove the three-panel format holds her identity. For
this film the sheet needs the complete worn outfit *including footwear*, because
three of the six stages are full-figure.

**`image_2` — THE LEGGING AS A FLAT PRODUCT SHEET. This does not exist.**
Every legging reference in this project is `370d9304`, the live PDP hero, which
is a worn shot. It tells the model what the legging looks like *on a body*; it
shows nothing about how the garment reads *lying flat with its waistband and
pockets open to camera* — which is exactly what the first three shots are.

The sheet needs four panels, named as specifically as the jersey prompt names
its patch and its 54:

- **A — front, flat**: waistband at the top edge, the shallow front V-seam, a
  side pocket on each thigh, shaping seams, full length to the ankle
- **B — back, flat**: rear rise seam, waistband from behind, leg seams
- **C — waistband detail**: the sandwich construction, its flat width, the V
- **D — side pocket detail**: the opening, its depth, the flatlock stitching

Then the prompt must name each of those features individually the way the source
names the sleeve patch and the 54.

### Why this reference matters more here than it did for the elevator

A printed 54 drifts visibly — you see it the instant it goes wrong. A waistband
width, a seam path and a pocket position drift quietly. This project has already
seen it: the six elevator look sheets rendered the side pocket as a faint
vertical seam rather than a usable pocket, because every reference it had showed
the garment on a body at distance. Flat and close is the only framing in which a
pocket reads as a pocket, and the first half of this film is nothing but flat
and close.

**Cost:** one four-panel sheet at `nano_banana_2` is 2 credits; two sheets
(product + model) is 4.
