# celeste-leggings-ad-formats

The **`celeste-leggings-ads`** skill: the six ad formats from @adilinthewildtempo's
*"High-Performing Ads: 6 Formats for E-commerce and Services"* (higgsfield.ai, 2026-10-03), a
teardown of ~10,000 e-commerce ads, applied to one product and one offer.

**Product:** [UltraSculpt™ High-Rise Pocket Legging](https://celestelamour.com/products/ultrasculpt-everyday-legging-b2g1f-49-95) — $49.95 (compare-at $59.99), 11 colourways, XS–XL, 7/8 and Full length
**Offer:** Buy 1 Get 1 Free — 2 pairs for $49.95, an effective $24.98 each

The skill follows the article; it doesn't add to it.

## Layout

| File | What it holds |
|---|---|
| `SKILL.md` | The article's workflow: research, the six formats, PROOF, the test loop, the cost frame |
| `references/static-formats.md` | Formats 1–3 — callout diagram, review card, offer card — with prompt templates and the resize prompt |
| `references/video-formats.md` | Formats 4–6 — UGC multi-look, hyper-motion product film, unboxing — plus the motion-graphics prompt |
| `references/prompt-architecture.md` | The video prompt blocks and the static layout method |
| `references/landing-page.md` | The landing page transcribed: product copy, features, materials, colourways |
| `references/reviews.md` | The review pool: 2,602 reviews, distributions, and quotes grouped by the objection they answer |
| `references/reviews.csv` | The raw review data behind reviews.md |

## The six formats

**Statics** — callout diagram · review card · offer card. Checked against **PROOF**: Promise,
Receipts, Offer, Objection, First step.

**Videos** — UGC multi-look · hyper-motion product film · unboxing. Generate the footage, then add
motion graphics as a second pass.

## Canonical path and install

**This folder is canonical.** The skill loads from the personal skills directory, so a copy lives
there too. After editing anything here, re-sync:

```bash
rm -rf "$HOME/.claude/skills/celeste-leggings-ads" && cp -r celeste-leggings-ad-formats "$HOME/.claude/skills/celeste-leggings-ads"
```

Edit here, never there — the installed copy is a build artefact.

## Not built out

Three parts of the source article don't apply to running Celeste's own store: the three **service**
formats (quiz, case story, direct offer) under the **QUEST** frame, the **client brief**, and
finding clients via the **Meta Ad Library**.

## Related

- `fal-video-prompting` — model choice, reference-token syntax, negative prompts
- `pdp-gallery-teardown` — competitor gallery → shot list
