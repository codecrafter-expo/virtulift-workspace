---
name: celeste-leggings-ads
description: >
  Build ad creative for the Celeste L'Amour UltraSculpt™ High-Rise Pocket Legging using the six formats
  from the Higgsfield ad teardown — three statics (callout diagram, review card, offer card) and
  three videos (UGC multi-look, hyper-motion product film, unboxing). Use whenever asked to make,
  script, prompt, brief, recut or review a Celeste legging ad, ad image, ad video, UGC concept,
  hook, static, carousel or creative batch. Carries the article's research step, its PROOF message
  check, its block-structured prompt skeletons for image and video generation, its motion-graphics
  post pass, and its organic-then-paid test loop, with the Buy 1 Get 1 Free offer. Pairs with
  fal-video-prompting for model-specific syntax.
metadata:
  version: "3.0"
  last_updated: "2026-10-12"
  page: "https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95"
  product: "UltraSculpt™ High-Rise Pocket Legging"
  offer: "Buy 1 Get 1 Free"
  source: "@adilinthewildtempo, 'High-Performing Ads: 6 Formats for E-commerce and Services', higgsfield.ai, 2026-10-03"
---

# Celeste L'Amour — Legging Ad Formats

The six ad formats from a teardown of ~10,000 e-commerce ads, applied to one product and one offer.
Everything here follows that article; nothing is added to it.

**Product:** UltraSculpt™ High-Rise Pocket Legging
**Page:** https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95
**Handle:** `ultrasculpt-everyday-legging-b2g1f-49-95`
**Price:** $49.95 (compare-at **$59.95**) · **6 colourways** · **XS–XXL** · 7/8 and Full length
> Corrected 2026-10-21 from **[references/colourways.md](references/colourways.md)**, which was
> refreshed off the LIVE rendered page on 2026-10-14. The earlier figures here (compare-at $59.99,
> 11 colourways, XS–XL) came from the variant payload and are wrong. Struck prices and size ranges
> get burned into finished creative, so re-check them on the rendered page before any burn-in.
**Offer:** **Buy 1 Get 1 Free** — 2 pairs for $49.95, an effective $24.98 each

The landing page's own copy, feature list, materials and colourways are transcribed in
**[references/landing-page.md](references/landing-page.md)**, and its full review pool in
**[references/reviews.md](references/reviews.md)** (raw data: `references/reviews.csv`). Work from
those, so the ad and its destination say the same thing.

---

## Step 1 — Research and setup

Before any copy or visual, research: **customer reviews, competing offers, buying reasons, and
objections.** This is what makes the rest repeatable — the creative starts from what buyers
actually say and hesitate over, not from the product description.

The page's reviews are already gathered — all 2,602 of them — in
[references/reviews.md](references/reviews.md), with the raw data as `references/reviews.csv`.
What they repeat: **pockets** above everything else, then flattering fit, fabric quality,
squat-proof, the waistband not rolling, and compression that "sculpts without squeezing". 80.9%
report true to size across every body type listed.

Then attach the product photo and a short description of what you sell, and ask for a batch:

```
Follow the attached ad workflow for my product. Research customer reviews, competitors, buyer
needs and objections, then make 5 static ads for this $49.95 UltraSculpt™ legging. It's designed
for training, everyday wear and layering, in 6 colourways, XS–XXL.
```

---

## Step 2 — Create the ads

An ad should make two things clear: **how the product fits into everyday life, and what the buyer
gets out of it.**

### Statics — three formats

| Format | What it does |
|---|---|
| **1. Callout Diagram** | Connects each feature to something useful in everyday life. The picture shows the detail; the label explains what it does for the buyer. Makes the product easier to understand without opening the store or reading a long description. Choose the details that answer the buyer's main questions. |
| **2. Review Card** | Helps someone picture the experience of owning the product. A specific customer quote can answer a hesitation the feature list leaves open, such as how it fits into a daily routine. Use your own verified review, price and offer. If you don't have a review yet, show the use situation in a lifestyle scene. |
| **3. Offer Card** | Brings the reason to buy, the price or deal, and the next step into one image. Once someone wants the product they shouldn't have to work out what's included or how to order. Keep one clear benefit and one action in focus, with any offer terms easy to read. |

Across all three, use **PROOF** to check the message: **P**romise, **R**eceipts, **O**ffer,
**O**bjection, **F**irst step. Show what the buyer gets, give them a reason to believe it, make
the deal clear, answer a hesitation, and tell them what to do next.

→ Prompt templates: `references/static-formats.md`

### Videos — three formats

The same ideas carry over to video. **Show the product working instead of pointing to a feature.**
Use UGC to put it into a daily routine, and let close-ups reveal the details a buyer wants to
inspect.

| Format | What it does |
|---|---|
| **4. UGC Multi-Look** | One person, several complete looks across real locations, hard cuts between them. The product is the constant. |
| **5. Hyper-Motion Product Film** | A CGI/GenAI product film in near-black space: the product alone in the light, elements arriving out of the darkness, a wipe-down, a look inside, then a calm commercial hero shot. Every cut a match cut on the product. |
| **6. Unboxing** | Hands-only, first-person over a desk: the box opens, the colourways come out, one is lifted and looked at, then put back. |

Generate the footage first, then add motion graphics on top as a second pass.

→ Prompt templates and the motion-graphics prompt: `references/video-formats.md`

---

## Step 3 — Test and build on the winners

Before paying for traffic, **post a few video concepts as organic Reels.** Look for signs of
relevant interest: people watching, asking product questions, or visiting the profile. Use that
response to choose ideas for a paid test, where you can measure what inquiries and customers
actually cost.

Once you have results, hand over the report from the ad account. **Keep the audience and offer
consistent while testing a new hook, visual, or bonus**, so you can see what the change
contributed. Organic engagement and paid sales answer different questions.

```
Analyze which of my creatives perform best and why, then create more variations around the winners.
```

---

## Prompt discipline

Full block skeleton in `references/prompt-architecture.md`. In short: declare each reference image
and what it defines, one block per concern, an END STATE on every shot, a per-object no-brands
rule, and the export line. Statics render their copy exactly; videos generate clean and take
graphics in the edit.

For *which* model to use and the exact reference-token argument names, read the
**`fal-video-prompting`** skill — it carries the live-verified schemas.

**Cost frame:** the article's author produced every static and every video for about $100 total,
iterations included, against $100–200 that a UGC creator charges for a single ad. The money goes
into iteration.

---

## Out of scope

Three parts of the source article don't apply to running Celeste's own store:

- **The three service formats** (quiz, case story, direct offer) under the **QUEST** frame —
  Qualify, Understand, Educate, Stimulate, Transition. For an agency or tutoring offer, not a product.
- **The client brief**, for collecting a client's product details, audience, offer, photos and
  brand preferences.
- **Finding clients** via the Meta Ad Library — searching a niche, inspecting creatives, and
  contacting advertisers already spending on ads.

## Related skills

- **`fal-video-prompting`** — model choice, reference-token syntax, negative prompts.
- **`pdp-gallery-teardown`** — turns a competitor PDP gallery into a shot list.
