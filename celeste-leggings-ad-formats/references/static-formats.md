# Static formats 1–3

Three layouts that do not require designing from scratch: the **callout diagram**, the **proof
card**, the **offer card**. Each is checked against **PROOF** — Promise, Receipts, Offer,
Objection, First step.

All three: **9:16 at 1080×1920** as the master, then resized for feed (1:1) and Stories/Reels.
When resizing, give the garment and the text room — a tighter crop hides the very detail the ad
exists to show.

Brand surface, so the ad and the landing page match: white background, `#333` text, `#DDD` rules,
`#244317` for the CTA, fonts Mukta / DM Sans / Figtree / Karla.

---

## Format 1 — Callout Diagram

**What it does.** Connects each construction detail to something useful in daily life. The image
shows the detail; the label says what it does for the buyer. It lets someone understand the
garment without opening the PDP or reading a spec list.

**Choose the callouts that answer the buyer's actual questions**, not the ones that are easiest to
photograph. For leggings those are: does the waistband roll, will my phone fall out, is it sheer
when I squat, does it hold its shape.

**Facts rule.** Every callout traces to the live PDP spec. If the spec does not say "squat-proof",
the callout does not say it either. → `claims-ledger.md`

### Prompt template

Fill the bracketed values from `facts-ledger.md`. Do not include price or offer — those are
lettered in post.

```
Vertical 9:16 product feature infographic ad, clean minimalist layout on a pure white
background, bold near-black (#333) sans-serif typography.

Top, centered: a bold sentence-case headline on one line: "[HEADLINE — a buyer question or
plain claim, e.g. 'Pockets that actually hold a phone']".

Upper panel: a large rounded-corner very light grey card. Inside, a studio shot of a single
pair of [COLOURWAY] [PRODUCT TITLE] leggings, [front three-quarter / rear three-quarter] view,
positioned right of centre, soft shadow beneath. The fabric reads as matte four-way-stretch
knit with visible flatlock seam stitching. Small white circular numbered markers with thin
#333 outlines sit on the garment: "1" on the waistband, "2" on the side pocket. To the left,
matching markers with bold #333 text: "1  [WAISTBAND CALLOUT — detail + what it does]" and
"2  [POCKET CALLOUT — detail + what it does]".

Lower panel: a second rounded light-grey card. On the left, a close detail of [the gusset /
the seam / the waistband interior]. Numbered markers "3", "4", "5" placed on the relevant
points. On the right, a vertical list with matching markers in bold #333 text:
"3  [CALLOUT]", "4  [CALLOUT]", "5  [CALLOUT]".

Soft diffused studio lighting, realistic knit texture and stitching, sharp e-commerce product
photography, clean technical infographic aesthetic, generous white space.

No text other than the headline and the numbered callouts. No price, no discount, no badge, no
button, no logo, no watermark. Render every specified word exactly.
```

**Callout bank** — pick five, each traceable to the spec:

| Detail | What it does for the buyer |
|---|---|
| High-rise waistband, [X]" | Stays up through a full session |
| Side pocket, [depth] | Holds a phone without bouncing |
| Diamond gusset | No centre seam pressure |
| Flatlock seams | Nothing to rub under a waistband |
| Four-way stretch | Moves with a deep squat and recovers |
| Cool-touch knit | Does not cling when warm |
| 7/8 and full length | Pick your break at the ankle |
| [N] colourways | Match what you already wear |

---

## Format 2 — Proof Card

**What it does.** Lets someone picture owning the garment. A specific quote answers a hesitation
the feature list leaves open — how it fits into an actual routine.

**⚠️ Gated.** Read the review-card decision in `claims-ledger.md` before choosing a variant.
Celeste's on-site review counts are fabricated, so **no count and no star row may appear.**

### Variant A — Quote Card (requires a real, attributable, order-backed review)

```
Vertical 9:16 e-commerce ad, clean minimalist layout on a pure white background, modern
sans-serif typography.

Centre: a studio hero shot of a single pair of [COLOURWAY] [PRODUCT TITLE] leggings,
[three-quarter] view, soft natural shadow beneath, realistic matte knit texture with visible
flatlock stitching.

Below the garment, a centred text block: a bold sentence-case title in #333,
"[TITLE — the benefit in the buyer's words]".

Bottom: a white rounded-rectangle card with a thin #DDD outline, laid out as a single-quote
block: a blank quote area in regular #333 text, and below it a circular avatar placeholder with
a name line and one small grey line beneath it. Leave the quote area and the name line blank
for later overlay.

NO star row, NO rating number, NO review count anywhere in the image.

Soft diffused studio lighting, sharp high-end product photography, clean direct-response
e-commerce aesthetic, generous white space. No price, no badge, no button, no logo, no watermark.
```

Then letter the real quote and the real attributed name in post. One quote. One name.

### Variant B — Fit Card (the default when there is no usable review)

Replace the quote block with the use situation. This is the source article's own prescription for
the no-review case, and it is Celeste's default.

```
Vertical 9:16 lifestyle ad, photoreal, 1080×1920.

A woman mid-movement in [COLOURWAY] [PRODUCT TITLE] leggings, framed from the ribcage down so
the garment fills the central two-thirds of the frame; her face is out of frame. The setting is
[a plain sunlit apartment floor with a rolled mat / a quiet studio corner with a light wood
floor] — lived-in, not a showroom, every surface plain and unbranded.

The pose is a real use moment: [a deep squat at its lowest point / a knee lift / a step up],
held, with the fabric under genuine tension — the knit stretched across the thigh, the waistband
flat and unrolled, the side pocket holding a plain dark phone.

Soft window daylight from camera-left, gentle shadows, natural skin texture, true fabric colour,
visible knit and flatlock stitching. Neutral grade, no bloom, no beauty filter.

The upper fifth of the frame is clear, evenly lit wall for text added later.

No on-screen text, no price, no badge, no logo, no watermark, no brand mark on any garment or
object in frame.
```

Note that this variant is also doing the job of the strongest Celeste video hook — garment in
frame, fabric under tension, no face — as a still.

---

## Format 3 — Offer Card

**What it does.** Brings the reason to buy, the deal and the next step into one image. Once
someone wants the garment, they should not have to work out what is included or how to order.

**One benefit, one action.** Offer terms legible.

**Offer rule.** Read the live Function (G3), not a listing query and not the announcement bar.
Letter the offer in post so a changed offer does not require a re-render.

### Prompt template

```
Vertical 9:16 social ad, premium minimalist knolling flat lay, shot directly from above,
1080×1920.

A smooth matte [deep neutral — warm sand / slate] background with subtle texture. In the centre,
three pairs of [PRODUCT TITLE] leggings folded into neat rectangles and laid in a row, in
[COLOURWAY 1], [COLOURWAY 2] and [COLOURWAY 3], each about the same size, waistbands aligned.

Everyday essentials arranged around them in a clean grid with even spacing and right angles,
all plain and unbranded: a rolled exercise mat, a brushed-steel water bottle with a plain cap,
plain white low-top trainers, a folded plain towel, a plain dark phone, a small plain pouch.

Soft diffused studio lighting, gentle soft shadows under each object, realistic knit and metal
textures, high-end editorial e-commerce look.

Leave the top third of the canvas as clear, evenly lit background for text added later, and
leave the bottom eighth clear as well.

No typography anywhere in the image. No price, no percentage, no badge, no button, no logo, no
watermark, no brand mark on any object.
```

### The post-pass plate

Letter these over the cleared top third — and only these:

```
Headline        [THE BENEFIT OR THE QUESTION — e.g. "One pair for every day of the week"]
Offer           [LIVE OFFER STRING, read from the Function — e.g. "Buy 2, Get 1 Free"]
Price proof     [e.g. "3 pairs $99.90 — $33.30 each"]   ← recompute from live variant price
CTA             Shop now
Terms           Free shipping over $75              ← only if the threshold verifies live
```

Banned on this plate: any review count, any star row, "most popular", "free exchanges",
unqualified "free shipping", any delivery date. → `claims-ledger.md`

---

## Resizing

Master at 9:16 1080×1920. Then:

```
Resize this creative for the feed (1:1 1080×1080) and for Stories/Reels (9:16 1080×1920).
Adjust the layout so the garment and every line of text stay fully visible — reflow the text
block rather than scaling it down, and do not crop a numbered callout or its label out of frame.
Keep the margins proportional and the type hierarchy intact.
```

Check the 1:1 crop specifically for callout labels and the offer terms line — those are what get
clipped first.

---

## PROOF check before shipping a static

| | Present? | Where |
|---|---|---|
| **Promise** | | Headline |
| **Receipts** | | Callouts / quote / the garment under tension |
| **Offer** | | Offer line, matching the live Function |
| **Objection** | | The one callout or scene answering the top hesitation |
| **First step** | | CTA |

A static missing one of the five is missing the one the buyer needed. Fill it or say which one you
left out and why.
