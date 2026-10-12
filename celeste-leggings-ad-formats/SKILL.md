---
name: celeste-leggings-ads
description: >
  Build Meta/TikTok ad creative for Celeste L'Amour leggings in six proven formats — three
  statics (callout diagram, proof card, offer card) and three videos (fit-check multi-look,
  squat-proof test, pocket-pack unboxing). Use whenever asked to make, script, prompt, brief,
  recut or review a Celeste legging ad, ad image, ad video, UGC concept, hook, static, carousel
  or creative batch. It carries the verified product/price/offer ledger, the structural prompt
  skeletons for image and video generation, and the brand's hard gates: garment-in-frame-0
  opening order, the banned-claims list (fabricated review counts, "free exchanges", body and
  weight claims), live offer-string sync, creator rights, inventory, and the never-publish-unasked
  approval gate. Pairs with fal-video-prompting for model-specific syntax.
metadata:
  version: "1.0"
  last_updated: "2026-10-12"
  source: "Structure adapted from @adilinthewildtempo, 'High-Performing Ads: 6 Formats for E-commerce and Services', higgsfield.ai, 2026-10-03"
---

# Celeste L'Amour — Legging Ad Formats

Six ad formats, adapted from a teardown of ~10,000 e-commerce ads, with Celeste's own hard-won
constraints layered on top. The source article's formats are the *scaffolding*; the gates in this
skill are what stop a generated ad from making a claim this store cannot back.

**This skill produces creative. It never publishes it.** Output goes to a staged file or a Paused
ad. A human approves every go-live and every dollar of spend.

---

## Order of work

1. **Pull the facts** — price, colourways, sizes, live offer, shipping, inventory. Read them from
   Shopify, never from a brief and never from this file's snapshot. → `references/facts-ledger.md`
2. **Check the gates** — the eight below. A red gate stops that format, not the whole batch.
3. **Pick the format** — `references/static-formats.md` or `references/video-formats.md`.
4. **Write the prompt** — `references/prompt-architecture.md` for the block skeleton; the
   `fal-video-prompting` skill for per-model token syntax and negatives.
5. **Letter it in post**, never in the generation — see the post pass in `references/video-formats.md`.
6. **Test organic before paid**, then scale one variable at a time — the loop at the bottom of this file.

---

## The eight gates

Check these before generating. Each one encodes a failure that already happened on this account.

| # | Gate | Rule |
|---|------|------|
| **G1** | **Opening order** | Leggings in frame 0. Fit turn complete by 3s. **No face-first opener** — face-first creative has sold 0 units here, while one garment-first video drove 61 of 98 lifetime purchases. This deliberately overrides the source article's selfie-hook pattern. |
| **G2** | **Claims** | No review counts, no star ratings. No "most popular". No "free exchanges". No body, weight, slimming or shame language — including the words sitting in the product's own URL handle. → `references/claims-ledger.md` |
| **G3** | **Offer sync** | Read the live offer from the product's `custom.offer_family` metafield **and** the active Shopify Function. Discount **listing queries do not show** the B2G1F Function — a listing will report no offer when one is live. The offer string also lives in four other places that drift apart. |
| **G4** | **Rights** | A Celeste watermark on a clip does **not** mean Celeste owns it. Confirm a rights grant per creator before a clip enters an ad. Paint out any third-party waistband logo. Never recut a creator's non-Celeste affiliate footage. |
| **G5** | **Inventory** | Do not buy traffic to an out-of-stock PDP. Check `totalInventory` per colourway and size, not per product. Both hero leggings sat at or below zero on 2026-10-12. |
| **G6** | **Approval** | Standing order: never publish a Celeste surface — theme, flow, campaign, storefront — without explicit approval. Stage the creative, send the preview, wait. Ads ship **Paused**. |
| **G7** | **Test traffic** | Any script or headless browser that loads the storefront identifies as `CelesteQAbot` (the `celeste_qa_ua` module). Exclude Bronx-geolocated sessions from any metric you quote. |
| **G8** | **Facts over brief** | When a brief and Shopify disagree, Shopify wins and you say so in the handoff. A brief here has previously carried a wrong commission rate and a size ladder shifted by a full size. |

---

## The six formats

Three statics, three videos. The statics carry the offer; the videos carry the fit.

### Statics — check each against PROOF

**P**romise · **R**eceipts · **O**ffer · **O**bjection · **F**irst step.
Show what the buyer gets, give a reason to believe it, make the deal clear, answer one hesitation,
name the next step. If a static is missing one of the five, it is missing the one the buyer needed.

| Format | What it does | Celeste constraint |
|---|---|---|
| **1. Callout Diagram** | Numbered markers on the garment; each label names what that detail *does for the buyer*. | Callouts come from the live PDP spec — waistband height, pocket depth, gusset, flatlock seams, four-way stretch. Never invent a construction detail. |
| **2. Proof Card** | Hero shot + price + one piece of real evidence. | **Default to the Fit Card variant.** The review version is gated by G2: the site's review counts are fabricated, so no count and no star row may appear. A single attributable, order-backed quote is permitted. Otherwise show the use situation instead — which is what the source article prescribes when you have no review yet. |
| **3. Offer Card** | Flat lay + one benefit + the live offer + one action. | The offer string must match the live Function exactly. The free-shipping badge reads "Free shipping over $75" or it does not appear at all. No "free exchanges" — the policy is return-and-rebuy. |

→ Briefs and prompt templates: `references/static-formats.md`

### Videos — garment first, proof in the middle, CTA in post

| Format | What it does | Celeste constraint |
|---|---|---|
| **4. Fit-Check Multi-Look** | One model, three colourways, hard cuts or occlusion transitions; the garment is the constant. | Opens on the leggings, not the face (G1). Colourway swaps happen behind a full occlusion — nothing transforms on screen. Identity rides the reference frame, not the prose. |
| **5. Squat-Proof Test** | A credible physical test of the thing the buyer actually worries about. | Celeste's tests are squat opacity, waistband roll, knee-lift recovery and loaded-pocket retention — not the source article's fire/snow/water spectacle. Every test shown must be one the garment genuinely passes. |
| **6. Pocket-Pack Unboxing** | Hands-only overhead; three colourways out of the box; pocket demo; CTA added in post. | No face, and no spoken claim about results. The colour word lands on the matching garment on the beat. |

→ Briefs, prompt templates and the motion-graphics post pass: `references/video-formats.md`

---

## Prompt discipline (both media)

The source article's real contribution is the prompt *shape*. Full skeleton in
`references/prompt-architecture.md`. The short version:

- **Declare references explicitly, and say what they do *not* define.**
  `@Image 1 = GARMENT — defines the legging only: colourway, waistband height, seam lines, pocket
  placement. 100% match at every distance. The reference sheet's background, lighting and pose are
  not the scene.`
- **One block per concern** — references, style, location, lighting, colour, camera, geometry,
  physics, rules, character, acting task, action timing, audio, hold-for-the-full-timeline.
- **Every shot in ACTION TIMING carries an END STATE.** Every cut is a match cut on the product; a
  cut never resets rotation, orientation or continuity.
- **Write the no-brands rule object by object.** A vague "unbranded" gets ignored; the per-object
  version is what actually suppresses a third-party logo on the waistband.
- **Generate clean, letter in post.** No captions, no price, no CTA baked into the generation.
  Claims must stay editable, and a baked-in price goes stale the day the offer changes.
- **Export** 1080×1920, 24 fps, H.264, progressive, Rec.709, square pixels, AAC audio at 48 kHz.

For *which* model to use and the exact reference-token argument names, read the
**`fal-video-prompting`** skill — it carries the live-verified schemas. Do not guess arg names here.

---

## Test and scale

Organic before paid; one variable at a time.

1. Post two or three concepts as organic Reels. Watch for relevant interest — watch-through,
   product questions, profile visits — not raw views.
2. Promote only what earned attention. Measure cost per add-to-cart and per purchase.
3. Hold audience and offer constant; change **one** of hook / opening frame / colourway / proof.
   Change two and the result is unattributable.
4. Reading the result: a high CPM here has historically been **audience and learning-phase churn,
   not creative quality** — check budget churn, duplicate ad sets and billing gaps before blaming
   the creative. Meta's ATC and IC counts are inflated by two senders plus internal traffic, so
   trust Shopify orders over Events Manager.
5. Feed the winner forward as the *reference frame* for the next batch, not as a brief to rewrite.

**Cost frame:** the source author produced a full static-plus-video set for roughly $100 including
iterations, against $100–200 for a single commissioned UGC ad. Budget for iteration — that is
where the money actually goes.

---

## Out of scope

The source article also covers three **service** formats (quiz, case story, direct offer) under a
**QUEST** frame — Qualify, Understand, Educate, Stimulate, Transition. Celeste is a product
business, so those are recorded here and not built out. They apply to an agency or tutoring offer,
not to leggings.

## Related skills

- **`fal-video-prompting`** — model choice, reference-token syntax, negative prompts, FTC-clean framing.
- **`celeste-ops-preflight`** — the run/spend/publish guardrail. Run it before any paid push.
- **`pdp-gallery-teardown`** — turns a competitor PDP gallery into a shot list; good upstream of format 1.
