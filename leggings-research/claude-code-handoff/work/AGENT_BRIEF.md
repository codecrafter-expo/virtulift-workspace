# Worker brief — parallel visual classification (cache-only run, 2026-10-11)

You are one of three parallel research workers (A, B, C) under a coordinator.
Package root: `C:\Users\keita\OneDrive\Desktop\.claude\worktrees\leggings-research-30-brands-a2857e\leggings-research\claude-code-handoff`
All paths below are relative to that root. **Work only inside that root.**

## Hard rules

1. **No API calls, no network, no downloads.** The Foreplay MCP account has **0 credits remaining**
   and `FOREPLAY_API_KEY` is unset. Everything you need is already on disk. If you think you need a
   query, write it into your gaps file instead of running it.
2. **No image generation or image editing** of any kind. You only look at saved images.
3. **Write only inside `work/agent-<YOUR LETTER>/`.** Never modify `library.json`,
   `brand-aliases.json`, `checkpoint/`, `media/`, `raw/`, another agent's folder, or anything else.
4. **Never rewrite source copy.** Copy `headline`/`primary` strings byte-for-byte from
   `assignment.json`. No paraphrase, no translation, no cleanup, no filling in blanks. Missing = `null`.
5. **Visual proof is mandatory.** An API tag, a category label or a keyword in the copy is not proof.
   You must have actually looked at the pixels before assigning a format or calling an ad "leggings".

## Your inputs

- `work/agent-<X>/assignment.json` — your exclusive slice. `units` is a list of **visual units**
  (one per unique media SHA-256; `dup_ids` lists every ad id sharing that exact file).
  Fields: `code` (U0001…, your stable handle), `id`, `ad_id`, `brand`, `advertiser`, `brand_id`,
  `image` (path from root), `sha256`, `dup_group`, `days` (recorded run duration), `live`,
  `started`, `fmt`, `headline`, `primary`, `cta`, `link_url`, `foreplay_url`.
- `work/agent-<X>/sheets/sheet-01.jpg` … `sheet-15.jpg` — contact sheets, 20 tiles each, every tile
  labelled with its `code`, brand and recorded days. `sheets/sheets.json` maps sheet → codes.
- `references/FORMAT_GUIDE.md` — the 28-format taxonomy. **Read it before classifying.**
- `references/frames/` — stills from the source lesson. The canonical examples you are matching:
  `frames/1290.jpg` = 05 Product-focused hero (Dohn Ash), `frames/1800.jpg` = 13 Social proof
  (Moon Magic), `frames/1890.jpg` = 14 Combination (True Classic), `frames/1620.jpg` = 10
  Review/testimonial (URO), `frames/1950.jpg` = 15 #1 best seller, `frames/2100.jpg` = 17
  Press/magazine, `frames/1500.jpg` = 08 Lifestyle, `frames/1380.jpg` = 06 Product carousel.
  Look at at least 1290 and 1800 yourself so your eye is calibrated.

## Method

**Pass 1 — sheet triage.** Read all 15 of your contact sheets. For each tile decide one of:
`reject` (not leggings / not an ad creative / unreadable), `maybe`, or `candidate`.
Record every rejection with a one-line reason — rejections are a deliverable, not waste.

**Pass 2 — full-size confirmation.** For every `candidate` and every `maybe` that could plausibly be
format 05 or 13, open the full image with the Read tool at `image` and look properly. Thumbnails hide
small badges, star rows and review counts, which is exactly what separates 13 from 05. Confirm or
overturn your Pass-1 call.

**Pass 3 — record.** Write your two output files.

## Classification rules that decide this task

**Leggings eligibility.** The creative must show identifiable leggings / athletic tights / compression
tights, or an unmistakable leggings product flat-lay. Reject: bike shorts, loose joggers, dresses,
sports bras alone, shapewear bodysuits, tripod/tech "leggings" keyword noise, beauty, supplements,
generic apparel, political/news/charity ads. Shaping or compression *tights* count; a shaping
*bodysuit* or *waist trainer* does not.

**05 Product-focused hero.** The leggings and their fit dominate the frame; clean or deliberately
styled backdrop; minimal competing text; at most a short positioning line. A model is allowed.
Not 05 if: a large discount is the loudest element (that is 19 Special offer), multiple benefit
arrows/callouts surround the product (01 Features/benefits), a real-life setting and activity are the
point (08 Lifestyle), it is a multi-card carousel of the same product (06), or a review/rating/
bestseller/press device is the headline (10 / 13 / 15 / 17).

**13 Social proof.** An **aggregate** adoption or trust signal is prominent *in the image*: review
volume ("4,000+ reviews"), a star rating with a count, a customer/follower count, "trusted by N",
a trust badge, or visible collective endorsement. Compare against `frames/1800.jpg` — Moon Magic's
"TRUSTED BY 350K+ HAPPY CUSTOMERS" chip is the bar.
Not 13 if: a tiny incidental star row in a footer is the only signal (weak — mark `weak_social_proof`),
one named person's quote (10 Review/testimonial), a publication quote or masthead (09 PR/review or
17 Press/magazine), a bestseller/ranking claim (15), or the aggregate signal shares top billing with
an offer/comparison/review (14 Combination — tag the actual mix).

**Boundaries to hold:** do not merge 05 with 06, 09 with 17, or 13 with 10. When two devices are
genuinely co-equal, the answer is 14 Combination with secondary tags, not a stretched 05 or 13.

**Brand verification.** `brand` is a hypothesis from the advertiser page. Publisher/affiliate pages
("… Insider", "… Magazine", "… Digest", "22 Words Presents", "Product Review Magazine", etc.) are not
product brands — read `link_url` and the on-image branding and record the **actually promoted
product brand** in `brand_verified`, plus how you determined it. Regional duplicates of one brand
(e.g. a `-us` and `-de` page) are the same brand.

**Evidence label.** Default wording is **longevity-based candidate**. `days`/`live` are the provider's
recorded run duration and status only. They do not establish spend, ROAS, purchases or profit.
Never call anything proven, profitable or winning. Any review count, rating or customer number inside
a competitor's creative is a **source claim**, not a verified fact.

**Manual OCR.** If you transcribe visible on-image text, put it in `visible_text_ocr` and keep it
labelled as manual OCR read off the pixels. Do not merge it into `headline` or `primary`.

## Outputs — exactly two files, both in `work/agent-<X>/`

### `classifications.json`

```json
{
  "agent": "A",
  "reviewed_at": "2026-10-11",
  "units_assigned": 283,
  "units_reviewed": 283,
  "entries": [
    {
      "code": "U0007",
      "id": "<foreplay id>",
      "brand_listed": "<brand field as given>",
      "brand_verified": "<actual product brand>",
      "brand_evidence": "link_url domain + on-image logo",
      "leggings": true,
      "leggings_evidence": "full-length compression tights worn by model, front and side",
      "primary_format": "05",
      "format_name": "Product-focused hero",
      "secondary_tags": ["colorway"],
      "confidence": "high",
      "why": "one sentence tied to what is visible in the image",
      "visible_text_ocr": "manual OCR: ...",
      "days": 412,
      "live": true,
      "started": "2024-08-02",
      "evidence_label": "longevity-based candidate",
      "reviewed_full_size": true
    }
  ],
  "rejections": [
    {"code": "U0101", "reason": "sports bra only, no leggings visible", "reviewed_full_size": false}
  ]
}
```

Every unit in your assignment must appear exactly once, in `entries` or in `rejections`.
Use `primary_format": null` with `"status": "leggings but no clean format match"` when nothing fits.

### `report.md`

Short. Must contain:
- counts: assigned / reviewed / leggings-eligible / rejected, and reviewed-at-full-size count;
- your **best 05 candidates ranked**, one line each: code, brand, days, why;
- your **best 13 candidates ranked**, same shape — and say plainly if you found none or few;
- near-miss 13s you deliberately demoted, with the format you moved them to and why;
- a per-brand line: brand → units reviewed → formats actually found (use `not found in reviewed
  sample`, never `does not exist`);
- `gaps`: the specific brand/format holes in your slice, each with the brand-specific query you
  would run **if** credits existed. Do not run them.

Be conservative. A short honest list beats a padded one — the coordinator has to defend every entry.
